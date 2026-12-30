"""
File: test_forecasting.py
Creator: Fatemehsadat Mortazavi
Purpose: Verify leakage exclusions, forecast metrics and held-out regression.
"""

import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from solar_plant_lab.forecasting import (FEATURES, HOURS_YEAR, chronological_split,
    conformal_radius, feature_frame, interval_scores, physical_clip, pinball_loss,
    prediction_interval, pv_power, read_hourly_csv, scores, synthetic_forecast,
    synthetic_weather)
from solar_plant_lab.lessons.planning.ch30_solar_forecasting import experiment


class ForecastingTests(unittest.TestCase):
    def test_power_and_night(self):
        np.testing.assert_array_equal(pv_power([0,1500],[25,25]),[0,10])
        self.assertLess(pv_power(500,35),pv_power(500,20))
        np.testing.assert_array_equal(physical_clip([-1,11,4],[True,True,False]),[0,10,0])

    def test_known_metrics(self):
        m=scores([1,2,3],[2,0,3])
        self.assertAlmostEqual(m["MAE_MW"],1)
        self.assertAlmostEqual(m["RMSE_MW"],np.sqrt(5/3))
        self.assertAlmostEqual(m["bias_MW"],-1/3)
        self.assertAlmostEqual(pinball_loss([2,0],[1,1],.9),.5)

    def test_conformal_rank(self):
        self.assertEqual(conformal_radius([1,2,3,4],[0,0,0,0],alpha=.4),3)
        lo,hi=prediction_interval([.2,9.9,0],[True,True,False],1)
        np.testing.assert_allclose(lo,[0,8.9,0])
        np.testing.assert_allclose(hi,[1.2,10,0])
        self.assertEqual(interval_scores([0,11],[0,8],[1,10])["coverage_pct"],50)

    def test_causal_future_mutation(self):
        w=synthetic_weather(1)
        for h in (1,24):
            f=synthetic_forecast(w,h)
            row=f.loc[f.issue_hour==500]
            first=feature_frame(w,row,h)
            altered=w.copy()
            altered.loc[501:,"actual_MW"]=9.9
            second=feature_frame(altered,row,h)
            np.testing.assert_allclose(first[list(FEATURES)],second[list(FEATURES)])
            self.assertNotEqual(first.actual_MW.iloc[0],second.actual_MW.iloc[0])

    def test_boundaries(self):
        w=synthetic_weather()
        for h in (1,24):
            frame=feature_frame(w,synthetic_forecast(w,h),h)
            parts=chronological_split(frame)
            for left,right in zip(parts[:-1],parts[1:]):
                self.assertLess(left.target_hour.max(),right.issue_hour.min())
            self.assertEqual(parts[-1].issue_hour.min(),4*HOURS_YEAR)
            self.assertTrue((parts[-1].target_hour-parts[-1].issue_hour==h).all())

    def test_bad_issue_timestamp(self):
        w=synthetic_weather(1)
        f=synthetic_forecast(w,1)
        f.loc[10,"target_hour"]=10
        with self.assertRaises(ValueError):
            feature_frame(w,f,1)

    def test_csv_validation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            clock=pd.date_range("2001-01-01",periods=60,freq="h",tz="UTC")
            obs=pd.DataFrame(dict(timestamp_utc=clock.astype(str),
                actual_MW=np.ones(60),clear_power_MW=np.full(60,2.)))
            f=pd.DataFrame(dict(issue_utc=clock[:-1].astype(str),target_utc=clock[1:].astype(str),
                ghi_forecast=np.full(59,200.),temperature_forecast_C=np.full(59,22.)))
            obs.to_csv(p/"obs.csv",index=False)
            f.to_csv(p/"f.csv",index=False)
            self.assertFalse(read_hourly_csv(p/"obs.csv",p/"f.csv",1).empty)
            obs.drop(index=11).to_csv(p/"obs.csv",index=False)
            with self.assertRaises(ValueError):
                read_hourly_csv(p/"obs.csv",p/"f.csv",1)

    def test_benchmark_regression(self):
        m,i,v,detail=experiment()
        self.assertEqual(len(m),14)
        # Allow minor cross-platform boosting variation; test all physical bounds.
        one=m.loc[(m.horizon_h==1)&(m.model=="hybrid_gbt")].iloc[0]
        self.assertAlmostEqual(one.RMSE_MW,.5124,delta=.025)
        self.assertGreater(one.skill_vs_smart,.3)
        self.assertTrue((i.coverage_pct.between(85,95)).all())
        self.assertTrue((detail.upper_MW>=detail.lower_MW).all())
        self.assertTrue((detail.filter(regex="_gbt_MW$")>=0).all().all())
        self.assertTrue((detail.filter(regex="_gbt_MW$")<=10).all().all())
        self.assertTrue((detail.loc[~detail.daylight,"hybrid_gbt_MW"]==0).all())
        self.assertEqual(len(v),10)


if __name__ == "__main__":
    unittest.main()
