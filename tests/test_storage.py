"""
File: test_storage.py
Creator: Fatemehsadat Mortazavi
Purpose: Check physical balances, LP optimality, bounds and numerical models.
"""

import unittest

import numpy as np

from solar_plant_lab.storage import (Battery, ecm_step, illustrative_soh, no_storage,
    optimal_dispatch, rule_dispatch, summarize, thermal_step)
from solar_plant_lab.lessons.planning.ch29_battery_storage import scenarios, financial_summary


class StorageTests(unittest.TestCase):
    def assert_balance(self, f, b, dt=1):
        np.testing.assert_allclose(f.pv_MW+f.discharge_MW,
            f.charge_MW+f.export_MW+f.curtailment_MW, atol=1e-8)
        np.testing.assert_allclose(f.stored_end_MWh-f.stored_start_MWh,
            dt*(b.eta_charge*f.charge_MW-f.discharge_MW/b.eta_discharge), atol=1e-8)
        s = summarize(f, b, dt)
        self.assertAlmostEqual(s["pv_MWh"], s["export_MWh"]+s["curtailment_MWh"]+
                               s["loss_MWh"]+s["end_minus_start_MWh"], places=6)
        self.assertTrue((f.soc_end >= b.soc_min-1e-8).all() if b.energy_MWh else True)
        self.assertTrue((f.soc_end <= b.soc_max+1e-8).all())
        self.assertTrue((np.minimum(f.charge_MW, f.discharge_MW) < 1e-7).all())

    def test_exact_two_step_arbitrage(self):
        # Independent hand optimum: charge exactly 1 MWh at zero price,
        # return 0.8*0.9=0.72 MWh at USD 100/MWh.
        b = Battery(1, 1, .8, .9, 0, 1)
        f = optimal_dispatch([1,0], [0,100], 1, b, cycle_steps=None)
        self.assertAlmostEqual(f.charge_MW.iloc[0], 1)
        self.assertAlmostEqual(f.discharge_MW.iloc[1], .72)
        self.assertAlmostEqual(f.revenue_USD.sum(), 72)
        self.assert_balance(f, b)

    def test_no_profitable_cycle(self):
        b = Battery(1, 1, .9, .9, 0, 1)
        f = optimal_dispatch([1,0], [100,100], 1, b, cycle_steps=None)
        self.assertAlmostEqual(f.charge_MW.sum(), 0)
        self.assertAlmostEqual(f.revenue_USD.sum(), 100)

    def test_half_hour_energy(self):
        b = Battery(1, 2, .95, .95, 0, 1)
        f = optimal_dispatch([2,0], [0,100], 2, b, dt=.5, cycle_steps=None)
        self.assertAlmostEqual(summarize(f,b,.5)["discharge_MWh"], .9025)
        self.assert_balance(f,b,.5)

    def test_power_and_soc_limits(self):
        b = Battery(2, 1, 1, 1, .25, .75)
        f = optimal_dispatch([10,0], [10,100], 1, b, cycle_steps=None)
        self.assertAlmostEqual(f.stored_end_MWh.iloc[0], 1.5)
        self.assertAlmostEqual(f.discharge_MW.iloc[1], 1)
        self.assertTrue((f.export_MW <= 1+1e-9).all())
        self.assert_balance(f,b)

    def test_zero_storage_and_rule(self):
        pv, price = [3,0], [40,130]
        base = no_storage(pv,price,2)
        b = Battery(2, 1, 1, 1, 0, 1)
        rule = rule_dispatch(pv,price,2,b,[False,True])
        self.assertAlmostEqual(base.export_MW.sum(),2)
        self.assertAlmostEqual(rule.export_MW.sum(),3)
        f = optimal_dispatch(pv,price,2,Battery(0,0))
        np.testing.assert_allclose(f.export_MW,base.export_MW)
        self.assert_balance(rule,b)

    def test_annual_regression_and_objective(self):
        frames = scenarios()
        b = Battery()
        for name in ("optimal","surplus_rule"):
            self.assert_balance(frames[name],b)
        x, y = frames["optimal"], frames["surplus_rule"]
        self.assertGreaterEqual((x.revenue_USD-x.variable_wear_USD).sum(),
                                (y.revenue_USD-y.variable_wear_USD).sum())
        self.assertAlmostEqual(x.discharge_MW.sum(),3328.8,places=5)
        self.assertAlmostEqual(financial_summary(x,frames["no_storage"],b)
                               ["incremental_NPV_USD"],131443.0829,places=2)
        np.testing.assert_allclose(x.stored_end_MWh.iloc[23::24],1.2,atol=1e-8)

    def test_cell_ecm(self):
        soc, v, terminal = ecm_step(.75,0,50,100,3.3,.002,.003,5000,15)
        self.assertAlmostEqual(soc,.75-50*15/360000)
        self.assertAlmostEqual(v,.15*(1-np.exp(-1)))
        self.assertAlmostEqual(terminal,3.2-v)
        self.assertLess(ecm_step(soc,v,0,100,3.3,.002,.003,5000,15)[1],v)

    def test_thermal_and_soh(self):
        self.assertAlmostEqual(thermal_step(25,25,10,0,100,10),26)
        self.assertAlmostEqual(thermal_step(25,25,10,2,100,50),30-5*np.exp(-1))
        self.assertEqual(illustrative_soh(0,0),1)
        self.assertLess(illustrative_soh(5,1000),illustrative_soh(2,100))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            Battery(0,1)
        with self.assertRaises(ValueError):
            optimal_dispatch([1,0],[1,-1],1,Battery())
        with self.assertRaises(ValueError):
            ecm_step(0,0,1,1,3.3,.01,.01,100,1)


if __name__ == "__main__":
    unittest.main()
