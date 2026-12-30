"""
File: benchmark.py
Creator: Fatemehsadat Mortazavi
Purpose: Export held-out forecast metrics, predictions and diagnostic figures.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from solar_plant_lab.lessons.planning.ch30_solar_forecasting import experiment
from solar_plant_lab.forecasting import HOURS_YEAR

if __name__ == "__main__":
    folder=Path("outputs/ch30_solar_forecasting")
    folder.mkdir(parents=True,exist_ok=True)
    metrics,intervals,validation,detail=experiment()
    metrics.to_csv(folder/"forecast_metrics.csv",index=False)
    intervals.to_csv(folder/"interval_metrics.csv",index=False)
    validation.to_csv(folder/"validation_metrics.csv",index=False)
    detail.to_csv(folder/"heldout_predictions.csv",index=False)
    # A fixed seven-day window in the held-out year; no error-based cherry-picking.
    start=4*HOURS_YEAR+30*24
    chosen=detail.loc[(detail.target_hour>=start)&(detail.target_hour<start+168)]
    chosen.to_csv(folder/"forecast_week.csv",index=False)
    fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True,layout="constrained")
    for ax,h in zip(axs,(1,24)):
        f=chosen.loc[chosen.horizon_h==h]
        x=f.target_hour.to_numpy()-start
        ax.fill_between(x,f.lower_MW,f.upper_MW,alpha=.2,color="#087e8b",
                        label="90% target interval")
        ax.plot(x,f.actual_MW,label="Synthetic actual",color="#334155",lw=1.4)
        ax.plot(x,f.hybrid_gbt_MW,label="Hybrid forecast",color="#087e8b",lw=1.3)
        ax.set(ylabel="MW",title=f"{h}-hour lead (held-out synthetic week)",ylim=(0,10.5))
        ax.grid(alpha=.18)
        ax.legend(ncol=3,loc="upper right")
    axs[-1].set_xlabel("Hour of selected week")
    fig.savefig(folder/"forecast_week.png",dpi=180)
    plt.close(fig)
    table=metrics.pivot(index="model",columns="horizon_h",values="RMSE_MW")
    fig,ax=plt.subplots(figsize=(9,5),layout="constrained")
    table.plot.barh(ax=ax,color=["#087e8b","#d97706"])
    ax.set(xlabel="Daylight RMSE (MW)",ylabel="",title="Held-out chronological benchmark")
    ax.legend(["1-hour lead","24-hour lead"])
    ax.grid(axis="x",alpha=.2)
    fig.savefig(folder/"forecast_comparison.png",dpi=180)
    plt.close(fig)
    print(metrics.to_string(index=False))
    print(intervals.to_string(index=False))
