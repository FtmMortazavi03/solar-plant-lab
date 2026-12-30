"""
File: weather.py
Creator: Fatemehsadat Mortazavi
Purpose: Generate explicitly synthetic weather and optionally retrieve NASA POWER.

Educational implementation; see docs/ for assumptions and provenance.
"""

from __future__ import annotations
import json
from urllib.parse import urlencode
from urllib.request import urlopen
import numpy as np
import pandas as pd
from .physics import sun_vector


def synthetic_year(latitude=31.9, seed=42):
    """Create illustrative non-leap year with hourly local solar-time bins.

    Parameters
    ----------
    latitude : float
        Latitude [degrees].
    seed : int
        Random seed for daily synthetic cloud factor.

    Returns
    -------
    pandas.DataFrame
        Day, solar hour, ENU coordinates, DNI/DHI/GHI [W/m²], ambient [°C],
        and assumed wind [m/s]. Not historical observations.
    """
    rng = np.random.default_rng(seed)
    d = np.arange(8760) // 24 + 1
    h = np.arange(8760) % 24 + 0.5
    e, n, u = sun_vector(latitude, d, h)
    cloud = rng.uniform(0.78, 1, 365)[d - 1]
    dni = np.where(u > 0, 960 * cloud * np.maximum(u, 0) ** 0.22, 0)
    dhi = np.where(u > 0, (85 + 120 * (1 - cloud)) * np.sqrt(np.maximum(u, 0)), 0)
    ghi = dhi + dni * np.maximum(u, 0)
    ta = 19 + 13 * np.sin(2 * np.pi * (d - 105) / 365) + 6 * np.sin(2 * np.pi * (h - 9) / 24)
    return pd.DataFrame(
        dict(
            day=d,
            solar_hour=h,
            e=e,
            n=n,
            u=u,
            dni=dni,
            dhi=dhi,
            ghi=ghi,
            ambient_c=ta,
            wind_ms=np.full(len(d), 2.0),
        )
    )


def nasa_power(latitude, longitude, start, end):
    """Request public hourly NASA POWER JSON with UTC timestamps.

    Parameters
    ----------
    latitude, longitude : float
        Coordinates [degrees].
    start, end : str
        Inclusive date strings YYYYMMDD.

    Returns
    -------
    tuple
        DataFrame with UTC index and full source JSON, including unit metadata.
        Requires network access; never silently substitutes synthetic values.
    """
    query = dict(
        parameters="ALLSKY_SFC_SW_DWN,ALLSKY_SFC_SW_DNI,ALLSKY_SFC_SW_DIFF,T2M,WS10M",
        community="RE",
        latitude=latitude,
        longitude=longitude,
        start=start,
        end=end,
        format="JSON",
        **{"time-standard": "UTC"},
    )
    url = "https://power.larc.nasa.gov/api/temporal/hourly/point?" + urlencode(query)
    with urlopen(url, timeout=180) as response:
        payload = json.load(response)
    df = pd.DataFrame(payload["properties"]["parameter"])
    df.index = pd.to_datetime(df.index, format="%Y%m%d%H", utc=True)
    df = df.sort_index().replace(payload["header"]["fill_value"], np.nan)
    if not df.index.is_unique:
        raise ValueError("Duplicate timestamps in response.")
    return df, payload
