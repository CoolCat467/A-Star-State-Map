"""Helper methods to read csv data and populate graphs from csv data."""

# Programmed by Oscar Hanson

from __future__ import annotations

# Copyright (C) 2026  Oscar Hanson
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
import csv
from typing import TYPE_CHECKING

from state_map.graph import CityNode, Graph, RoadEdge

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


def read_rows_from_csv(csv_path: Path) -> Iterator[dict[str, str]]:
    """Return an iterator over the rows of the given csv file."""
    with csv_path.open(
        newline="",
        encoding="utf-8-sig",
    ) as csv_file:
        yield from csv.DictReader(csv_file)


def read_states_and_cities_from_csv(
    csv_path: Path,
) -> tuple[list[tuple[str, tuple[tuple[int, str], ...]]], dict[str, str]]:
    """Return formatted city and state information and a city id lookup table."""
    states_and_cities = {}
    lookup_city_by_index = {}

    for index, row in enumerate(read_rows_from_csv(csv_path)):
        state = row["state"]
        city = row["city"]
        indexed_city = (index, city)
        if state not in states_and_cities:
            states_and_cities[state] = [indexed_city]
        else:
            states_and_cities[state].append(indexed_city)
        lookup_city_by_index[str(index)] = city

    formatted_cities = [
        (state, tuple(cities)) for state, cities in states_and_cities.items()
    ]
    return (formatted_cities, lookup_city_by_index)


def read_graph_from_csv(node_path: Path, edge_path: Path) -> Graph:
    """Return a graph populated with node information from the given node file and edge information from the given edge file."""
    graph = Graph()

    for row in read_rows_from_csv(node_path):
        node = CityNode(
            row["city"],
            row["state"],
            float(row["lat"]),
            float(row["lon"]),
        )
        graph.add_node(node)

    for row in read_rows_from_csv(edge_path):
        edge = RoadEdge(
            row["city_a"],
            row["city_b"],
            float(row["distance_in_miles"]),
            int(row["time_in_minutes"]),
            row["road_name"],
        )
        graph.add_edge(edge)

    return graph
