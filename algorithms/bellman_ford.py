import time
from . import register
from utils.osrm_route import osrm_route

# Register this algorithm under the name "Bellman-Ford"
@register("Bellman-Ford")
def solve_bellman_ford(graph, start: str, end: str, use_road=False):
    t0 = time.time()

    distance = {c: float('inf') for c in graph.city_names}
    distance[start] = 0
    predecessor = {}
    steps, visited = 0, []

    # Relax edges |V|-1 times (where V = number of vertices)
    for _ in range(len(graph.city_names) - 1):
        updated = False

        for u in graph.graph:
            for v, w in graph.graph[u].items():
                # If road distance is enabled, use OSRM for real distance
                if use_road:
                    lat1, lon1 = graph.cities[u]['lat'], graph.cities[u]['lon']
                    lat2, lon2 = graph.cities[v]['lat'], graph.cities[v]['lon']
                    dist_km, _ = osrm_route(lat1, lon1, lat2, lon2, overview="simplified")
                    w = dist_km  # use road distance as the weight

                if distance[u] + w < distance[v]:
                    distance[v] = distance[u] + w
                    predecessor[v] = u
                    updated = True
                    steps += 1

                    if v not in visited:
                        visited.append(v)

        if not updated:
            break

    # Check for negative weight cycles
    for u in graph.graph:
        for v, w in graph.graph[u].items():
            if distance[u] + w < distance[v]:
                return _fail(steps, time.time() - t0, "Bellman-Ford", visited, cycle=True)

    path = _reconstruct(predecessor, start, end)

    return _pack(path, distance[end], steps, time.time() - t0, "Bellman-Ford", visited)


def _reconstruct(prev, s, t):
    """
    Reconstruct shortest path from 's' to 't'
    using the predecessor dictionary.
    """
    path = [t]
    while path[-1] != s:
        # If no predecessor exists → path not found
        if path[-1] not in prev:
            return []
        path.append(prev[path[-1]])
    path.reverse()  # Reverse because we built path backwards
    return path


def _pack(path, distance, steps, elapsed, algo, visited):
    """
    Pack a successful result into a dictionary.
    """
    return {
        "distance": distance,     # Final shortest distance
        "path": path,             # Shortest path sequence of nodes
        "time": elapsed,          # Time taken to compute
        "steps": steps,           # Number of relaxations done
        "algorithm": algo,        # Algorithm name
        "visited_nodes": visited, # Nodes that were relaxed
        "success": bool(path)     # True if a path was found
    }


def _fail(steps, elapsed, algo, visited, cycle=False):
    """
    Pack a failure result (no path or negative cycle).
    """
    return {
        "distance": float('inf'), # No valid distance
        "path": [],               # No path
        "time": elapsed,
        "steps": steps,
        "algorithm": algo,
        "visited_nodes": visited,
        "success": False,
        "negative_cycle": cycle   # True if negative cycle detected
    }
