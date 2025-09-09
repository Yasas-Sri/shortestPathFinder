import time
from . import register

# Register this algorithm under the name "Bellman-Ford"
@register("Bellman-Ford")
def solve_bellman_ford(graph, start: str, end: str):
    """
    Bellman-Ford algorithm implementation.
    Finds the shortest path from 'start' to 'end'.
    Detects negative weight cycles if they exist.
    """

    t0 = time.time()  # Start timer for performance measurement

    # Step 1: Initialize distances
    #   - All nodes set to infinity distance
    #   - Start node distance = 0
    distance = {c: float('inf') for c in graph.city_names}
    distance[start] = 0
    predecessor = {}   # To keep track of shortest path tree
    steps, visited = 0, []  # For counting relaxations and visited nodes

    # Step 2: Relax edges |V|-1 times (where V = number of vertices)
    for _ in range(len(graph.city_names) - 1):
        updated = False  # Track if any distance was updated in this round

        for u in graph.graph:                  # Loop through all nodes
            for v, w in graph.graph[u].items(): # Check each edge (u -> v with weight w)

                # If going through u gives a shorter path to v, update it
                if distance[u] + w < distance[v]:
                    distance[v] = distance[u] + w
                    predecessor[v] = u
                    updated = True
                    steps += 1

                    # Record v as "visited" if not already
                    if v not in visited:
                        visited.append(v)

        # If no updates in this round → algorithm can stop early
        if not updated:
            break

    # Step 3: Check for negative weight cycles
    for u in graph.graph:
        for v, w in graph.graph[u].items():
            # If we can still relax an edge → negative cycle exists
            if distance[u] + w < distance[v]:
                return _fail(steps, time.time() - t0, "Bellman-Ford", visited, cycle=True)

    # Step 4: Reconstruct shortest path from start to end
    path = _reconstruct(predecessor, start, end)

    # Step 5: Return results (success)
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
