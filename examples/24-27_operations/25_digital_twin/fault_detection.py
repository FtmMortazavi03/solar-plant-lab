"""
File: fault_detection.py
Creator: Fatemehsadat Mortazavi
Purpose: Export metrics, event delays, synthetic telemetry and diagnostic figures.

Educational implementation; no measured plant parameters or results are supplied.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from solar_plant_lab.lessons.operations.ch25_digital_twin import evaluate, simulate
from solar_plant_lab.runner import export_result


def main():
    """Run the reproducible fault-injection case and save auditable outputs."""
    d = simulate()
    folder = Path("outputs/ch25_digital_twin")
    folder.mkdir(parents=True, exist_ok=True)
    scores = evaluate(d)
    scores.to_csv(folder / "detection_metrics.csv", index=False)
    print(scores.to_string(index=False))
    frame = pd.DataFrame(dict(day=d["day"], hour=d["hour"],
                              irradiance_W_m2=d["irradiance"],
                              cell_temperature_C=d["cell_temperature"],
                              expected_kW=d["expected"], eligible=d["eligible"],
                              training=d["train"], test=d["test"],
                              curtailed=d["curtailment"],
                              common_residual=d["common"], common_alarm=d["common_alarm"],
                              common_truth=d["common_true"]))
    for j in range(d["observed"].shape[1]):
        frame[f"inverter_{j+1}_kW"] = d["observed"][:, j]
        frame[f"inverter_{j+1}_residual"] = d["local"][:, j]
        frame[f"inverter_{j+1}_alarm"] = d["local_alarm"][:, j]
        frame[f"inverter_{j+1}_truth"] = d["local_true"][:, j]
    frame.to_csv(folder / "synthetic_telemetry.csv", index=False)
    rows = []
    for start, stop, channel, name in [(24, 30, 1, "string loss"), (49, 51, 3, "outage"),
                                      (32, 40, None, "soiling"), (43, 46, None, "sensor bias")]:
        period = (d["day"] >= start) & (d["day"] < stop)
        valid = period & d["eligible"]
        alarm = d["common_alarm"] if channel is None else d["local_alarm"][:, channel]
        idx = np.flatnonzero(valid)
        flagged = np.flatnonzero(valid & alarm)
        # Delay starts at first eligible observation, not physical fault inception.
        rows.append(dict(event=name, eligible_samples=len(idx),
                         delay_from_first_eligible_min=5 * (flagged[0] - idx[0]) if len(flagged) else np.nan,
                         eligible_recall=alarm[valid].mean() if len(idx) else np.nan,
                         simulated_loss_kWh=d["counterfactual_loss_kw"][period].sum() / 12))
    pd.DataFrame(rows).to_csv(folder / "events.csv", index=False)
    export_result(scores, "detector", "recall", folder, "recall", "Synthetic held-out sample recall")


if __name__ == "__main__":
    main()
