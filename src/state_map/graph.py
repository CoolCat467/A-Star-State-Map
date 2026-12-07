"""A* Pathfinding on a graph of road networks."""

# Programmed by CoolCat467, Oscar Hanson

from __future__ import annotations

# Copyright (C) 2026  CoolCat467, Oscar Hanson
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

__title__ = "A* Pathfinding"
__author__ = "CoolCat467"
__license__ = "GNU General Public License Version 3"

import csv
from dataclasses import dataclass, field, fields
from typing import TYPE_CHECKING, get_type_hints

from state_map.distance import haversine_earth_distance

if TYPE_CHECKING:
    from collections.abc import Callable, Generator, Mapping, Sequence
    from pathlib import Path

    from typing_extensions import Self


@dataclass(slots=True, frozen=True)
class Serializable:
    """CSV Serializable Record."""

    @classmethod
    def from_str_dict(cls, row: dict[str, str]) -> Self:
        """Return new class instance from string dictionary."""
        kwargs = {}
        for fieldname, fieldtype in get_type_hints(cls).items():
            try:
                value = fieldtype(row[fieldname])
            except KeyError as exc:
                exc.add_note(f"{row = }")
                raise
            except ValueError as exc:
                exc.add_note(f"{fieldtype = } {row = }")
                raise
            kwargs[fieldname] = value
        return cls(**kwargs)

    @classmethod
    def as_str(cls, value: object) -> str:
        """Return field value as serialized string."""
        return repr(value)

    @classmethod
    def yield_field_names(cls) -> Generator[str, None, None]:
        """Yield field names to serialize."""
        for field_ in fields(cls):
            yield field_.name

    def as_str_dict(self) -> dict[str, str]:
        """Return field data as string dictionary."""
        serialized = {}
        for field_name in self.yield_field_names():
            serialized[field_name] = self.as_str(getattr(self, field_name))
        return serialized


@dataclass(slots=True, frozen=True)
class Node(Serializable):
    """A graph node that represents a city."""

    name: str
    state: str
    latitude: float
    longitude: float

    @property
    def lat_long(self) -> tuple[float, float]:
        """Return latitude longitude tuple."""
        return (self.latitude, self.longitude)

    def haversine_distance_to(self, other: Node) -> float:
        """Return the great circle distance between this node and another."""
        return haversine_earth_distance(self.lat_long, other.lat_long)


@dataclass(slots=True, frozen=True)
class Edge(Serializable):
    """An undirected graph edge that represents a road."""

    name: str
    node_a: str
    node_b: str
    distance_in_miles: float
    time_in_minutes: int


def yield_rows_from_csv(
    csv_path: Path,
) -> Generator[dict[str, str], None, None]:
    """Yield dictionaries from the rows of a given csv file."""
    with csv_path.open(
        encoding="utf-8",
    ) as csv_file:
        yield from csv.DictReader(csv_file)


@dataclass(slots=True, frozen=True)
class Graph:
    """A graph that represents city and road information."""

    nodes: Mapping[str, Node]
    edges: Sequence[Edge]
    adjacency_list: dict[str, list[tuple[str, int]]] = field(
        default_factory=dict,
        init=False,
    )

    def __post_init__(self) -> None:
        """Set up adjacency list."""
        for node_name in self.nodes:
            self.adjacency_list[node_name] = []
        for index, edge in enumerate(self.edges):
            self._set_edge_adjacency(index, edge)

    ##def _add_node(self, node: Node) -> None:
    ##    """Add a node to the graph."""
    ##    self.nodes[node.name] = node
    ##    self.adjacency_list[node.name] = []

    def get_node(self, name: str) -> Node:
        """Return the node with the given name."""
        return self.nodes[name]

    def _set_edge_adjacency(self, index: int, edge: Edge) -> None:
        """Set edge adjacency."""
        if self.nodes.get(edge.node_a) is None:
            raise KeyError(f"{edge.node_a!r} not found ({edge = })")
        if self.nodes.get(edge.node_b) is None:
            raise KeyError(f"{edge.node_b!r} not found ({edge = })")

        self.adjacency_list[edge.node_a].append((edge.node_b, index))
        self.adjacency_list[edge.node_b].append((edge.node_a, index))

    ##def add_edge(self, edge: Edge) -> None:
    ##    """Add an edge to the graph."""
    ##    new_edge_index = len(self.edges)
    ##    self._set_edge_adjacency(new_edge_index, edge)
    ##    self.edges.append(edge)

    def get_edge(self, edge_index: int) -> Edge:
        """Return the edges with the given index."""
        return self.edges[edge_index]

    def reconstruct_path(
        self,
        came_from: dict[str, tuple[str, Edge]],
        goal_name: str,
    ) -> list[tuple[Node, Edge]]:
        """Return path backwards from current to the start.

        Adapted from the pseudocode describing this algorithm from
        Wikipedia https://en.wikipedia.org/wiki/A*_search_algorithm
        """
        goal_node = self.get_node(goal_name)
        if not came_from:
            return []
        total_path = [(goal_node, came_from[goal_name][1])]
        current_name = goal_name
        while current_name in came_from:
            current_name, edge = came_from[current_name]
            current_node = self.get_node(current_name)
            total_path.insert(0, (current_node, edge))
        return total_path

    def a_star(
        self,
        start: str,
        goal: str,
        weight: Callable[[Edge], float],
    ) -> list[tuple[Node, Edge]] | None:
        """Return a path from start to goal or None on failure.

        weight is the heuristic function. weight(n) estimates the cost
        to reach goal from edge n.

        Adapted from the pseudocode describing this algorithm from
        Wikipedia https://en.wikipedia.org/wiki/A*_search_algorithm
        """
        # The set of discovered nodes that may need to be (re-)expanded.
        # Initially, only the start node is known.
        # This is usually implemented as a min-heap or priority queue rather
        # than a hash-set.
        open_set: set[str] = {start}

        # For node n, came_from[n] is the node immediately preceding it on
        # the cheapest path from the start to n currently known.
        came_from: dict[str, tuple[str, Edge]] = {}

        # For node n, g_score[n] is the currently known cost of the cheapest
        # path from start to n.
        g_score: dict[str, float] = {}
        g_score[start] = 0.0

        # For node n, f_score[n] = g_score[n] + h(n). f_score[n] represents
        # our current best guess as to how cheap a path could be from start
        # to finish if it goes through n.
        f_score: dict[str, float] = {}
        f_score[start] = self.get_node(start).haversine_distance_to(
            self.get_node(goal),
        )

        while open_set:
            # This operation can occur in O(Log(N)) time if open_set is a
            # min-heap or a priority queue
            current_name = min(
                open_set,
                key=lambda name: f_score.get(name, float("inf")),
            )
            if current_name == goal:
                return self.reconstruct_path(came_from, current_name)
            current = self.get_node(current_name)

            open_set.remove(current_name)
            for neighbor_name, edge_index in self.adjacency_list[current_name]:
                neighbor = self.get_node(neighbor_name)
                edge = self.get_edge(edge_index)
                # weight(edge) is the weight of the edge from current
                # to neighbor
                # tentative_g_score is the distance from start to the
                # neighbor through current
                tentative_g_score = g_score[current_name] + weight(edge)
                if tentative_g_score < g_score.get(
                    neighbor_name,
                    float("inf"),
                ):
                    # This path to neighbor is better than any previous one.
                    # Record it!
                    came_from[neighbor_name] = (current_name, edge)
                    g_score[neighbor_name] = tentative_g_score
                    f_score[neighbor_name] = (
                        tentative_g_score
                        + current.haversine_distance_to(neighbor)
                    )
                    if neighbor_name not in open_set:
                        open_set.add(neighbor_name)

        # Open set is empty but goal was never reached
        return None

    @classmethod
    def read_from_csv(cls, node_path: Path, edge_path: Path) -> Self:
        """Return a graph populated with node information from the given node file and edge information from the given edge file."""
        nodes = map(Node.from_str_dict, yield_rows_from_csv(node_path))
        edges = tuple(map(Edge.from_str_dict, yield_rows_from_csv(edge_path)))

        return cls(
            nodes={node.name: node for node in nodes},
            edges=edges,
        )

    def get_state_map(self) -> dict[str, list[tuple[int, str]]]:
        """Return dict of state name to list of cities."""
        state_map: dict[str, list[tuple[int, str]]] = {}
        for index, (node_name, node) in enumerate(self.nodes.items()):
            state_map.setdefault(node.state, []).append((index, node_name))
        return state_map

    def get_city_id_map(self) -> dict[int, str]:
        """Return dict of city id to city name."""
        city_map = {}
        for _state, cities in self.get_state_map().items():
            for city_id, city in cities:
                city_map[city_id] = city
        return city_map
