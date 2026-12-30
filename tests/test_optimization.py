"""
File: test_optimization.py
Creator: Fatemehsadat Mortazavi
Purpose: Independent geometry, economics, feasibility and optimizer checks.
"""

import unittest
import numpy as np
from solar_plant_lab.optimization import (
    SHAPE, SCENARIOS, annual_energy, design_grid, financial, genetic_search,
    land_area, nsga2_search, objective_tables, pareto_mask, particle_search,
    rank_and_crowding, row_shade_fraction,
)


class OptimizationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = design_grid()
        cls.cost, cls.vector = objective_tables(cls.grid)

    def test_row_geometry(self):
        # At 30 degree tilt, GCR .5 and south-profile angle 10 deg,
        # compute shaded sloped length by line intersection.
        a, b = np.deg2rad([10, 30])
        expected = (np.sin(b)-(2-np.cos(b))*np.tan(a))/(np.sin(b)+np.cos(b)*np.tan(a))
        self.assertAlmostEqual(float(row_shade_fraction(np.sin(a), np.cos(a), 30, .5)),
                               expected)
        np.testing.assert_array_equal(row_shade_fraction([0., 1., 1.], [1., 0., -1.], 30, .5),
                                      [0., 0., 0.])

    def test_physics_and_land(self):
        self.assertAlmostEqual(land_area(1., .5), 1.15*10000/.22/.5/10000)
        e1, c1 = annual_energy(1., 30., .55)
        e2, c2 = annual_energy(1.7, 30., .55)
        self.assertTrue(0 < e1 < e2 < .99*87600)
        self.assertTrue(0 <= c1 <= c2 < 1)
        self.assertLess(annual_energy(1.3, 30, .65)[0], annual_energy(1.3, 30, .35)[0])

    def test_finance_hand_computation(self):
        npv, lcoe = financial(100, 1000, 100, 10, years=2, rate=0, degradation=.1)
        self.assertAlmostEqual(npv, 10*(100+90)-1000-200)
        self.assertAlmostEqual(lcoe, 1200/190)
        with self.assertRaises(ValueError):
            financial(0, 1000, 100)

    def test_enumeration_constraints(self):
        self.assertEqual(len(self.grid), np.prod(SHAPE))
        self.assertEqual(len(self.grid[["i","j","k"]].drop_duplicates()), len(self.grid))
        f = self.grid.feasible
        expected = ((self.grid.land_ha <= 20) & (1.12*self.grid.capex_MUSD <= 12)
                    & (self.grid.clip_nominal_pct <= 5))
        np.testing.assert_array_equal(f, expected)
        self.assertEqual(int(f.sum()), 126)

    def test_robust_and_expected(self):
        values = self.grid[[f"npv_{s.name}_MUSD" for s in SCENARIOS]].to_numpy()
        np.testing.assert_allclose(self.grid.worst_npv_MUSD, values.min(axis=1))
        np.testing.assert_allclose(self.grid.expected_npv_MUSD,
                                   values@np.array([s.weight for s in SCENARIOS]))
        self.assertAlmostEqual(np.min(self.cost), -.1944, places=4)
        self.assertEqual(tuple(np.unravel_index(self.cost.argmin(), SHAPE)), (5,3,2))

    def test_pareto_independent(self):
        f = self.vector[np.isfinite(self.vector).all(axis=-1)]
        reference = []
        for i, a in enumerate(f):
            reference.append(not any(j != i and all(b <= a) and any(b < a)
                                     for j, b in enumerate(f)))
        np.testing.assert_array_equal(pareto_mask(f), reference)
        self.assertEqual(sum(reference), 7)
        np.testing.assert_array_equal(pareto_mask([[1,2],[2,1],[2,2],[1,2]]),
                                      [True, True, False, True])

    def test_rank_and_crowding(self):
        rank, crowd = rank_and_crowding([[0,2],[1,1],[2,0],[2,2]])
        np.testing.assert_array_equal(rank, [0,0,0,1])
        self.assertTrue(np.isinf(crowd[0]) and np.isinf(crowd[2]))
        self.assertAlmostEqual(crowd[1], 2.)

    def test_ga_pso_return_evaluated_feasible_gene(self):
        for method in (genetic_search, particle_search):
            a, score_a, calls = method(self.cost, seed=31)
            b, score_b, _ = method(self.cost, seed=31)
            np.testing.assert_array_equal(a, b)
            self.assertEqual(score_a, score_b)
            self.assertEqual(score_a, self.cost[tuple(a)])
            self.assertEqual(calls, 504)
            self.assertAlmostEqual(score_a, self.cost.min(), places=9)

    def test_nsga2_feasibility_and_quality(self):
        genes, f, calls = nsga2_search(self.vector, seed=31)
        self.assertTrue(np.isfinite(f).all())
        np.testing.assert_array_equal(f, self.vector[tuple(genes.T)])
        self.assertTrue(pareto_mask(f).all())
        self.assertEqual(calls, 504)
        all_f = self.vector[np.isfinite(self.vector).all(axis=-1)]
        exact = set(map(tuple, all_f[pareto_mask(all_f)]))
        self.assertGreaterEqual(len(exact & set(map(tuple, f))), 5)


if __name__ == "__main__":
    unittest.main()
