"""
File: ch04_semiconductor.py
Creator: Fatemehsadat Mortazavi
Purpose: Semiconductor and photovoltaic cell physics. Reconstructed.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.physics import Q, H, C


def study():
    """Run this deterministic educational study.

    Returns
    -------
    tuple
        Result dataframe with units in column labels, x column, y column.
        Synthetic inputs or illustrative assumptions; no operational certification.
    """
    wavelength = np.arange(350, 1251, 10)
    # Photon energy in electronvolts: one eV equals the elementary charge in joules.
    photon_ev = H * C / (wavelength * 1e-9) / Q
    return (
        pd.DataFrame(
            dict(
                wavelength_nm=wavelength,
                photon_eV=photon_ev,
                silicon_above_1_12eV=photon_ev >= 1.12,
            )
        ),
        "wavelength_nm",
        "photon_eV",
    )
