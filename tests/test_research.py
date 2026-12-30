"""
File: test_research.py
Creator: Fatemehsadat Mortazavi
Purpose: Regression of chapter 23/24 models and data integrity checks.

Educational implementation; see docs/ for assumptions and provenance.
"""

import unittest
import tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from solar_plant_lab.plant import utility_case
from solar_plant_lab.weather import synthetic_year
from solar_plant_lab.research import (
    validation_metrics,
    thermal_calibration,
    monte_carlo_energy,
    sobol_exact,
    block_bootstrap,
    compare_exports,
)


class ResearchTest(unittest.TestCase):
    """Exercise offline reproducible studies and error handling."""

    def test_weather_closure(self):
        w = synthetic_year()
        self.assertEqual(len(w), 8760)
        np.testing.assert_allclose(w.ghi, w.dhi + w.dni * np.maximum(w.u, 0))

    def test_metrics_known(self):
        s = validation_metrics([100, 200, 300, 400], [120, 190, 280, 410])
        self.assertAlmostEqual(s["MBE"], 0.0)
        self.assertAlmostEqual(s["MAE"], 15.0)
        self.assertAlmostEqual(s["RMSE"], np.sqrt(250))
        self.assertAlmostEqual(s["R2"], 0.98)

    def test_bad_metrics(self):
        with self.assertRaises(ValueError):
            validation_metrics([1, 2], [1, np.nan])

    def test_utility_case_regression(self):
        r = utility_case()
        self.assertAlmostEqual(r["export_MWh"], 49534.0818378, places=3)
        self.assertAlmostEqual(r["net_MWh"], r["export_MWh"] - r["import_MWh"], places=7)
        self.assertAlmostEqual(r["monthly_MWh"].sum(), r["export_MWh"], places=7)
        self.assertLessEqual(r["max_export_kW"], 15000 + 1e-5)

    def test_cap_monotonic(self):
        self.assertLess(utility_case(cap_kw=14000)["export_MWh"], utility_case()["export_MWh"])

    def test_calibration(self):
        p, a, m = thermal_calibration()
        self.assertEqual(a["train"].sum(), 2347)
        self.assertEqual(a["test"].sum(), 1174)
        self.assertAlmostEqual(p[0], 22.88167186, places=3)
        self.assertLess(m.loc["calibrated", "RMSE"], m.loc["baseline", "RMSE"])

    def test_monte_carlo(self):
        e = monte_carlo_energy()
        self.assertAlmostEqual(np.quantile(e, 0.1), 14006.0891, places=2)
        self.assertLess(np.quantile(e, 0.1), np.quantile(e, 0.5))

    def test_sobol(self):
        s = sobol_exact()
        self.assertTrue((s.ST >= s.S1).all())
        self.assertAlmostEqual(s.S1.sum() + 16 / 55, 1)

    def test_constant_bootstrap(self):
        np.testing.assert_allclose(block_bootstrap(np.full((4, 24), 2.0), n_boot=40), [2, 2])

    def test_export_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / "a.csv"
            b = Path(tmp) / "b.csv"
            data = pd.DataFrame(
                dict(timestamp=["2025-01-01T00:00:00Z", "2025-01-01T01:00:00Z"], energy_kwh=[0, 5])
            )
            data.to_csv(a, index=False)
            data.to_csv(b, index=False)
            aligned, m = compare_exports(a, b)
            self.assertEqual(m["RMSE"], 0)
            data.loc[1, "timestamp"] = "2025-01-01T02:00:00Z"
            data.to_csv(b, index=False)
            with self.assertRaises(ValueError):
                compare_exports(a, b)


if __name__ == "__main__":
    unittest.main()
