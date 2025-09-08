import time, heapq
from . import register

@register("Dijkstra")
def solve_dijkstra(graph, start: str, end: str):
    t0 = time.time()

    open_pq = [(0.0, start)]  # heap: (distance from start, node)
    came = {}                
    g = {c: float('inf') for c in graph.city_names}  
    g[start] = 0.0

    steps, visited = 0, []

    while open_pq:
        current_dist, u = heapq.heappop(open_pq)
        
        
        if current_dist > g[u]:
            continue

        steps += 1
        visited.append(u)

        
        if u == end:
            path = _reconstruct(came, start, end)
            return _pack(path, g[end], steps, time.time() - t0, "Dijkstra", visited)

        
        for v, w in graph.graph[u].items():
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
