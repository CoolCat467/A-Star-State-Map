"""Helper methods to read csv data and populate graphs from csv data."""

import csv
from collections.abc import Iterator

from graph import CityNode, Graph, RoadEdge


def read_rows_from_csv(csv_filename: str) -> Iterator[dict[str, str]]:
    """Return an iterator over the rows of the given csv file."""
    with open(
        csv_filename,
        newline="",
        encoding="utf-8-sig",
    ) as csv_file:
        yield from csv.DictReader(csv_file)


def read_states_and_cities_from_csv(
    cities_filename: str,
) -> tuple[tuple[tuple[str, str]], dict[str, str]]:
    """Return formatted city and state information and a city id lookup table."""
    states_and_cities = {}
    lookup_city_by_index = {}

    for index, row in enumerate(read_rows_from_csv(cities_filename)):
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


def read_graph_from_csv(node_filename: str, edge_filename: str) -> Graph:
    """Return a graph populated with node information from the given node file and edge information from the given edge file."""
    graph = Graph()

    for row in read_rows_from_csv(node_filename):
        node = CityNode(
            row["city"],
            row["state"],
            float(row["lat"]),
            float(row["lon"]),
        )
        graph.add_node(node)

    for row in read_rows_from_csv(edge_filename):
        edge = RoadEdge(
            row["city_a"],
            row["city_b"],
            float(row["distance_in_miles"]),
            int(row["time_in_minutes"]),
            row["road_name"],
        )
        graph.add_edge(edge)

    return graph
