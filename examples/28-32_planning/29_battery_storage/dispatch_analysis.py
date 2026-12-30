"""
File: dispatch_analysis.py
Creator: Fatemehsadat Mortazavi
Purpose: Export annual metrics and a representative day of each dispatch policy.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from solar_plant_lab.lessons.planning.ch29_battery_storage import scenarios, study

if __name__ == "__main__":
    folder = Path("outputs/ch29_battery_storage")
    folder.mkdir(parents=True, exist_ok=True)
    results = scenarios()
    summary, _, _ = study()
    summary.to_csv(folder/"dispatch_summary.csv", index=False)
    for name, result in results.items():
        result.to_csv(folder/f"{name}_hourly.csv", index=False)
    # Choose the day with maximum baseline curtailment, using the actual profile.
    base = results["no_storage"]
    day = int(base.curtailment_MW.to_numpy().reshape(-1, 24).sum(axis=1).argmax())
    section = slice(day*24, (day+1)*24)
    f = results["optimal"].iloc[section]
    f.to_csv(folder/"representative_day.csv", index=False)
    fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True, layout="constrained")
    h = range(24)
    axes[0].plot(h, f.pv_MW, label="Available AC PV", color="#64748b")
    axes[0].plot(h, f.export_MW, label="Grid export", color="#087e8b")
    axes[0].bar(h, f.charge_MW, label="Charge", color="#d97706", alpha=.55)
    axes[0].bar(h, -f.discharge_MW, label="Discharge (shown negative)", color="#0d9488", alpha=.6)
    axes[0].set(ylabel="MW", title=f"Illustrative day {day+1}: AC-coupled optimal dispatch")
    axes[0].legend(ncol=2)
    axes[1].plot(h, f.soc_end*100, color="#087e8b", label="End-of-hour SOC")
    axes[1].set(xlabel="Hour", ylabel="SOC (%)", ylim=(0, 100))
    axes[1].legend()
    for ax in axes:
        ax.grid(alpha=.2)
    fig.savefig(folder/"dispatch_day.png", dpi=180)
    plt.close(fig)
    print(summary.to_string(index=False))
