"""
File: test_reliability.py
Creator: Fatemehsadat Mortazavi
Purpose: Independent model checks and chapter 27 deterministic regressions.
"""

import unittest

import numpy as np

from solar_plant_lab.lessons.operations.ch27_reliability import reference_profile, scenario_summary, simulate_scenario
from solar_plant_lab.reliability import (
    count_state_generator, cumulative_energy, exponential_mle, fit_weibull,
    k_out_of_n_reliability, merge_intervals, optimize_replacement, steady_availability,
    two_state_probability, weibull_hazard, weibull_mean, weibull_survival,
)


class ReliabilityTests(unittest.TestCase):
    def test_weibull_and_exponential(self):
        self.assertAlmostEqual(weibull_survival(5, 1, 10), np.exp(-.5))
        self.assertAlmostEqual(weibull_survival(8, 2, 8), np.exp(-1))
        self.assertAlmostEqual(weibull_hazard(5, 2, 8), 10/64)
        self.assertAlmostEqual(weibull_mean(2, 8), 4*np.sqrt(np.pi))

    def test_censoring(self):
        t = [1.2, 2.1, 2.8, 3.2, 3.9, 4.7, 5., 5., 5., 5.]
        e = [1]*6+[0]*4
        self.assertAlmostEqual(exponential_mle(t, e), 6/37.9)
        shape, scale = fit_weibull(t, e)
        self.assertAlmostEqual(shape, 2.06598907, places=4)
        self.assertAlmostEqual(scale, 5.15750853, places=4)
        with self.assertRaises(ValueError):
            fit_weibull([1, 2, 3], [0, 0, 0])

    def test_markov(self):
        lam, mu = .001, .05
        a = mu/(lam+mu)
        p = two_state_probability(lam, mu, 24)
        self.assertAlmostEqual(p[0], a+(1-a)*np.exp(-(lam+mu)*24))
        self.assertAlmostEqual(p.sum(), 1)
        self.assertAlmostEqual(steady_availability(1/lam, 1/mu), a)
        q = count_state_generator(3, lam, mu, repair_crews=1)
        self.assertAlmostEqual(q[0, 1], mu)
        self.assertAlmostEqual(q[3, 2], 3*lam)
        np.testing.assert_allclose(q.sum(axis=1), 0, atol=1e-15)

    def test_k_out_of_n(self):
        self.assertAlmostEqual(k_out_of_n_reliability(3, 1, .95), 1-.05**3)
        self.assertAlmostEqual(k_out_of_n_reliability(3, 3, .95), .95**3)

    def test_interval_union_and_energy(self):
        self.assertEqual(merge_intervals([(2, 4), (0, 3), (6, 7), (7, 8)]), [(0, 4), (6, 8)])
        p = np.array([100, 200, 300])
        prefix = np.r_[0, p.cumsum()]
        self.assertEqual(cumulative_energy(p, prefix, 1.5), 200)
        self.assertEqual(cumulative_energy(p, prefix, 3), 600)

    def test_replacement(self):
        age, cost, rtf = optimize_replacement(2.5, 6, 4500, 20000)
        self.assertAlmostEqual(age, 3.14548, places=4)
        self.assertAlmostEqual(cost, 2451.45717, places=3)
        self.assertGreater(rtf, cost)

    def test_monte_carlo(self):
        self.assertAlmostEqual(10*reference_profile().sum()/1000, 22059.282714812496)
        for repair, seed, expected in [(72, 271, 127.14670125541193), (12, 272, 52.42315196018915)]:
            losses, unavailability = simulate_scenario(2000, repair, seed)
            s = scenario_summary(losses, unavailability, repair)
            self.assertTrue(np.all(losses >= 0))
            self.assertTrue(np.all(losses <= reference_profile().sum()*10))
            self.assertAlmostEqual(s["simulated_mean_loss_MWh"], expected, places=6)
            self.assertLess(abs(s["analytical_mean_loss_MWh"]-s["simulated_mean_loss_MWh"]),
                            4*s["MC_standard_error_MWh"])
