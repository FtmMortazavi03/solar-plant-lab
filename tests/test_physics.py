"""
File: test_physics.py
Creator: Fatemehsadat Mortazavi
Purpose: Analytical invariants and regression tests of numerical models.

Educational implementation; see docs/ for assumptions and provenance.
"""

import unittest
import numpy as np
from solar_plant_lab.physics import (
    energy_kwh,
    sun_vector,
    poa_isotropic,
    faiman,
    dc_power,
    inverter,
    single_diode,
    two_diode,
    voltage_temperature,
)


class PhysicalModelsTest(unittest.TestCase):
    """Check equations against known limits and physical balances."""

    def test_energy_units(self):
        self.assertAlmostEqual(energy_kwh([600, 1400], 0.5), 1000)

    def test_energy_rejects_bad_interval(self):
        with self.assertRaises(ValueError):
            energy_kwh([1, 2], 0)

    def test_sun_norm(self):
        e, n, u = sun_vector(35, 172, np.arange(24) + 0.5)
        np.testing.assert_allclose(e * e + n * n + u * u, 1, atol=1e-12)

    def test_horizontal_transposition(self):
        e, n, u = sun_vector(35, 172, 12)
        ghi = 100 + 800 * u
        self.assertAlmostEqual(poa_isotropic(800, 100, ghi, (e, n, u), 0, 180), ghi)

    def test_temperature_zero_irradiance(self):
        self.assertAlmostEqual(faiman(0, 25, 2), 25)

    def test_temperature_wind(self):
        self.assertLess(faiman(900, 30, 4), faiman(900, 30, 1))

    def test_dc_stc(self):
        self.assertAlmostEqual(dc_power(1000, 1000, 25), 1000)

    def test_dc_temperature(self):
        self.assertLess(dc_power(1000, 800, 50), dc_power(1000, 800, 25))

    def test_inverter_balance(self):
        p = np.array([0, 500, 1100, 1500])
        ac, clip, conv = inverter(p, 1000)
        np.testing.assert_allclose(ac + clip + conv, p)
        self.assertTrue(np.all(ac <= 1000))

    def test_cold_voc(self):
        self.assertGreater(voltage_temperature(49.08, -0.0025, -15), 49.08)

    def test_diode_implicit_residual(self):
        v = np.linspace(0, 45, 20)
        i = single_diode(v)
        z = v + i * 0.35
        np.testing.assert_allclose(i - 9 + 1e-10 * np.expm1(z / 1.8) + z / 500, 0, atol=1e-8)
        self.assertTrue(np.all(np.diff(i) < 0))

    def test_double_diode_residual(self):
        v = np.linspace(0, 45, 20)
        i = two_diode(v)
        z = v + i * 0.35
        np.testing.assert_allclose(
            i - 9 + 1e-10 * np.expm1(z / 1.8) + 1e-6 * np.expm1(z / 3.6) + z / 500, 0, atol=1e-8
        )

    def test_jensen_clipping(self):
        rng = np.random.default_rng(42)
        p = rng.uniform(0, 2000, (1000, 2))
        self.assertTrue(
            np.all(np.minimum(p, 1000).mean(axis=1) <= np.minimum(p.mean(axis=1), 1000) + 1e-10)
        )


if __name__ == "__main__":
    unittest.main()
