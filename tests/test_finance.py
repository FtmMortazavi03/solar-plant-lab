"""
File: test_finance.py
Creator: Fatemehsadat Mortazavi
Purpose: Verify discounting, financing, energy and stochastic invariants.
"""

from dataclasses import replace
import unittest

import numpy as np
import pandas as pd

from solar_plant_lab.finance import Project, breakeven_ppa, cash_flows, crf, irr, metrics, npv, payback
from solar_plant_lab.lessons.operations.ch27_reliability import reference_profile
from solar_plant_lab.lessons.planning.ch28_techno_economics import energy_profile, monte_carlo, sizing_sweep


class FinanceTests(unittest.TestCase):
    def setUp(self):
        self.p = Project()
        self.f = cash_flows(self.p)

    def test_annuity_and_zero_rate(self):
        self.assertAlmostEqual(npv(.08, [-100]+[100*crf(.08, 12)]*12), 0)
        self.assertAlmostEqual(crf(0, 10), .1)
        self.assertAlmostEqual(payback([-100, 25, 25, 25, 25]), 4)

    def test_reference_energy(self):
        self.assertAlmostEqual(energy_profile(1.25)[0], 10*reference_profile().sum()/1000)
        self.assertAlmostEqual(self.f.energy_MWh.iloc[1], self.p.energy_mwh*self.p.availability)

    def test_debt(self):
        self.assertAlmostEqual(self.f.principal_USD.sum(), self.p.capex*self.p.debt_fraction)
        self.assertAlmostEqual(self.f.debt_balance_USD.iloc[12], 0)
        np.testing.assert_allclose(self.f.debt_service_USD.iloc[1:13], self.f.debt_service_USD.iloc[1])
        self.assertTrue(self.f.DSCR.iloc[13:].isna().all())
        np.testing.assert_allclose(self.f.equity_CF_USD.iloc[1:],
            (self.f.CFADS_USD-self.f.debt_service_USD).iloc[1:])

    def test_irr_and_breakeven(self):
        self.assertAlmostEqual(npv(irr(self.f.project_CF_USD), self.f.project_CF_USD), 0, places=4)
        self.assertTrue(np.isnan(irr([-100, 230, -132])))
        self.assertAlmostEqual(metrics(replace(self.p, ppa=breakeven_ppa(self.p)))["project_NPV_USD"], 0, places=4)

    def test_lcoe_identity(self):
        level = metrics(self.p)["LCOE_USD_per_MWh"]
        costs = self.f.opex_USD+self.f.replacement_USD+self.f.net_closure_USD
        flows = level*self.f.energy_MWh-costs
        flows.iloc[0] = -self.p.capex
        self.assertAlmostEqual(npv(self.p.project_rate, flows), 0, places=5)

    def test_no_debt_in_unlevered_metric(self):
        other = replace(self.p, debt_fraction=0)
        self.assertAlmostEqual(metrics(other)["project_NPV_USD"], metrics(self.p)["project_NPV_USD"])
        self.assertTrue(cash_flows(other).DSCR.isna().all())

    def test_monotonicity_and_regression(self):
        self.assertGreater(metrics(replace(self.p, ppa=70))["project_NPV_USD"], metrics(self.p)["project_NPV_USD"])
        self.assertAlmostEqual(metrics(self.p)["project_NPV_USD"], 2614934.4246, places=3)
        table = sizing_sweep()
        self.assertEqual(table.loc[table.LCOE_USD_per_MWh.idxmin(), "dc_ac_ratio"], 1.6)

    def test_mc_reproducibility(self):
        a, b = monte_carlo(100, 28), monte_carlo(100, 28)
        pd.testing.assert_frame_equal(a, b)
        self.assertTrue(np.isfinite(a.to_numpy()).all())
        self.assertLess(a.year1_energy_MWh.quantile(.1), a.year1_energy_MWh.quantile(.5))

    def test_invalid_inputs(self):
        for kwargs in ({"capex": -1}, {"degradation": 1}, {"debt_term": 31}):
            with self.assertRaises(ValueError):
                Project(**kwargs)


if __name__ == "__main__":
    unittest.main()
