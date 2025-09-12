import time, heapq
from . import register
from utils.osrm_route import osrm_route

@register("Dijkstra")
def solve_dijkstra(graph, start: str, end: str, use_road=False):
    t0 = time.time()

    open_pq = [(0.0, start)]  # heap: (distance from start, node)
    came = {}                
    g = {c: float('inf') for c in graph.city_names}  
    g[start] = 0.0

    steps, visited = 0, []

    while open_pq:
        current_dist, u = heapq.heappop(open_pq)

        # Skip if the node has already been processed with a better distance
        if current_dist > g[u]:
            continue

        steps += 1
        if u not in visited:
            visited.append(u)

        if u == end:
            path = _reconstruct(came, start, end)
            return _pack(path, g[end], steps, time.time() - t0, "Dijkstra", visited)

        # Relax neighbors
        for v, w in graph.graph[u].items():
            # If road distance is enabled, use OSRM for real distance
            if use_road:
                lat1, lon1 = graph.cities[u]['lat'], graph.cities[u]['lon']
                lat2, lon2 = graph.cities[v]['lat'], graph.cities[v]['lon']
                dist_km, _ = osrm_route(lat1, lon1, lat2, lon2, overview="simplified")
                w = dist_km  # use road distance as the weight
            ng = g[u] + w
            if ng < g[v]:
                came[v] = u
                g[v] = ng
                heapq.heappush(open_pq, (g[v], v))

    return _fail(steps, time.time() - t0, "Dijkstra", visited)


def _reconstruct(prev, s, t):
    path = [t]
    while path[-1] != s:
        if path[-1] not in prev:
            return []
        path.append(prev[path[-1]])
    path.reverse()
    return path


def _pack(path, distance, steps, elapsed, algo, visited):
    return {
        "distance": distance,
        "path": path,
        "time": elapsed,
        "steps": steps,
        "algorithm": algo,
        "visited_nodes": visited,
        "success": bool(path)
    }


def _fail(steps, elapsed, algo, visited):
    return {
        "distance": float('inf'),
        "path": [],
        "time": elapsed,
        "steps": steps,
        "algorithm": algo,
        "visited_nodes": visited,
        "success": False
    }
