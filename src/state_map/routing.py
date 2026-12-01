"""TITLE - DESCRIPTION."""

# Programmed by CoolCat467

from __future__ import annotations

# TITLE - DESCRIPTION.
# Copyright (C) 2026  CoolCat467
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https:#www.gnu.org/licenses/>.

__title__ = "TITLE"
__author__ = "CoolCat467"
__version__ = "0.0.0"
__license__ = "GNU General Public License Version 3"


from typing import TypedDict

import pyroutelib3


class CityInfoDict(TypedDict):
    """Contains city information."""

    state: str
    latitude: float
    longitude: float


def get_city_coordinates(
    cities: dict[str, CityInfoDict],
    city_name: str,
) -> tuple[float, float]:
    """Return the given city's coordinates."""
    city_info = cities[city_name]
    return (city_info["latitude"], city_info["latitude"])


def run() -> None:
    """Run the code."""
    # cities_dict = {}
    # geolocator = Nominatim(user_agent="A-Star-State-Map-2")
    # geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1.5)
    # for state, cities in state_cities.items():
    #     for city in cities:
    #         location = geocode({
    #             "city": city,
    #             "state": state,
    #         })
    #         print(location)
    #         if location is None:
    #             continue
    #         cities_dict[city] = (state, location.latitude, location.longitude)
    # print(cities_dict)

    # live_graph = pyroutelib3.osm.LiveGraph(pyroutelib3.osm.CarProfile())
    # start_city = form.getStart()
    # end_city = form.getEnd()
    # start_city_coords = get_city_coordinates(cities, start_city)
    # end_city_coords = get_city_coordinates(cities, end_city)

    from cities_dict import cities_dict

    live_graph = pyroutelib3.osm.LiveGraph(pyroutelib3.osm.CarProfile())

    start_node = live_graph.find_nearest_node(
        get_city_coordinates(cities_dict, "Boise"),
    )
    print(start_node)
    end_node = live_graph.find_nearest_node(
        get_city_coordinates(cities_dict, "Oakland"),
    )
    print(end_node)


if __name__ == "__main__":
    print(f"{__title__} v{__version__}\nProgrammed by {__author__}.\n")
    run()
