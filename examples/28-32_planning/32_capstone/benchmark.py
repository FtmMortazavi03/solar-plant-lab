"""
File: benchmark.py
Creator: Fatemehsadat Mortazavi
Purpose: Export the full final project design, energy, loss and risk audit.
"""

import argparse
from pathlib import Path
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from solar_plant_lab.capstone import (synthetic_weather, validate_weather, screen_designs,
    selected_design, electrical, hourly_energy, energy_metrics, losses, costs, accounts,
    risk, risk_summary, SCENARIOS)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=Path("outputs/ch32_capstone"))
    parser.add_argument("--weather",type=Path,help="Normalized non-leap weather CSV (see README)")
    parser.add_argument("--draws",type=int,default=2000)
    args=parser.parse_args()
    out=args.output
    out.mkdir(parents=True,exist_ok=True)
    met=synthetic_weather() if args.weather is None else validate_weather(pd.read_csv(args.weather))
    source="synthetic" if args.weather is None else "user-normalized"
    grid=screen_designs(met)
    des,best=selected_design(grid)
    hourly=hourly_energy(des,met)
    em=energy_metrics(hourly,des)
    capex,opex=costs(des)
    cash,fin=accounts(em["energy_MWh"],capex,opex)
    draw=risk(des,met,n=args.draws)
    summary=risk_summary(draw)
    loss=losses(hourly)
    monthly=hourly.groupby("month",as_index=False).agg(energy_MWh=("grid_MW","sum"),
        ghi_kWh_m2=("ghi_Wm2",lambda x:x.sum()/1000),
        poa_kWh_m2=("poa_unshaded_Wm2",lambda x:x.sum()/1000))
    monthly["pr"]=monthly.energy_MWh/(electrical(des)["dc_MWp"]*monthly.poa_kWh_m2)
    scenarios=pd.DataFrame([dict(scenario=s.name,resource=s.resource,capex_factor=s.capex,
        tariff_factor=s.tariff,weight=s.weight,energy_MWh=best[f"energy_MWh_{s.name}"],
        npv_USD=best[f"npv_USD_{s.name}"],lcoe_USD_MWh=best[f"lcoe_USD_MWh_{s.name}"])
        for s in SCENARIOS])
    counts=dict(candidates=len(grid),electrical_pass=int(grid.electrical_pass.sum()),
        feasible=int(grid.feasible.sum()),pareto_designs=int(grid.pareto.sum()),
        pareto_unique_objectives=len(grid.loc[grid.pareto,["land_ha","worst_npv_USD"]].drop_duplicates()))
    for name,table in (("capstone_designs",grid),("capstone_pareto",grid[grid.pareto]),
        ("capstone_selected",best.to_frame().T),("capstone_hourly",hourly),
        ("capstone_weather",met),("capstone_monthly",monthly),("capstone_losses",loss),
        ("capstone_cashflows",cash),("capstone_risk_draws",draw),
        ("capstone_scenarios",scenarios)):
        table.to_csv(out/(name+".csv"),index=False)
    audit=dict(weather_source=source,**counts,**em,**fin,**summary,
               worst_npv_USD=float(best.worst_npv_USD))
    audit={k:(None if isinstance(v,(float,np.floating)) and not np.isfinite(v) else v)
           for k,v in audit.items()}
    (out/"capstone_summary.json").write_text(json.dumps(audit,indent=2,allow_nan=False))
    # Each figure has a physical unit, and the synthetic/user-normalized label.
    plt.rcParams.update({"axes.spines.top":False,"axes.spines.right":False,
        "font.size":11,"axes.grid":True,"grid.alpha":.18})
    fig,axs=plt.subplots(2,2,figsize=(11.2,7.4),layout="constrained")
    ax=axs[0,0]
    ax.bar(monthly.month,monthly.energy_MWh,color="#087e8b")
    ax.set(xlabel="Month",ylabel="Grid energy (MWh)",title="Monthly energy")
    ax.set_xticks(range(1,13))
    ax=axs[0,1]
    names=["Shade","IAM","Soiling","Temperature","Quality","Mismatch","DC wiring",
           "Inverter","Clipping","AC wiring","Availability","Export limit"]
    ax.barh(names,loss.loss_MWh,color="#b86e25")
    ax.invert_yaxis()
    ax.set(xlabel="Signed energy loss (MWh)",title="Annual loss chain")
    ax=axs[1,0]
    ax.hist(draw.energy_MWh,bins=32,color="#087e8b",alpha=.8)
    for key,color in (("p90_MWh","#d97706"),("p50_MWh","#1d4ed8")):
        ax.axvline(summary[key],color=color,label=key.split("_")[0].upper(),linewidth=2)
    ax.set(xlabel="Year-one energy (MWh)",ylabel="Draws",title="Assumed uncertainty")
    ax.legend()
    ax=axs[1,1]
    ax.plot(cash.year,cash.discounted_cash_USD.cumsum()/1e6,color="#087e8b",linewidth=2)
    ax.axhline(0,color=".4",linewidth=1)
    ax.set(xlabel="Year",ylabel="Cumulative discounted cash (MUSD)",title="Real pre-tax cash flow")
    fig.suptitle(f"10 MWac capstone | {source} weather; hypothetical equipment and cost",fontsize=14)
    fig.savefig(out/"capstone_dashboard.png",dpi=180)
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(8.2,5.1),layout="constrained")
    f=grid[grid.feasible]
    p=grid[grid.pareto].sort_values("land_ha")
    ax.scatter(f.land_ha,f.worst_npv_USD/1e6,s=17,alpha=.45,color="#087e8b",label="Feasible")
    ax.scatter(p.land_ha,p.worst_npv_USD/1e6,color="#d97706",s=28,label="Exact Pareto designs")
    ax.scatter([best.land_ha],[best.worst_npv_USD/1e6],marker="*",s=150,color="#111827",label="Selected")
    ax.axhline(0,color=".4",linestyle="--")
    ax.set(xlabel="Gross land (ha)",ylabel="Worst-scenario NPV (MUSD)",title="Finite-grid design screening")
    ax.legend()
    fig.savefig(out/"capstone_pareto.png",dpi=180)
    plt.close(fig)
    print(json.dumps(audit,indent=2,allow_nan=False))


if __name__=="__main__":
    main()
