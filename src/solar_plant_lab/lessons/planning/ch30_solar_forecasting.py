"""
File: ch30_solar_forecasting.py
Creator: Fatemehsadat Mortazavi
Purpose: Reproducible 1-hour/24-hour forecasting and calibration benchmark.

All weather, power and issue-indexed forecast data are synthetic. The noisy
weather proxy has assumed skill and is not an actual archived NWP forecast.
"""

import numpy as np
import pandas as pd

from solar_plant_lab.forecasting import (conformal_radius, chronological_split,
    feature_frame, fit_candidates, interval_scores, prediction_interval,
    scores, synthetic_forecast, synthetic_weather)


def experiment():
    """Fit and evaluate two separate direct-horizon models.

    Years 1–2 train, year 3 validation, year 4 interval calibration,
    year 5 held-out test; boundary-crossing issues are excluded.
    """
    weather=synthetic_weather()
    point_rows,interval_rows,validation_rows,forecasts=[],[],[],[]
    for horizon in (1,24):
        frame=feature_frame(weather,synthetic_forecast(weather,horizon),horizon)
        tr,va,cal,te=chronological_split(frame)
        models,validation=fit_candidates(tr,va)
        for name,value in validation.items():
            validation_rows.append(dict(horizon_h=horizon,model=name,validation_RMSE_MW=value))
        predictions={"persistence":te.persistence_MW.to_numpy(),
            "smart_persistence":te.smart_MW.to_numpy(),
            "weather_physics":te.weather_model_MW.to_numpy()}
        predictions.update({n:m.predict(te) for n,m in models.items()})
        day=te.daylight.to_numpy()
        actual=te.actual_MW.to_numpy()
        ref=scores(actual[day],predictions["smart_persistence"][day])["RMSE_MW"]
        for name,p in predictions.items():
            d=scores(actual[day],p[day])
            point_rows.append(dict(horizon_h=horizon,model=name,daylight_n=int(day.sum()),
                **d,skill_vs_smart=1-d["RMSE_MW"]/ref,
                all_hours_RMSE_MW=scores(actual,p)["RMSE_MW"],
                energy_bias_MWh=float(np.sum(p-actual))))
        # Predeclared interval model, tree depth tuned on validation only.
        m=models["hybrid_gbt"]
        cal_day=cal.daylight.to_numpy()
        radius=conformal_radius(cal.actual_MW.to_numpy()[cal_day],m.predict(cal)[cal_day])
        p=predictions["hybrid_gbt"]
        lo,hi=prediction_interval(p,day,radius)
        interval_rows.append(dict(horizon_h=horizon,model="hybrid_gbt",
            chosen_tree=m.name,calibration_daylight_n=int(cal_day.sum()),
            radius_MW=radius,**interval_scores(actual[day],lo[day],hi[day]),
            all_hours_coverage_pct=interval_scores(actual,lo,hi)["coverage_pct"]))
        detail=te[["issue_hour","target_hour","daylight","actual_MW"]].copy()
        detail.insert(0,"horizon_h",horizon)
        for name,pred in predictions.items():
            detail[name+"_MW"]=pred
        detail["lower_MW"],detail["upper_MW"]=lo,hi
        forecasts.append(detail)
    return (pd.DataFrame(point_rows),pd.DataFrame(interval_rows),
            pd.DataFrame(validation_rows),pd.concat(forecasts,ignore_index=True))


def study():
    """Default chapter contract: daylight error by model and direct lead."""
    metrics,_,_,_=experiment()
    metrics["case"]=metrics.horizon_h.astype(str)+" h / "+metrics.model
    return metrics,"case","RMSE_MW"
