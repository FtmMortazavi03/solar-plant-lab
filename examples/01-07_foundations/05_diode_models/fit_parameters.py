"""
File: fit_parameters.py
Creator: Fatemehsadat Mortazavi
Purpose: Fit diode parameters to synthetic I-V observations (not a datasheet identification guarantee).

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from solar_plant_lab.physics import single_diode
from solar_plant_lab.runner import export_result


def study():
    """Fit photocurrent, log saturation current and series resistance.

    Returns
    -------
    tuple
        Synthetic measured/estimated curves and fitted parameter vector.
        Rsh and modified ideality voltage are assumed known.
    """
    v = np.linspace(0, 45, 80)
    rng = np.random.default_rng(42)
    obs = single_diode(v) + rng.normal(0, 0.015, len(v))

    def predict(p):
        return single_diode(v, iph_a=p[0], i0_a=np.exp(p[1]), rs_ohm=p[2])

    fit = least_squares(
        lambda p: predict(p) - obs,
        [8.5, np.log(2e-10), 0.3],
        bounds=([1, np.log(1e-14), 0], [15, np.log(1e-5), 2]),
    )
    return pd.DataFrame(
        dict(voltage_V=v, synthetic_current_A=obs, fitted_current_A=predict(fit.x))
    ), fit.x


if __name__ == "__main__":
    result, params = study()
    print("Iph [A], I0 [A], Rs [ohm]:", params[0], np.exp(params[1]), params[2])
    export_result(result, "voltage_V", "fitted_current_A", "outputs/ch05_diode_models", "fitted_iv")
