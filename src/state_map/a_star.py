"""A* Pathfinding."""

# Programmed by CoolCat467

from __future__ import annotations

# A* Pathfinding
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

__title__ = "A* Pathfinding"
__author__ = "CoolCat467"
__version__ = "0.0.0"
__license__ = "GNU General Public License Version 3"


from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable


@dataclass(slots=True, frozen=True)
class Map:
    """Map holding nodes."""

    nodes: dict[str, Node] = field(default_factory=dict)

    def add_node(self, node: Node) -> None:
        """Add node to map."""
        assert node.name not in self.nodes
        self.nodes[node.name] = node

    def add_nodes(self, nodes: Iterable[Node]) -> None:
        """Add multiple nodes to map."""
        for node in nodes:
            self.add_node(node)

    def reconstruct_path(
        self,
        came_from: dict[str, str],
        current: str,
    ) -> list[Node]:
        """Return path backwards from current to the start.

        Adapted from the pseudocode describing this algorithm from
        Wikipedia https://en.wikipedia.org/wiki/A*_search_algorithm
        """
        total_path = [self.nodes[current]]
        while current in came_from:
            current = came_from[current]
            total_path.insert(0, self.nodes[current])
        return total_path

    def a_star(
        self,
        start: str,
        goal: str,
        h: Callable[[Node], float],
    ) -> list[Node] | None:
        """Return a path from start to goal or None on failure.

        h is the heuristic function. h(n) estimates the cost to reach goal
        from node n.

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
        came_from: dict[str, str] = {}

        # For node n, g_score[n] is the currently known cost of the cheapest
        # path from start to n.
        g_score: dict[str, float] = {}
        g_score[start] = 0.0

        # For node n, f_score[n] = g_score[n] + h(n). f_score[n] represents
        # our current best guess as to how cheap a path could be from start
        # to finish if it goes through n.
        f_score: dict[str, float] = {}
        f_score[start] = h(self.nodes[start])

        while open_set:
            # This operation can occur in O(Log(N)) time if open_set is a
            # min-heap or a priority queue
            current_name = min(
                open_set,
                key=lambda name: f_score.get(name, float("inf")),
            )
            if current_name == goal:
                return self.reconstruct_path(came_from, current_name)
            current = self.nodes[current_name]

            open_set.remove(current_name)
            for neighbor in current.neighbors:
                # d(current,neighbor) is the weight of the edge from current
                # to neighbor
                # tentative_g_score is the distance from start to the
                # neighbor through current
                tentative_g_score = g_score[current_name] + current.cost_to(
                    neighbor,
                )
                if tentative_g_score < g_score.get(
                    neighbor.name,
                    float("inf"),
                ):
                    # This path to neighbor is better than any previous one.
                    # Record it!
                    came_from[neighbor.name] = current_name
                    g_score[neighbor.name] = tentative_g_score
                    f_score[neighbor.name] = tentative_g_score + h(neighbor)
                    if neighbor.name not in open_set:
                        open_set.add(neighbor.name)

        # Open set is empty but goal was never reached
        return None


@dataclass(slots=True, frozen=True)
class Node(ABC):
    """Node data."""

    map_: Map
    name: str
    neighbor_names: set[str]

    def __post_init__(self) -> None:
        """Register this node with its map."""
        self.map_.add_node(self)

    @property
    def neighbors(self) -> Iterable[Node]:
        """Return neighbor nodes."""
        for node_name in self.neighbor_names:
            yield self.map_.nodes[node_name]

    @abstractmethod
    def cost_to(self, node: Node) -> float:
        """Return the distance to another node."""

    def add_neighbor(self, node: Node) -> None:
        """Add a node to self and add self to given node."""
        self.neighbor_names.add(node.name)
        node.neighbor_names.add(self.name)

    def add_neighbors(self, nodes: Iterable[Node]) -> None:
        """Add multiple node connections."""
        for node in nodes:
            self.add_neighbor(node)


@dataclass(slots=True, frozen=True)
class Node2d(Node):
    """2 dimensional Node."""

    x: int
    y: int

    def cost_to(self, node: Node) -> float:  # noqa: D102
        if not isinstance(node, Node2d):
            raise NotImplementedError()
        return abs(node.x - self.x) + abs(node.y - self.y)


def run() -> None:
    """Run program."""
    map_ = Map()

    a = Node2d(map_, "A", set(), 0, 0)
    b = Node2d(map_, "B", set(), 5, 3)
    c = Node2d(map_, "C", set(), 3, 5)
    d = Node2d(map_, "D", set(), -3, -5)

    # map_.add_nodes((a, b, c, d))

    a.add_neighbors((b, c, d))
    b.add_neighbor(d)

    route = map_.a_star(c.name, d.name, h=c.cost_to)
    assert route is not None
    print(f"{[n.name for n in route] = }")


if __name__ == "__main__":
    print(f"{__title__} v{__version__}\nProgrammed by {__author__}.\n")
    run()
