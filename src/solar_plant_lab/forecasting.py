"""
File: forecasting.py
Creator: Fatemehsadat Mortazavi
Purpose: Causal hourly forecasting features, chronological splits and scores.

All powers are MW. The synthetic clock uses 365-day years and one-hour bins.
The reference clear-power curve is simplified, not a calibrated clear-sky model.
The synthetic weather forecast is a noisy proxy of target weather generated
offline, not an actual NWP archive or evidence of operational skill.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

HOURS_YEAR = 8760
RATED_MW = 10.0
FEATURES = ("clear_target_MW", "power_issue_MW", "power_lag1_MW",
            "power_target_lag24_MW", "rolling3_MW", "smart_MW",
            "weather_model_MW", "ghi_forecast", "temperature_forecast_C",
            "hour_sin", "hour_cos", "year_sin", "year_cos")


def pv_power(ghi, ambient_C, dc_MWp=12.5, ac_MW=RATED_MW):
    """Illustrative temperature-adjusted physical AC model; vectorized."""
    g, ta = np.asarray(ghi, dtype=float), np.asarray(ambient_C, dtype=float)
    if (not np.isfinite(g).all() or not np.isfinite(ta).all() or
            (g < 0).any() or not np.isfinite(dc_MWp) or
            not np.isfinite(ac_MW) or min(dc_MWp, ac_MW) <= 0):
        raise ValueError("Invalid physical-model inputs.")
    cell_C = ta + .03*g
    dc = dc_MWp*g/1000*np.maximum(0, 1-.0035*(cell_C-25))
    return np.clip(.96*dc, 0, ac_MW)


def synthetic_weather(years=5, seed=30):
    """Generate continuous illustrative weather and measured AC power.

    Latent clear-sky transmission combines daily and autocorrelated cloud
    components. The actual generation includes independent observation noise
    and rare unannounced derates. There are no measured site data.
    """
    if not isinstance(years, int) or years < 1:
        raise ValueError("Positive integer number of synthetic years required.")
    rng = np.random.default_rng(seed)
    n = HOURS_YEAR*years
    t = np.arange(n)
    hour = t%24+.5
    day = t//24
    season = np.sin(2*np.pi*(day%365-80)/365)
    clear = 1000*(.85+.15*season)*np.maximum(0, np.sin(np.pi*(hour-6)/12))
    air_ref = 20+9*season+5*np.sin(2*np.pi*(hour-8)/24)
    cloud = np.empty(n)
    state = 0.0
    daily = rng.normal(0, .7, years*365)
    for i in range(n):
        state = .85*state + np.sqrt(1-.85**2)*rng.normal()
        cloud[i] = .18+.82/(1+np.exp(-(1.1+.8*daily[day[i]]+1.65*state)))
    g = clear*cloud
    air = air_ref + rng.normal(0, 1.2, n)
    base = pv_power(g, air)
    # Rare independent derates are deliberately not forecastable.
    derate = np.where(rng.random(n)<.008, rng.uniform(.4,.8,n), 1.)
    actual = np.where(clear>0, np.clip(base*derate+rng.normal(0,.06,n),0,RATED_MW),0)
    return pd.DataFrame(dict(hour_index=t, clear_ghi=clear, air_ref_C=air_ref,
        transmission=cloud, ghi_observed=g, air_observed_C=air, actual_MW=actual,
        clear_power_MW=pv_power(clear,air_ref)))


def synthetic_forecast(weather, horizon, seed=30):
    """Construct artificial issue-indexed weather forecasts for each horizon.

    This proxy intentionally uses latent target weather plus random forecast
    error in the offline generator, not in the feature builder. Its assumed
    quality is not inferred from field data; operational NWP must replace it.
    """
    if not isinstance(horizon,int) or not 1 <= horizon <= 24:
        raise ValueError("This example supports integer 1...24 hour leads.")
    n = len(weather)
    issue = np.arange(n-horizon)
    target = issue+horizon
    rng = np.random.default_rng(seed+1000+horizon)
    sd = .10+.13*(horizon-1)/23
    # Synthetic errors are correlated across issue times.
    error = np.empty(len(issue))
    state = 0.
    for i in range(len(issue)):
        state = .6*state+np.sqrt(1-.6**2)*rng.normal()
        error[i] = sd*state
    transmission = np.clip(weather.transmission.to_numpy()[target]+error,0,1.1)
    ghi = weather.clear_ghi.to_numpy()[target]*transmission
    ta = weather.air_observed_C.to_numpy()[target]+rng.normal(0,1.2+sd*4,len(issue))
    return pd.DataFrame(dict(issue_hour=issue,target_hour=target,
        ghi_forecast=ghi,temperature_forecast_C=ta))


def feature_frame(weather, issued, horizon):
    """Construct rows using observation timestamps <= issue and issued forecast.

    Observation delivery is assumed immediate. Every target is strictly future.
    Forecast provenance must be verified independently for real input archives.
    """
    if not isinstance(horizon,int) or not 1 <= horizon <= 24:
        raise ValueError("Expected integer lead within 1...24 hours.")
    if not np.array_equal(weather.hour_index.to_numpy(),np.arange(len(weather))):
        raise ValueError("Weather clock must be regular and indexed from zero.")
    issue = issued.issue_hour.to_numpy()
    target = issued.target_hour.to_numpy()
    if (not np.issubdtype(issue.dtype,np.integer) or
            not np.issubdtype(target.dtype,np.integer) or
            (target-issue != horizon).any() or (issue<0).any() or
            (target>=len(weather)).any() or (np.diff(issue)<=0).any()):
        raise ValueError("Invalid issue/target timestamps.")
    valid = (issue>=2) & (target>=24)
    issue, target = issue[valid], target[valid]
    f = issued.iloc[np.flatnonzero(valid)].reset_index(drop=True)
    actual = weather.actual_MW.to_numpy()
    clear = weather.clear_power_MW.to_numpy()
    # At lead <=24, yesterday's target-time measurement exists at issue time.
    prevday = target-24
    current = actual[issue]
    # Power-based clear index is undefined at night / low denominators.
    # At those times use yesterday's target-time index if available.
    index = np.full(len(issue),.65)
    np.divide(actual[prevday],clear[prevday],out=index,where=clear[prevday]>=.25)
    if horizon < 24:
        np.divide(current,clear[issue],out=index,where=clear[issue]>=.25)
    target_clear = clear[target]
    smart = np.clip(index,0,1.2)*target_clear
    daylight = target_clear>1e-10
    day = target//24
    hour = target%24
    frame = pd.DataFrame(dict(issue_hour=issue,target_hour=target,
        actual_MW=actual[target],daylight=daylight,clear_target_MW=target_clear,
        power_issue_MW=current,power_lag1_MW=actual[issue-1],
        power_target_lag24_MW=actual[prevday],
        rolling3_MW=(current+actual[issue-1]+actual[issue-2])/3,
        persistence_MW=np.where(daylight,current,0),
        smart_MW=np.where(daylight,np.clip(smart,0,RATED_MW),0),
        weather_model_MW=pv_power(f.ghi_forecast,f.temperature_forecast_C),
        ghi_forecast=f.ghi_forecast,temperature_forecast_C=f.temperature_forecast_C,
        hour_sin=np.sin(2*np.pi*hour/24),hour_cos=np.cos(2*np.pi*hour/24),
        year_sin=np.sin(2*np.pi*(day%365)/365),year_cos=np.cos(2*np.pi*(day%365)/365)))
    if not np.isfinite(frame.select_dtypes(include=np.number)).to_numpy().all():
        raise ValueError("Missing/nonfinite numeric values in forecast frame.")
    return frame


def chronological_split(frame, boundaries=(2*HOURS_YEAR,3*HOURS_YEAR,4*HOURS_YEAR,5*HOURS_YEAR)):
    """Train, validation, calibration, test with issue AND target inside block.

    Boundary-crossing rows are purged to ensure labels from the previous stage
    are known before an issue in the next stage. No shuffled split.
    """
    if len(boundaries)!=4 or any(b<=a for a,b in zip((0,*boundaries[:-1]),boundaries)):
        raise ValueError("Expected four increasing positive boundaries.")
    result = []
    for a,b in zip((0,*boundaries[:-1]),boundaries):
        part = frame.loc[(frame.issue_hour>=a)&(frame.target_hour<b)].copy()
        if part.empty:
            raise ValueError("Empty chronological partition.")
        result.append(part)
    return tuple(result)


def physical_clip(pred, day, rated=RATED_MW):
    """Respect known night and AC rating; no future measurements used."""
    return np.where(np.asarray(day,dtype=bool),np.clip(pred,0,rated),0.)


def scores(y, pred, rated=RATED_MW):
    """Point forecast metrics in MW, plus capacity-normalized RMSE and bias."""
    y,pred = np.asarray(y,dtype=float),np.asarray(pred,dtype=float)
    if (y.ndim!=1 or pred.shape!=y.shape or not len(y) or
            not np.isfinite(y).all() or not np.isfinite(pred).all() or rated<=0):
        raise ValueError("Invalid forecast inputs.")
    err = pred-y
    rmse = np.sqrt(np.mean(err**2))
    denom = np.sum((y-y.mean())**2)
    return dict(MAE_MW=float(np.mean(np.abs(err))), RMSE_MW=float(rmse),
        nRMSE_pct=100*rmse/rated, bias_MW=float(err.mean()),
        R2=1-np.sum(err**2)/denom if denom>0 else np.nan)


def conformal_radius(y,pred,alpha=.1):
    """Finite-sample split-conformal order statistic of absolute residuals.

    Formal marginal coverage requires exchangeability, which autocorrelated
    time series generally do not satisfy. Treat the interval as an empirical
    calibration experiment, not a guaranteed coverage claim.
    """
    y,pred=np.asarray(y,float),np.asarray(pred,float)
    if not 0<alpha<1 or y.shape!=pred.shape or y.ndim!=1 or not len(y):
        raise ValueError("Invalid calibration data or alpha.")
    residual=np.sort(np.abs(y-pred))
    if not np.isfinite(residual).all():
        raise ValueError("Nonfinite calibration data.")
    k=int(np.ceil((len(residual)+1)*(1-alpha)))
    return float(residual[k-1]) if k<=len(residual) else np.inf


def prediction_interval(pred, daylight, radius, rated=RATED_MW):
    """Clip interval to physical support, using known dark target hours."""
    if radius<0 or np.isnan(radius):
        raise ValueError("Radius must be nonnegative.")
    pred=np.asarray(pred,float)
    lo=np.where(daylight,np.maximum(0,pred-radius),0.)
    hi=np.where(daylight,np.minimum(rated,pred+radius),0.)
    return lo,hi


def interval_scores(y,lo,hi,alpha=.1):
    """Empirical coverage, average width and Winkler interval score."""
    y,lo,hi=map(lambda x:np.asarray(x,float),(y,lo,hi))
    if (not 0<alpha<1 or y.shape!=lo.shape or y.shape!=hi.shape or
            y.ndim!=1 or not len(y) or (lo>hi).any() or
            not all(np.isfinite(a).all() for a in (y,lo,hi))):
        raise ValueError("Invalid interval data.")
    width=hi-lo
    penalty=2/alpha*(np.maximum(lo-y,0)+np.maximum(y-hi,0))
    return dict(coverage_pct=100*np.mean((lo<=y)&(y<=hi)),
                width_MW=np.mean(width),interval_score_MW=np.mean(width+penalty))


@dataclass
class Fitted:
    """One selected model and its prediction convention."""
    model: object
    name: str
    residual: bool
    columns: tuple = FEATURES

    def predict(self,frame):
        with threadpool_limits(limits=1):
            p=self.model.predict(frame[list(self.columns)])
        if self.residual:
            p=p+frame.weather_model_MW.to_numpy()
        return physical_clip(p,frame.daylight)


def fit_candidates(train, validation):
    """Fit fixed ridge and gradient boosting candidates on train only.

    Select residual tree depth by validation daylight RMSE. Never fit on the
    calibration or test blocks. A no-weather ridge is an ablation.
    """
    tr=train.loc[train.daylight]
    va=validation.loc[validation.daylight]
    no_weather=tuple(c for c in FEATURES if c not in
        ("weather_model_MW","ghi_forecast","temperature_forecast_C"))
    specifications=[
        ("ridge_history",make_pipeline(StandardScaler(),Ridge(alpha=10.)),False,no_weather),
        ("ridge_all",make_pipeline(StandardScaler(),Ridge(alpha=10.)),False,FEATURES),
        ("hybrid_ridge",make_pipeline(StandardScaler(),Ridge(alpha=10.)),True,FEATURES)]
    for depth in (3,6):
        specifications.append((f"hybrid_gbt_depth{depth}",
            HistGradientBoostingRegressor(max_depth=depth,max_iter=100,
                learning_rate=.08,l2_regularization=1.,early_stopping=False,
                random_state=30),True,FEATURES))
    models={}
    val_rmse={}
    for name,model,residual,cols in specifications:
        target=tr.actual_MW.to_numpy()
        if residual:
            target=target-tr.weather_model_MW.to_numpy()
        with threadpool_limits(limits=1):
            model.fit(tr[list(cols)],target)
        fitted=Fitted(model,name,residual,cols)
        models[name]=fitted
        val_rmse[name]=scores(va.actual_MW,fitted.predict(va))["RMSE_MW"]
    best_tree=min((n for n in models if "gbt" in n),key=val_rmse.get)
    # Report only preselected tree on test; validation controls depth.
    return {**{n:m for n,m in models.items() if "gbt" not in n},
            "hybrid_gbt":models[best_tree]},val_rmse


def pinball_loss(actual, quantile_prediction, tau):
    """Mean tilted absolute loss for a specified quantile level."""
    y,p=np.asarray(actual,float),np.asarray(quantile_prediction,float)
    if not 0<tau<1 or y.shape!=p.shape or not y.size or not all(
            np.isfinite(a).all() for a in (y,p)):
        raise ValueError("Invalid quantile score inputs.")
    e=y-p
    return float(np.mean(np.maximum(tau*e,(tau-1)*e)))


def read_hourly_csv(observation_csv, forecast_csv, horizon):
    """Load normalized, explicit UTC timestamp CSVs; reject gaps/duplicates.

    Observation columns: timestamp_utc, actual_MW, clear_power_MW.
    Forecast columns: issue_utc, target_utc, ghi_forecast, temperature_forecast_C.
    'clear_power_MW' must be a separately computed deterministic reference.
    Timestamp labels must denote when observations become available, not merely
    the beginning of a yet-unfinished averaging interval. Archive completeness
    and as-issued forecast availability remain the user's responsibility.
    """
    obs=pd.read_csv(observation_csv)
    f=pd.read_csv(forecast_csv)
    for df,col in ((obs,"timestamp_utc"),(f,"issue_utc"),(f,"target_utc")):
        if not df[col].astype(str).str.endswith(("Z","+00:00")).all():
            raise ValueError("Use explicitly UTC ISO 8601 timestamps.")
        df[col]=pd.to_datetime(df[col],utc=True)
    obs=obs.sort_values("timestamp_utc").reset_index(drop=True)
    expected=pd.date_range(obs.timestamp_utc.iloc[0],periods=len(obs),freq="h")
    if not pd.DatetimeIndex(obs.timestamp_utc).equals(expected):
        raise ValueError("Observation timestamps must be unique and hourly with no gaps.")
    actual=obs.actual_MW.to_numpy(dtype=float)
    clear=obs.clear_power_MW.to_numpy(dtype=float)
    if not np.isfinite(actual).all() or not np.isfinite(clear).all() or (
            (actual<0)|(actual>RATED_MW)|(clear<0)|(clear>RATED_MW)).any():
        raise ValueError("Power must be finite within the modeled 0–10 MW rating.")
    # Calendar features for this instructional model use integer solar-clock bins.
    # Real UTC records need correct local-solar features; the caller supplies
    # clear_power_MW. Sin/cos calendar features remain UTC-relative.
    obs["hour_index"]=np.arange(len(obs))
    f=f.sort_values("issue_utc")
    for col,new in (("issue_utc","issue_hour"),("target_utc","target_hour")):
        h=(f[col]-expected[0]).dt.total_seconds()/3600
        if not np.all(h==np.floor(h)):
            raise ValueError("Forecast timestamps must align with observation clock.")
        f[new]=h.astype(int)
    result=feature_frame(obs,f,horizon)
    return result
