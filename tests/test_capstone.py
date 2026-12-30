"""
File: test_capstone.py
Creator: Fatemehsadat Mortazavi
Purpose: Independent capstone integer, energy, accounting and risk checks.
"""

import importlib.util
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

from solar_plant_lab.capstone import (
    Design, electrical, synthetic_weather, validate_weather, hourly_energy,
    energy_metrics, losses, costs, accounts, screen_designs, selected_design,
    risk, risk_summary, SCENARIOS,
)


class CapstoneTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.met=synthetic_weather()
        cls.grid=screen_designs(cls.met)
        cls.des,cls.best=selected_design(cls.grid)
        cls.h=hourly_energy(cls.des,cls.met)

    def test_integer_counts_and_mppt(self):
        e=electrical(Design(26,26,30,.55))
        self.assertEqual(e["total_modules"],27040)
        self.assertEqual(e["total_strings"],1040)
        self.assertAlmostEqual(e["dc_MWp"],14.872)
        self.assertEqual(sum(e["mppt_allocation"]),26)
        self.assertEqual(list(e["mppt_allocation"]).count(3),2)
        self.assertEqual(list(e["mppt_allocation"]).count(2),10)

    def test_electrical_boundary_cases(self):
        valid=electrical(Design(26,26,30,.55))
        self.assertAlmostEqual(valid["voc_cold_V"],26*49.8*(1+.0028*35)*1.02)
        self.assertAlmostEqual(valid["vmp_hot_V"],26*41.5*(1-.003*50))
        self.assertTrue(valid["electrical_pass"])
        self.assertFalse(electrical(Design(24,26,30,.55))["electrical_pass"])
        self.assertFalse(electrical(Design(27,26,30,.55))["electrical_pass"])
        self.assertFalse(electrical(Design(26,28,30,.55))["electrical_pass"])

    def test_weather_contract(self):
        self.assertEqual(len(validate_weather(self.met)),8760)
        for bad in (self.met.iloc[:-1],self.met.assign(month=1),self.met.assign(wind_ms=-1),
                    self.met.assign(hour=0),self.met.assign(sun_south=2)):
            with self.assertRaises(ValueError):
                validate_weather(bad)

    def test_night_and_power_limits(self):
        self.assertTrue((self.h.grid_MW>=0).all())
        self.assertTrue((self.h.grid_MW<=10).all())
        self.assertEqual(self.h.loc[self.met.sun_up_z<=0,"grid_MW"].sum(),0)
        limited=hourly_energy(self.des,self.met,grid_limit=5)
        self.assertAlmostEqual(limited.grid_MW.max(),5)
        self.assertTrue((limited.grid_MW<=self.h.grid_MW+1e-10).all())

    def test_loss_telescopes(self):
        l=losses(self.h)
        expected=self.h.ideal_dc_MW.sum()-self.h.grid_MW.sum()
        self.assertAlmostEqual(l.loss_MWh.sum(),expected,places=8)
        np.testing.assert_allclose(l.output_MWh.iloc[:-1],l.input_MWh.iloc[1:])
        self.assertAlmostEqual(l.loc[l.stage=="ac_clipped","loss_pct_previous"].iloc[0],
                               100*energy_metrics(self.h,self.des)["clip_fraction"])

    def test_monthly_and_pr(self):
        m=energy_metrics(self.h,self.des)
        annual=self.h.grid_MW.sum()
        self.assertAlmostEqual(self.h.groupby("month").grid_MW.sum().sum(),annual)
        self.assertAlmostEqual(m["pr"],annual/(14.872*self.h.poa_unshaded_Wm2.sum()/1000))
        self.assertAlmostEqual(m["capacity_factor_ac"],annual/(10*8760))
        self.assertAlmostEqual(annual,24970.731452793,places=5)

    def test_cashflows_independent_two_year(self):
        cash,m=accounts(100,1000,100,tariff=10,rate=0,years=2,
                        degradation=.1,replacement=0,closure=50)
        # Year 1 net=900, year 2 net=750, initial=-1000.
        np.testing.assert_allclose(cash.net_cash_USD,[-1000,900,750])
        self.assertAlmostEqual(m["npv_USD"],650.)
        self.assertAlmostEqual(m["lcoe_USD_MWh"],1250/190)

    def test_cashflow_consistency(self):
        f,m=accounts(self.h.grid_MW.sum(),*costs(self.des))
        self.assertAlmostEqual(m["npv_USD"],f.discounted_cash_USD.sum(),places=7)
        self.assertAlmostEqual(m["lcoe_USD_MWh"],
            np.sum(f.cost_USD/1.08**f.year)/np.sum(f.energy_MWh/1.08**f.year))
        self.assertAlmostEqual(m["npv_USD"],3719273.6370,places=3)

    def test_exact_grid_and_constraints(self):
        g=self.grid
        self.assertEqual(len(g),540)
        self.assertEqual(int(g.electrical_pass.sum()),255)
        self.assertEqual(int(g.feasible.sum()),225)
        self.assertEqual(self.des,Design(26,26,30,.55))
        np.testing.assert_array_equal(g.feasible,g.electrical_pass & (g.land_ha<=20) &
            (g.capex_USD*1.12<=12e6) & (g.clip_fraction_nominal<=.05))
        ok=g[g.feasible]
        self.assertAlmostEqual(self.best.worst_npv_USD,ok.worst_npv_USD.max())
        self.assertLess(self.best.worst_npv_USD,0)

    def test_pareto_by_independent_pairwise_loop(self):
        ok=self.grid[self.grid.feasible]
        objs=list(zip(ok.worst_npv_USD,ok.land_ha))
        expected=[not any(bn>=a and bl<=l and (bn>a or bl<l) for bn,bl in objs)
                  for a,l in objs]
        np.testing.assert_array_equal(ok.pareto,expected)
        self.assertEqual(sum(expected),17)

    def test_risk_quantile_and_reproducibility(self):
        first=risk(self.des,self.met,n=16,seed=32)
        second=risk(self.des,self.met,n=16,seed=32)
        pd.testing.assert_frame_equal(first,second)
        s=risk_summary(first)
        self.assertLessEqual(s["p95_MWh"],s["p90_MWh"])
        self.assertLessEqual(s["p90_MWh"],s["p50_MWh"])
        d=first.iloc[0]
        sampled=hourly_energy(self.des,self.met,d.resource_factor,d.availability)
        self.assertAlmostEqual(d.energy_MWh,sampled.grid_MW.sum()*d.annual_model_factor)
        c,o=costs(self.des)
        _,m=accounts(d.energy_MWh,c*d.capex_factor,o,65*d.tariff_factor)
        self.assertAlmostEqual(m["npv_USD"],d.npv_USD,places=6)

    def test_monthly_comparison_fixture(self):
        p=Path(__file__).resolve().parents[1]/"examples/28-32_planning/32_capstone/compare_pvsyst.py"
        spec=importlib.util.spec_from_file_location("chapter32_compare",p)
        mod=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        ref=pd.DataFrame(dict(month=np.arange(1,13),energy_MWh=np.full(12,100.)))
        model=ref.assign(energy_MWh=105.)
        _,s=mod.compare(model,ref)
        self.assertEqual(s["annual_bias_pct"],5.)
        self.assertEqual(s["monthly_RMSE_MWh"],5.)
        with self.assertRaises(ValueError):
            mod.compare(model.iloc[:-1],ref)


if __name__=="__main__":
    unittest.main()
