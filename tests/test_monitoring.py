"""
File: test_monitoring.py
Creator: Fatemehsadat Mortazavi
Purpose: Test residuals, peer isolation, alarms, state tracking and data alignment.
"""

import tempfile
import unittest
from pathlib import Path

import numpy as np
from solar_plant_lab.lessons.operations.ch25_digital_twin import evaluate, simulate
from solar_plant_lab.monitoring import (
    cusum, ewma, metrics, peer_residuals, persist, residuals, robust_threshold, scalar_kalman,
)
from solar_plant_lab.telemetry import align_exact, read_telemetry


class MonitoringTests(unittest.TestCase):
    def test_residuals_and_peer_isolation(self):
        r = residuals([[90, 100, 100], [90, 90, 90], [1, 2, 3]],
                      [100, 100, 0], [True, True, True])
        local, common = peer_residuals(r)
        self.assertAlmostEqual(local[0, 0], .1)
        np.testing.assert_allclose(local[1], 0)
        self.assertAlmostEqual(common[1], .1)
        self.assertTrue(np.isnan(r[2]).all())

    def test_robust_threshold(self):
        center, width = robust_threshold([0, 0, 0, 10])
        self.assertEqual(center, 0)
        self.assertEqual(width, .035)
        with self.assertRaises(ValueError):
            robust_threshold([])

    def test_persistence_gaps(self):
        np.testing.assert_array_equal(persist(np.array([True, True, False, True, True, True])),
                                      [False, False, False, False, False, True])

    def test_state_estimators(self):
        np.testing.assert_allclose(ewma([0, 1, np.nan, 2], .5), [0, .5, np.nan, 2])
        np.testing.assert_allclose(cusum([.02, .02, np.nan, .01], .01), [.01, .02, np.nan, 0])
        x, p = scalar_kalman([1, np.nan], .1, .2, variance=.1)
        self.assertAlmostEqual(x[0], .5)
        self.assertAlmostEqual(x[1], .5)
        self.assertAlmostEqual(p[1], .2)

    def test_metrics_and_regression(self):
        self.assertTrue(np.isnan(metrics([False], [False], [True])["precision"]))
        d = simulate()
        scores = evaluate(d).set_index("detector")
        self.assertAlmostEqual(scores.loc["local", "precision"], 1.)
        self.assertAlmostEqual(scores.loc["local", "recall"], .6352, places=4)
        self.assertAlmostEqual(scores.loc["common", "recall"], .7297, places=4)
        self.assertFalse((d["train"] & d["test"]).any())
        self.assertFalse(d["eligible"][d["curtailment"]].any())

    def test_telemetry(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "data.csv"
            path.write_text("timestamp,power_kw\n2025-01-01T00:00:00+00:00,10\n")
            a = read_telemetry(path, ("power_kw",))
            self.assertEqual(len(align_exact(a, a)), 1)
            path.write_text("timestamp,power_kw\n2025-01-01T01:00:00Z,10\n")
            b = read_telemetry(path, ("power_kw",))
            with self.assertRaises(ValueError):
                align_exact(a, b)
            path.write_text("timestamp,power_kw\n2025-01-01T00:00:00,10\n")
            with self.assertRaises(ValueError):
                read_telemetry(path, ("power_kw",))
