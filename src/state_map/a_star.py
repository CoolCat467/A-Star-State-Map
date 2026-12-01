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
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable


@dataclass(slots=True, frozen=True)
class Node(ABC):
    """Node data."""

    name: str
    neighbors: tuple[Node, ...]

    @abstractmethod
    def cost_to(self, node: Node) -> float:
        """Return the distance to another node."""


def reconstruct_path(
    came_from: dict[Node, Node],
    current: Node,
) -> list[Node]:
    """Return path backwards from current to the start."""
    total_path = [current]
    while current in came_from:
        current = came_from[current]
        total_path.insert(0, current)
    return total_path


def a_star(
    start: Node,
    goal: Node,
    h: Callable[[Node], float],
) -> list[Node] | None:
    """Return a path from start to goal or None on failure.

    h is the heuristic function. h(n) estimates the cost to reach goal
    from node n.
    """
    # The set of discovered nodes that may need to be (re-)expanded.

    # Initially, only the start node is known.

    # This is usually implemented as a min-heap or priority queue rather
    # than a hash-set.
    open_set: set[Node] = {start}

    # For node n, came_from[n] is the node immediately preceding it on
    # the cheapest path from the start to n currently known.
    came_from: dict[Node, Node] = {}

    # For node n, g_score[n] is the currently known cost of the cheapest
    # path from start to n.
    g_score: dict[Node, float] = {}
    g_score[start] = 0.0

    # For node n, f_score[n] = g_score[n] + h(n). f_score[n] represents
    # our current best guess as to how cheap a path could be from start
    # to finish if it goes through n.
    f_score: dict[Node, float] = {}
    f_score[start] = h(start)

    while open_set:
        # This operation can occur in O(Log(N)) time if open_set is a
        # min-heap or a priority queue
        current = min(f_score.items(), key=lambda pair: pair[1])[0]
        if current == goal:
            return reconstruct_path(came_from, current)

        open_set.remove(current)
        for neighbor in current.neighbors:
            # d(current,neighbor) is the weight of the edge from current
            # to neighbor
            # tentative_g_score is the distance from start to the
            # neighbor through current
            tentative_g_score = g_score[current] + current.cost_to(neighbor)
            if tentative_g_score < g_score[neighbor]:
                # This path to neighbor is better than any previous one.
                # Record it!
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g_score
                f_score[neighbor] = tentative_g_score + h(neighbor)
                if neighbor not in open_set:
                    open_set.add(neighbor)

    # Open set is empty but goal was never reached
    return None


def run() -> None:
    """Run program."""


if __name__ == "__main__":
    print(f"{__title__} v{__version__}\nProgrammed by {__author__}.\n")
    run()
