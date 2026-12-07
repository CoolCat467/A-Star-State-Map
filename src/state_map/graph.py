"""Basic Graph objects for representing road networks."""

from distance import haversine_earth_distance


class CityNode:
    """A graph node that represents a city."""

    def __init__(
        self,
        city: str,
        state: str,
        latitude: float,
        longitude: float,
    ):
        """Return a CityNode with the given information."""
        self.city = city
        self.state = state
        self.latitude = latitude
        self.longitude = longitude

    def haversine_distance_to(self, other) -> float:
        """Return the great circle distance between this point an another."""
        self_lat_long = (self.latitude, self.longitude)
        other_lat_long = (other.latitude, other.longitude)
        return haversine_earth_distance(self_lat_long, other_lat_long)


class RoadEdge:
    """An undirected graph edge that represents a road."""

    def __init__(
        self,
        city_a: str,
        city_b: str,
        distance: float,
        time_in_minutes: int,
        road_name: str,
    ):
        """Return a RoadEdge with the given information."""
        self.city_a = city_a
        self.city_b = city_b
        self.distance = distance
        self.time_in_minutes = time_in_minutes
        self.road_name = road_name

    def other(self, city_a_or_b: str) -> str | None:
        """Return the other city of this edge."""
        if self.city_a == city_a_or_b:
            return self.city_b
        if self.city_b == city_a_or_b:
            return self.city_a
        return None


class Graph:
    """A graph that represents city and road information."""

    def __init__(self):
        """Return an empty graph."""
        self.nodes = {}
        self.edges = []
        self.adjacency_list = {}

    def add_node(self, node: CityNode) -> None:
        """Add a node to the graph."""
        self.nodes[node.city] = node
        self.adjacency_list[node.city] = []

    def get_node(self, name: str) -> CityNode | None:
        """Return the node with the given name."""
        return self.nodes.get(name)

    def add_edge(self, edge: RoadEdge) -> None:
        """Add an edge to the graph."""
        if (
            self.get_node(edge.city_a) is None
            or self.get_node(edge.city_b) is None
        ):
            return
        new_edge_index = len(self.edges)
        self.edges.append(edge)
        self.adjacency_list[edge.city_a].append((edge.city_b, new_edge_index))
        self.adjacency_list[edge.city_b].append((edge.city_a, new_edge_index))

    def get_edge(self, edge_index: int) -> RoadEdge | None:
        """Return the edges with the given index."""
        return self.edges[edge_index]


def a_star(graph: Graph, start: str, goal: str, weight):
    """Return a path from start to goal or None on failure.

    h is the heuristic function. h(n) estimates the cost to reach goal
    from node n.

    Adapted from the pseudocode describing this algorithm from
    Wikipedia https://en.wikipedia.org/wiki/A*_search_algorithm
    """

    def reconstruct_path(
        graph: Graph,
        came_from: dict[str, (str, RoadEdge)],
        goal_name: str,
    ) -> list[(str, RoadEdge)]:
        """Return path backwards from current to the start.

        Adapted from the pseudocode describing this algorithm from
        Wikipedia https://en.wikipedia.org/wiki/A*_search_algorithm
        """
        total_path = [(graph.get_node(goal_name), came_from[goal_name][1])]
        current_name = goal_name
        while current_name in came_from:
            current_name, edge = came_from[current_name]
            total_path.insert(0, (graph.get_node(current_name), edge))
        return total_path

    # The set of discovered nodes that may need to be (re-)expanded.
    # Initially, only the start node is known.
    # This is usually implemented as a min-heap or priority queue rather
    # than a hash-set.
    open_set: set[str] = {start}

    # For node n, came_from[n] is the node immediately preceding it on
    # the cheapest path from the start to n currently known.
    came_from: dict[str, (str, RoadEdge)] = {}

    # For node n, g_score[n] is the currently known cost of the cheapest
    # path from start to n.
    g_score: dict[str, float] = {}
    g_score[start] = 0.0

    # For node n, f_score[n] = g_score[n] + h(n). f_score[n] represents
    # our current best guess as to how cheap a path could be from start
    # to finish if it goes through n.
    f_score: dict[str, float] = {}
    f_score[start] = graph.get_node(start).haversine_distance_to(
        graph.get_node(goal),
    )

    while open_set:
        # This operation can occur in O(Log(N)) time if open_set is a
        # min-heap or a priority queue
        current_name = min(
            open_set,
            key=lambda name: f_score.get(name, float("inf")),
        )
        if current_name == goal:
            return reconstruct_path(graph, came_from, current_name)
        current = graph.get_node(current_name)

        open_set.remove(current_name)
        for neighbor_name, edge_index in graph.adjacency_list[current_name]:
            neighbor = graph.get_node(neighbor_name)
            edge = graph.get_edge(edge_index)
            edge_weight = weight(edge)
            # d(current,neighbor) is the weight of the edge from current
            # to neighbor
            # tentative_g_score is the distance from start to the
            # neighbor through current
            tentative_g_score = g_score[current_name] + edge_weight
            if tentative_g_score < g_score.get(
                neighbor_name,
                float("inf"),
            ):
                # This path to neighbor is better than any previous one.
                # Record it!
                came_from[neighbor_name] = (current_name, edge)
                g_score[neighbor_name] = tentative_g_score
                f_score[neighbor_name] = (
                    tentative_g_score + current.haversine_distance_to(neighbor)
                )
                if neighbor_name not in open_set:
                    open_set.add(neighbor_name)

    # Open set is empty but goal was never reached
    return None
