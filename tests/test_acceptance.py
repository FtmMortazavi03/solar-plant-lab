"""
File: test_acceptance.py
Creator: Fatemehsadat Mortazavi
Purpose: Independent invariants and chapter 26 regression checks.
"""

import unittest

import numpy as np

from solar_plant_lab.acceptance import (
    acceptance_decision, combined_standard_uncertainty, compare_energy, energy_availability,
    fit_capacity_model, integrated_ratio, predict_capacity, stc_power_estimate,
)
from solar_plant_lab.lessons.operations.ch26_commissioning import simulate


class AcceptanceTests(unittest.TestCase):
    def test_time_weighting_and_masks(self):
        self.assertAlmostEqual(integrated_ratio([80, 980], [100, 1000], [True, True]), 1060/1100)
        self.assertAlmostEqual(integrated_ratio([80, 980], [100, 1000], [True, True], [2, 1]), 1140/1200)
        self.assertEqual(integrated_ratio([np.nan, 2], [3, 2], [False, True]), 1)
        with self.assertRaises(ValueError):
            integrated_ratio([np.nan], [1], [True])

    def test_temperature_and_availability(self):
        self.assertAlmostEqual(stc_power_estimate(402, 800, 48, -.0035), 402/.7356)
        self.assertAlmostEqual(energy_availability([2, 6, 4], [True, False, True], [True]*3), .5)

    def test_covariance_and_guard_band(self):
        self.assertAlmostEqual(combined_standard_uncertainty([1, -1], [[4, 1], [1, 4]]), np.sqrt(6))
        with self.assertRaises(ValueError):
            combined_standard_uncertainty([1, 1], [[1, 2], [2, 1]])
        for x, u, decision in [(1.0, .01, "PASS"), (.95, .01, "FAIL"), (.98, .02, "INCONCLUSIVE")]:
            self.assertEqual(acceptance_decision(x, u, .97)[0], decision)

    def test_capacity_regression(self):
        rng = np.random.default_rng(26)
        g, t, w = rng.uniform(300, 900, 20), rng.uniform(10, 30, 20), rng.uniform(1, 5, 20)
        truth = [9.5, -.0012, -.028, .075]
        p = predict_capacity(truth, g, t, w)
        fit, condition = fit_capacity_model(g, t, w, p)
        np.testing.assert_allclose(fit, truth, atol=1e-10)
        self.assertGreater(condition, 1)
        with self.assertRaises(ValueError):
            fit_capacity_model([500]*5, [20]*5, [1]*5, [250]*5)

    def test_energy_comparison(self):
        result = compare_energy([8, 20, np.nan], [10, 20, 30])
        self.assertEqual(result["eligible_samples"], 2)
        self.assertAlmostEqual(result["EPI"], 28/30)
        self.assertAlmostEqual(result["NMBE"], -2/30)

    def test_chapter_regression(self):
        data, metrics, verdict = simulate()
        self.assertEqual(len(data), 4032)
        self.assertEqual(data.capacity_mask.sum(), 1417)
        self.assertEqual(data.energy_mask.sum(), 1624)
        self.assertAlmostEqual(metrics["PPI"], .9739488344326699)
        self.assertAlmostEqual(metrics["EPI_available"], .9762886565225442)
        self.assertAlmostEqual(metrics["PR_temperature_corrected"], .8651034960733582)
        self.assertAlmostEqual(metrics["energy_availability"], .9764888989940375)
        self.assertEqual(verdict, "INCONCLUSIVE")
        self.assertFalse((data.capacity_mask & (data.curtailment | data.outage)).any())
