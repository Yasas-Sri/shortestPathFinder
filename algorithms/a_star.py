# import math
# import heapq
# import time
# from collections import defaultdict
# import streamlit as st
# import pandas as pd
# from . import register

# # @register("A*")
# class AStarPathFinder:
#     def __init__(self, csv_file_path):
#         """Initialize the A* path finder with cities data from CSV file."""
#         self.cities = {}
#         self.graph = defaultdict(dict)
#         self.city_names = []
#         self.data_loaded = False
#         self.load_cities_from_csv(csv_file_path)
        
#         if self.data_loaded:
#             self.build_graph()


#     @register("A*")
#     def solve(finder, start: str, end: str):
#      """Wrapper so REGISTRY['A*'](finder, start, end) works."""
#      return finder.a_star(start, end)        
    
#     def load_cities_from_csv(self, file_path):
#         """Load cities data from local CSV file."""
#         try:
#             df = pd.read_csv(file_path)
            
#             # Validate required columns
#             required_columns = ['name_en', 'latitude', 'longitude']
#             missing_columns = [col for col in required_columns if col not in df.columns]
            
#             if missing_columns:
#                 st.error(f"Missing required columns: {', '.join(missing_columns)}")
#                 return
            
#             # Load cities data
#             loaded_cities = 0
#             skipped_cities = 0
            
#             for _, row in df.iterrows():
#                 try:
#                     city_name = str(row['name_en']).strip()
#                     lat = float(row['latitude'])
#                     lon = float(row['longitude'])
                    
#                     # Validate coordinates
#                     if -90 <= lat <= 90 and -180 <= lon <= 180 and city_name:
#                         self.cities[city_name] = {'lat': lat, 'lon': lon}
#                         self.city_names.append(city_name)
#                         loaded_cities += 1
#                     else:
#                         skipped_cities += 1
                        
#                 except (ValueError, TypeError):
#                     skipped_cities += 1
#                     continue
            
#             if loaded_cities == 0:
#                 st.error("No valid cities found in the CSV file")
#                 return
            
#             self.city_names.sort()  # Sort alphabetically for better UX
#             self.data_loaded = True
            
#             # Show success message
#             # message = f"Successfully loaded {loaded_cities} cities from CSV file."
#             # if skipped_cities > 0:
#             #     message += f" Skipped {skipped_cities} invalid entries."
#             # st.success(message)
            
#         except FileNotFoundError:
#             st.error(f"CSV file not found: {file_path}")
#         except Exception as e:
#             st.error(f"Error loading CSV file: {str(e)}")
    
#     def haversine_distance(self, city1, city2):
#         """Calculate the great circle distance between two points on Earth using Haversine formula."""
#         lat1, lon1 = self.cities[city1]['lat'], self.cities[city1]['lon']
#         lat2, lon2 = self.cities[city2]['lat'], self.cities[city2]['lon']
        
#         # Convert latitude and longitude from degrees to radians
#         lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        
#         # Haversine formula
#         dlat = lat2 - lat1
#         dlon = lon2 - lon1
#         a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
#         c = 2 * math.asin(math.sqrt(a))
        
#         # Radius of Earth in kilometers
#         r = 6371
#         return c * r
    
#     def build_graph(self):
#         """Build a complete weighted graph where each city is connected to every other city."""
#         self.graph = defaultdict(dict)
#         for city1 in self.city_names:
#             for city2 in self.city_names:
#                 if city1 != city2:
#                     distance = self.haversine_distance(city1, city2)
#                     self.graph[city1][city2] = distance
    
    
#     def a_star(self, start, end):
#         """Implement A* search algorithm using Haversine distance as heuristic."""
#         start_time = time.time()
        
#         def heuristic(city1, city2):
#             """Heuristic function using Haversine distance."""
#             return self.haversine_distance(city1, city2)
        
#         # Initialize data structures
#         open_set = [(0, start)]  # Priority queue: (f_score, city)
#         came_from = {}  # To reconstruct path
#         g_score = {city: float('infinity') for city in self.city_names}
#         f_score = {city: float('infinity') for city in self.city_names}
        
#         g_score[start] = 0
#         f_score[start] = heuristic(start, end)
        
#         steps = 0
#         visited_nodes = []  # To track the search process
#         open_set_tracker = set([start])  # To track nodes in open set
        
#         while open_set:
#             # Get the node with lowest f_score
#             current_f, current = heapq.heappop(open_set)
#             steps += 1
#             visited_nodes.append(current)
            
#             if current in open_set_tracker:
#                 open_set_tracker.remove(current)
            
#             # Goal reached
#             if current == end:
#                 # Reconstruct path
#                 path = []
#                 total_distance = g_score[end]
#                 while current in came_from:
#                     path.append(current)
#                     current = came_from[current]
#                 path.append(start)
#                 path.reverse()
                
#                 end_time = time.time()
#                 return {
#                     'distance': total_distance,
#                     'path': path,
#                     'time': end_time - start_time,
#                     'steps': steps,
#                     'algorithm': 'A*',
#                     'visited_nodes': visited_nodes,
#                     'success': True
#                 }
            
#             # Explore neighbors
#             for neighbor, edge_weight in self.graph[current].items():
#                 tentative_g_score = g_score[current] + edge_weight
                
#                 if tentative_g_score < g_score[neighbor]:
#                     # This path to neighbor is better than any previous one
#                     came_from[neighbor] = current
#                     g_score[neighbor] = tentative_g_score
#                     f_score[neighbor] = g_score[neighbor] + heuristic(neighbor, end)
                    
#                     if neighbor not in open_set_tracker:
#                         heapq.heappush(open_set, (f_score[neighbor], neighbor))
#                         open_set_tracker.add(neighbor)
        
#         # No path found
#         end_time = time.time()
#         return {
#             'distance': float('infinity'),
#             'path': [],
#             'time': end_time - start_time,
#             'steps': steps,
#             'algorithm': 'A*',
#             'visited_nodes': visited_nodes,
#             'success': False
#         }
    
#     def get_city_suggestions(self, query):
#         """Get city suggestions based on user input."""
#         if not query:
#             return self.city_names
        
#         query_lower = query.lower()
#         suggestions = [city for city in self.city_names if query_lower in city.lower()]
#         return suggestions[:10]  # Limit to 10 suggestions




# algos/astar.py
import time, heapq
from . import register
from utils.osrm_route import osrm_route

@register("A*")
def solve(graph, start: str, end: str, use_road=False):
    t0 = time.time()
    
    def h(x): 
        return graph.haversine_km(x, end) if not use_road else osrm_route(graph.cities[x]['lat'], graph.cities[x]['lon'], graph.cities[end]['lat'], graph.cities[end]['lon'])[0]

    open_pq = [(0.0, start)]
    open_set = {start}
    came = {}
    g = {c: float('inf') for c in graph.city_names}
    f = {c: float('inf') for c in graph.city_names}
    g[start] = 0.0
    f[start] = h(start)

    steps, visited = 0, []

    while open_pq:
        _, u = heapq.heappop(open_pq)
        if u in open_set: open_set.remove(u)
        steps += 1
        visited.append(u)

        if u == end:
            path = _reconstruct(came, start, end)
            return _pack(path, g[end], steps, time.time()-t0, "A*", visited)

        for v, w in graph.graph[u].items():
            # Use road distance if needed
            ng = g[u] + (osrm_route(graph.cities[u]['lat'], graph.cities[u]['lon'], graph.cities[v]['lat'], graph.cities[v]['lon'])[0] if use_road else w)
            if ng < g[v]:
                came[v] = u
                g[v] = ng
                f[v] = ng + h(v)
                if v not in open_set:
                    heapq.heappush(open_pq, (f[v], v))
                    open_set.add(v)

    return _fail(steps, time.time()-t0, "A*", visited)

      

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
