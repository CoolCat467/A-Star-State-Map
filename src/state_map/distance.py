"""Return distance between two longetude latitude coordinates."""

# © Copyright 2024 Mikołaj Kuranowski
# SPDX-License-Identifier: GPL-3.0-or-later

# Copied with modifications from
# https://github.com/MKuranowski/pyroutelib3/blob/master/pyroutelib3/distance.py

import math
from typing import Final, TypeAlias

Position: TypeAlias = tuple[float, float]


EARTH_RADIUS: Final = 6371.0088
"""Mean radius of Earth, in kilometers.
Source: https://en.wikipedia.org/wiki/Earth_radius#Arithmetic_mean_radius
"""


EARTH_DIAMETER: Final = EARTH_RADIUS + EARTH_RADIUS
"""Mean diameter of Earth, in kilometers.
Source: https://en.wikipedia.org/wiki/Earth_radius#Arithmetic_mean_radius
"""


def haversine_earth_distance(a: Position, b: Position) -> float:
    """Return the great-circle distance between two lat-lon positions on earth in kilometers.

    Uses the `haversine formula <https://en.wikipedia.org/wiki/Haversine_formula>`_.
    """
    lat1: float = math.radians(a[0])
    lon1: float = math.radians(a[1])
    lat2: float = math.radians(b[0])
    lon2: float = math.radians(b[1])

    sin_dlat_half = math.sin((lat2 - lat1) * 0.5)
    sin_dlon_half = math.sin((lon2 - lon1) * 0.5)

    h = (
        sin_dlat_half * sin_dlat_half
        + math.cos(lat1) * math.cos(lat2) * sin_dlon_half * sin_dlon_half
    )

    return EARTH_DIAMETER * math.asin(math.sqrt(h))
