# core/graph.py
import math
import pandas as pd
from collections import defaultdict

class CityGraph:
    def __init__(self, csv_path: str, k_neighbors: int | None = None):
        self.csv_path = csv_path
        self.cities = {}       # name -> {lat, lon}
        self.city_names = []   # sorted names
        self.graph = defaultdict(dict)  # adjacency: u -> {v: weight_km}
        self.load(csv_path)
        self.build_graph(k_neighbors=k_neighbors)

    def load(self, path: str):
        df = pd.read_csv(path)
        req = ['name_en', 'latitude', 'longitude']
        if not all(c in df.columns for c in req):
            raise ValueError(f"CSV must contain: {', '.join(req)}")

        for _, r in df.iterrows():
            try:
                name = str(r['name_en']).strip()
                lat  = float(r['latitude'])
                lon  = float(r['longitude'])
                if name and -90<=lat<=90 and -180<=lon<=180:
                    self.cities[name] = {'lat': lat, 'lon': lon}
            except Exception:
                pass
        self.city_names = sorted(self.cities.keys())

    def haversine_km(self, a: str, b: str) -> float:
        lat1, lon1 = self.cities[a]['lat'], self.cities[a]['lon']
        lat2, lon2 = self.cities[b]['lat'], self.cities[b]['lon']
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        dlat, dlon = lat2 - lat1, lon2 - lon1
        h = (math.sin(dlat/2)**2
             + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2)
        return 6371.0 * 2 * math.asin(math.sqrt(h))

    def build_graph(self, k_neighbors: int | None = None):
        """Complete graph by default; or k-NN if k_neighbors is set."""
        self.graph.clear()
        if k_neighbors and k_neighbors > 0:
            for u in self.city_names:
                dists = [(v, self.haversine_km(u, v)) for v in self.city_names if v != u]
                dists.sort(key=lambda x: x[1])
                for v, w in dists[:k_neighbors]:
                    self.graph[u][v] = w
        else:
            for u in self.city_names:
                for v in self.city_names:
                    if u != v:
                        self.graph[u][v] = self.haversine_km(u, v)


    def set_neighbors(self, k: int | None = None):
        self.build_graph(k_neighbors=k)

    def get_city_suggestions(self, query):
        """Get city suggestions based on user input."""
        if not query:
            return self.city_names
        
        query_lower = query.lower()
        suggestions = [city for city in self.city_names if query_lower in city.lower()]
        return suggestions[:10]  # Limit to 10 suggestions    