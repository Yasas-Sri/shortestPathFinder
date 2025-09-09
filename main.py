import streamlit as st
import pandas as pd
import math
import heapq
import time
from collections import defaultdict
import plotly.graph_objects as go
import plotly.express as px
# from algorithms.a_star import AStarPathFinder
from algorithms import REGISTRY
from core.graph import CityGraph


# at top of file
import folium
from streamlit_folium import st_folium
import requests

def osrm_route(lat1, lon1, lat2, lon2, overview="full"):
    """Optional: get real road route from OSRM public server."""
    url = (
        "https://router.project-osrm.org/route/v1/driving/"
        f"{lon1},{lat1};{lon2},{lat2}"
        f"?overview={overview}&alternatives=false&steps=false&geometries=geojson"
    )
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    data = r.json()
    if data.get("code") != "Ok" or not data.get("routes"):
        raise ValueError(f"Routing failed: {data}")
    route = data["routes"][0]
    dist_km = route["distance"] / 1000.0
    coords = route["geometry"]["coordinates"]  # [ [lon,lat], ... ]
    latlon = [(lat, lon) for lon, lat in coords]
    return dist_km, latlon




# Configure Streamlit page
st.set_page_config(
    page_title="Shortest Path finder",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ===== CONFIGURATION =====
# Replace this with the path to your CSV file
CSV_FILE_PATH = "cities.csv"  # Change this to your actual CSV file path

# Initialize the path finder with your CSV file
@st.cache_data
def load_path_finder():
    # return AStarPathFinder(CSV_FILE_PATH)
     return CityGraph(CSV_FILE_PATH, k_neighbors=None)

# Custom CSS for better styling
st.markdown("""
<style>
    .metric-container {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# App Header
st.title("Shortest Path Finder")
st.markdown("**Find the shortest path between cities using different algorithms**")
st.markdown("---")

# Load the path finder
finder = load_path_finder()
algo_names = sorted(REGISTRY.keys())

# Check if data was loaded successfully
# if not finder.data_loaded:
#     st.error(f" Failed to load data from: {CSV_FILE_PATH}")
#     st.markdown("""
#     ### Please check:
#     1. **File Path**: Make sure the CSV file path is correct
#     2. **File Format**: Your CSV should have columns: `name_en`, `latitude`, `longitude`
#     3. **File Location**: Ensure the file exists in the specified location
    
#     ### Current Configuration:
#     ```
#     CSV_FILE_PATH = "{}"
#     ```
    
#     Update the `CSV_FILE_PATH` variable in the code with your actual file path.
#     """.format(CSV_FILE_PATH))
#     st.stop()

# Sidebar with information
# with st.sidebar:
#     st.header(" Dataset Information")
#     st.success(f"Loaded {len(finder.city_names)} cities")
#     st.info(f" File: {CSV_FILE_PATH}")
    
#     st.markdown("---")
    
#     # Algorithm Information
#     st.header("ℹ About A* Algorithm")
#     st.markdown("""
#     **A* Search** uses:
    
#     - **g(n)**: Actual cost from start to node n
#     - **h(n)**: Heuristic estimate from n to goal
#     - **f(n) = g(n) + h(n)**: Total estimated cost
    
#     **Heuristic**: Haversine distance
    
#     **Properties**:
#     -  Optimal (finds shortest path)
#     -  Complete (always finds solution)
#     -  Efficient (guided by heuristic)
#     """)

# Main content
col1, col2, col3 = st.columns([1, 1,1])

with col1:
    st.subheader("🏙️ City Selection")
    
    # Input method selection
    input_method = st.radio(
        "Choose input method:",
        ["Dropdown Selection", "Type City Name"],
        horizontal=True
    )
    
    if input_method == "Dropdown Selection":
        # Dropdown selection
        source_city = st.selectbox(
            "Source City:",
            finder.city_names,
            help="Select the starting city from the dropdown"
        )
        
        destination_city = st.selectbox(
            "Destination City:",
            finder.city_names,
            help="Select the destination city from the dropdown"
        )
    
    else:
        # Text input with suggestions
        col_a, col_b = st.columns(2)
        
        with col_a:
            st.write("**Source City:**")
            source_input = st.text_input(
                "Type source city name:",
                placeholder="Start typing city name...",
                label_visibility="collapsed"
            )
            
            if source_input:
                source_suggestions = finder.get_city_suggestions(source_input)
                if source_suggestions:
                    source_city = st.selectbox(
                        "Select from suggestions:",
                        source_suggestions,
                        key="source_suggestions"
                    )
                else:
                    st.error("No matching cities found!")
                    source_city = None
            else:
                source_city = finder.city_names[0] if finder.city_names else None
        
        with col_b:
            st.write("**Destination City:**")
            dest_input = st.text_input(
                "Type destination city name:",
                placeholder="Start typing city name...",
                label_visibility="collapsed"
            )
            
            if dest_input:
                dest_suggestions = finder.get_city_suggestions(dest_input)
                if dest_suggestions:
                    destination_city = st.selectbox(
                        "Select from suggestions:",
                        dest_suggestions,
                        key="dest_suggestions"
                    )
                else:
                    st.error("No matching cities found!")
                    destination_city = None
            else:
                destination_city = finder.city_names[1] if len(finder.city_names) > 1 else None
    
    # Show selected cities
    # if source_city and destination_city:
    #     st.markdown(f"**Route:** {source_city} → {destination_city}")
        
    #     # Calculate straight-line distance as reference
    #     if source_city != destination_city:
    #         straight_distance = finder.haversine_distance(source_city, destination_city)
    #         st.info(f"Straight-line distance: {straight_distance:.2f} km")
    

with col2:
    st.subheader("⚙️ Algorithm Selection")
    col_a, col_b = st.columns(2)
    with col_a:  
        algo_choice = st.selectbox("Algorithm", algo_names, index=0) 
    with col_b: 
         k_neighbors = st.number_input(
           "No of neighbors", 
            min_value=1, 
            max_value=2155, 
            value=5,  # default
            step=1
    )




    # Calculate button
    if st.button(" Find Shortest Path", type="primary", use_container_width=True):
        if not source_city or not destination_city:
            st.error("Please select both source and destination cities!")
        elif source_city == destination_city:
            st.error("Please select different source and destination cities!")
        else:
            solver = REGISTRY[algo_choice]
            with st.spinner(f"Running {algo_choice}..."):
                    finder.set_neighbors(int(k_neighbors))
                    result = solver(finder,source_city, destination_city)
            st.session_state.result = result
            print("DEBUG result:", result)
            # st.session_state.algo = result.get("algorithm", algo_choice)
            # st.write("result"+ result)




                # result = finder.a_star(source_city, destination_city)
                # st.session_state.result = result






# with col3:
#     st.subheader("🗺️ Cities Visualization (Folium)")

#     # Build a small DataFrame for convenience
#     df_cities = pd.DataFrame([
#         {
#             "city": city,
#             "lat": data["lat"],
#             "lon": data["lon"],
#             "type": (
#                 "Source" if "source_city" in locals() and city == source_city
#                 else "Destination" if "destination_city" in locals() and city == destination_city
#                 else "Other"
#             ),
#         }
#         for city, data in finder.cities.items()
#     ])

#     if df_cities.empty:
#         st.info("No cities to display.")
#     else:
#         # Center map on mean location
#         center = [df_cities["lat"].mean(), df_cities["lon"].mean()]
#         fmap = folium.Map(location=[7.5, 80.5], zoom_start=7)

#         # Add markers
#         color_map = {"Source": "red", "Destination": "blue", "Other": "green"}
#         radius_map = {"Source": 9, "Destination": 9, "Other": 6}

#         for _, row in df_cities.iterrows():
#             folium.CircleMarker(
#                 location=[row.lat, row.lon],
#                 radius=radius_map.get(row["type"], 6),
#                 color=color_map.get(row["type"], "green"),
#                 fill=True,
#                 fill_color=color_map.get(row["type"], "green"),
#                 fill_opacity=0.9,
#                 tooltip=f"{row.city} ({row['type']})",
#             ).add_to(fmap)

#         # Draw the computed path (straight segments between city coordinates)
#         res = st.session_state.get("result")
#         if res and res.get("success") and res.get("path"):
#             path = res["path"]

#             # Option: toggle to use real road route from OSRM for the overall path
#             use_osrm = st.checkbox("Draw actual road route (OSRM)", value=False)

#             if use_osrm and len(path) >= 2:
#                 try:
#                     lat1, lon1 = finder.cities[path[0]]["lat"], finder.cities[path[0]]["lon"]
#                     lat2, lon2 = finder.cities[path[-1]]["lat"], finder.cities[path[-1]]["lon"]
#                     road_km, road_poly = osrm_route(lat1, lon1, lat2, lon2, overview="full")
#                     folium.PolyLine(road_poly, weight=5, color="orange", opacity=0.8,
#                                     tooltip=f"Road route ~{road_km:.1f} km").add_to(fmap)
#                 except Exception as e:
#                     st.warning(f"OSRM route failed: {e}. Drawing straight segments instead.")
#                     use_osrm = False  # fall back to straight segments

#             if not use_osrm:
#                 # Draw straight segments between city nodes in the computed path
#                 for i in range(len(path) - 1):
#                     a, b = path[i], path[i + 1]
#                     lat1, lon1 = finder.cities[a]["lat"], finder.cities[a]["lon"]
#                     lat2, lon2 = finder.cities[b]["lat"], finder.cities[b]["lon"]
#                     folium.PolyLine([[lat1, lon1], [lat2, lon2]],
#                                     weight=5, color="orange", opacity=0.8,
#                                     tooltip=f"{a} → {b}").add_to(fmap)

#         # Fit bounds to all markers
#         sw = [df_cities["lat"].min(), df_cities["lon"].min()]
#         ne = [df_cities["lat"].max(), df_cities["lon"].max()]
#         fmap.fit_bounds([sw, ne])

#         # Render in Streamlit
#         st_folium(fmap, width=None, height=420)











# with col3:
#     st.subheader(" Cities Visualization")
    
#      # Use stable source/dest (fall back to current widget values)
#     current_src = st.session_state.get("src", source_city if 'source_city' in locals() else None)
#     current_dst = st.session_state.get("dst", destination_city if 'destination_city' in locals() else None)

#     # Build DF with robust typing
#     df_cities = pd.DataFrame([
#         {
#             "city": city,
#             "lat": data["lat"],
#             "lon": data["lon"],
#             "type": (
#                 "Source" if current_src and city == current_src
#                 else "Destination" if current_dst and city == current_dst
#                 else "Other"
#             ),
#         }
#         for city, data in finder.cities.items()
#     ])
    
    
#     # st.plotly_chart(fig_map, use_container_width=True)
#     fig = go.Figure()

#        # 1) Draw path first (so markers appear on top)
#     res = st.session_state.get("result")
#     if res and res.get("success") and res.get("path"):
#         path = res["path"]
#         if len(path) >= 2:
#             lat_path = [finder.cities[c]["lat"] for c in path]
#             lon_path = [finder.cities[c]["lon"] for c in path]
#             fig.add_trace(go.Scattermapbox(
#                 lat=lat_path, lon=lon_path,
#                 mode="lines",
#                 line=dict(width=4, color="#4136dd"),
#                 name="Shortest path"
#             ))

#     # 1) Other cities as small dots 
#     others = df_cities[df_cities["type"] == "Other"]
#     if not others.empty:
#       fig.add_trace(go.Scattermapbox(
#          lat=others["lat"], lon=others["lon"],
#          mode="markers",
#          hovertext=others["city"],
#          hoverinfo="text",
#          marker=dict(size=8, color="#2ecc71", opacity=0.9, symbol="circle"),
#          name="Other"
#        ))

    
#        # 3) Source marker (on top)
#     src = df_cities[df_cities["type"] == "Source"]
#     if not src.empty:
#         # halo (draw first so it stays behind)
#         fig.add_trace(go.Scattermapbox(
#          lat=src["lat"], lon=src["lon"],
#          mode="markers",
#         #  marker=dict(size=30, color="rgba(255,255,255,0.9)", symbol="circle"),
#          hoverinfo="skip",
#          name="",
#          showlegend=False
#     ))
#     # marker
#         fig.add_trace(go.Scattermapbox(
#           lat=src["lat"], lon=src["lon"],
#           mode="markers+text",
#           marker=dict(size=10, color="#e74c3c", symbol="circle"),
#           text=src["city"], textposition="top center",
#           hovertext=src["city"], hoverinfo="text",
#          name="Source"
#     ))
    

#     # 4) Destination marker (on top)
#     dst = df_cities[df_cities["type"] == "Destination"]
#     if not dst.empty:
#         fig.add_trace(go.Scattermapbox(
#          lat=dst["lat"], lon=dst["lon"],
#          mode="markers",
#         #  marker=dict(size=30, color="rgba(255,255,255,0.9)", symbol="circle"),
#          hoverinfo="skip",
#          name="",
#          showlegend=False
#     ))
#     fig.add_trace(go.Scattermapbox(
#         lat=dst["lat"], lon=dst["lon"],
#         mode="markers+text",
#         marker=dict(size=10, color="#3498db", symbol="circle"),
#         text=dst["city"], textposition="top center",
#         hovertext=dst["city"], hoverinfo="text",
#         name="Destination"
#     ))


#     # Layout: center + OSM tiles + keep UI state across reruns
#     fig.update_layout(
#        mapbox=dict(
#          style="open-street-map",
#          center=dict(lat=df_cities["lat"].mean(), lon=df_cities["lon"].mean()),
#          zoom=6.5
#       ),
#        margin=dict(l=0, r=0, t=30, b=0),
#        uirevision="keep"  # keeps zoom/position on widget changes
# )

#     # IMPORTANT: enable mouse wheel zoom in Streamlit
#     st.plotly_chart(fig, use_container_width=True, config={"scrollZoom": True})




with col3:
    st.subheader("🗺️ Cities Visualization")

    # Pull the computed path (if any)
    res = st.session_state.get("result")
    path = res["path"] if res and res.get("success") else []
    path_nodes = set(path)

    # Split nodes
    all_names = list(finder.cities.keys())
    others = [c for c in all_names if c not in path_nodes]
    inter = path[1:-1] if len(path) >= 3 else []  # nodes between src & dst
    src_name = path[0] if path else None
    dst_name = path[-1] if path else None

    # Optional: hide non-path nodes completely
    #if(res):
    hide_non_path = st.checkbox("Hide nodes not on the shortest path", value=False)

    fig = go.Figure()

    # 1) Path line (draw first so markers appear on top)
    if len(path) >= 2:
        lat_path = [finder.cities[c]["lat"] for c in path]
        lon_path = [finder.cities[c]["lon"] for c in path]
        fig.add_trace(go.Scattermapbox(
            lat=lat_path, lon=lon_path,
            mode="lines",
            line=dict(width=4, color="#4136dd"),
            name="Shortest path",
            showlegend=False
        ))

    # 2) Non-path nodes → gray (or hidden)
    if not hide_non_path and others:
        fig.add_trace(go.Scattermapbox(
            lat=[finder.cities[c]["lat"] for c in others],
            lon=[finder.cities[c]["lon"] for c in others],
            mode="markers",
            marker=dict(size=8, color="lightgray", opacity=0.45, symbol="circle"),
            text=others, hoverinfo="text", name="Other", showlegend=False
        ))

    # 3) Intermediate path nodes (not src/dst) → gold
    if inter:
        fig.add_trace(go.Scattermapbox(
            lat=[finder.cities[c]["lat"] for c in inter],
            lon=[finder.cities[c]["lon"] for c in inter],
            mode="markers+text",
            marker=dict(size=10, color="#f1c40f", symbol="circle"),
            text=inter, textposition="top center",
            hovertext=inter, hoverinfo="text",
            name="Path nodes", showlegend=True
        ))

    # 4) Source with halo
    if src_name:
        lat_s, lon_s = finder.cities[src_name]["lat"], finder.cities[src_name]["lon"]
        fig.add_trace(go.Scattermapbox(  # halo
            lat=[lat_s], lon=[lon_s], mode="markers",
            # marker=dict(size=28, color="rgba(255,255,255,0.9)", symbol="circle"),
            hoverinfo="skip", name="", showlegend=False
        ))
        fig.add_trace(go.Scattermapbox(  # marker
            lat=[lat_s], lon=[lon_s], mode="markers+text",
            marker=dict(size=10, color="#e74c3c", symbol="circle"),
            text=[src_name], textposition="top center",
            hovertext=[src_name], hoverinfo="text",
            name="Source"
        ))

    # 5) Destination with halo
    if dst_name:
        lat_d, lon_d = finder.cities[dst_name]["lat"], finder.cities[dst_name]["lon"]
        fig.add_trace(go.Scattermapbox(  # halo
            lat=[lat_d], lon=[lon_d], mode="markers",
            # marker=dict(size=28, color="rgba(255,255,255,0.9)", symbol="circle"),
            hoverinfo="skip", name="", showlegend=False
        ))
        fig.add_trace(go.Scattermapbox(  # marker
            lat=[lat_d], lon=[lon_d], mode="markers+text",
            marker=dict(size=10, color="#3498db", symbol="circle"),
            text=[dst_name], textposition="top center",
            hovertext=[dst_name], hoverinfo="text",
            name="Destination"
        ))

    # Layout
    # (center on path if exists, else on all cities)
    if path:
        center_lat = sum(finder.cities[c]["lat"] for c in path) / len(path)
        center_lon = sum(finder.cities[c]["lon"] for c in path) / len(path)
    else:
        df_cities = pd.DataFrame([
            {"city": c, "lat": finder.cities[c]["lat"], "lon": finder.cities[c]["lon"]}
            for c in all_names
        ])
        center_lat = df_cities["lat"].mean()
        center_lon = df_cities["lon"].mean()

    fig.update_layout(
        mapbox=dict(style="open-street-map", center=dict(lat=center_lat, lon=center_lon), zoom=6.5),
        margin=dict(l=0, r=0, t=30, b=0),
        uirevision="keep",
        legend=dict(orientation="v", y=0.02)
    )

    st.plotly_chart(fig, use_container_width=True, config={"scrollZoom": True})








# Results section
if hasattr(st.session_state, 'result'):
    result = st.session_state.result
    print("result", result)
    algo_used = result['algorithm']
    # algo_used = result.algorithm
    st.markdown("---")
    st.header( f"{algo_used} Algorithm Results")
    
    if result['success']:
        # Success message
        st.markdown(f"""
        <div class="success-box">
            <h4> Path Found Successfully!</h4>
            <p>{algo_used} algorithm found the optimal path from <strong>{source_city}</strong> to <strong>{destination_city}</strong></p>
        </div>
        """, unsafe_allow_html=True)
        
        # Key metrics
        col3, col4, col5, col6 = st.columns(4)
        
        with col3:
            st.metric(
                " Total Distance",
                f"{result['distance']:.2f} km",
                help="Total distance of the shortest path"
            )
        
        with col4:
            st.metric(
                " Execution Time",
                f"{result['time']:.6f} s",
                help="Time taken by the algorithm"
            )
        
        with col5:
            st.metric(
                " Algorithm Steps",
                result['steps'],
                help="Number of nodes explored"
            )
        
        with col6:
            st.metric(
                " Path Length",
                f"{len(result['path'])} cities",
                help="Number of cities in the path"
            )
        
        # Path visualization
        st.subheader(" Optimal Path")
        
        # Create path string with arrows
        path_str = " → ".join(result['path'])
        st.markdown(f"**Route:** {path_str}")
        
        # Path details in expandable section
        with st.expander("📋 Detailed Path Information", expanded=True):
            path_df = []
            total_dist = 0
            
            for i in range(len(result['path']) - 1):
                current_city = result['path'][i]
                next_city = result['path'][i + 1]
                segment_distance = finder.graph[current_city][next_city]
                total_dist += segment_distance
                
                path_df.append({
                    'Step': i + 1,
                    'From': current_city,
                    'To': next_city,
                    'Distance (km)': f"{segment_distance:.2f}",
                    'Cumulative (km)': f"{total_dist:.2f}"
                })
            
            if path_df:
                st.dataframe(pd.DataFrame(path_df), use_container_width=True)
        
        # Algorithm performance analysis
        st.subheader(" Algorithm Performance")
        
        # Efficiency metrics
        col7, col8 = st.columns(2)
        
        with col7:
            total_cities = len(finder.city_names)
            exploration_ratio = (result['steps'] / total_cities) * 100
            
            st.markdown(f"""
            <div class="info-box">
                <h5> Search Efficiency</h5>
                <p><strong>Cities Explored:</strong> {result['steps']} out of {total_cities}</p>
                <p><strong>Exploration Ratio:</strong> {exploration_ratio:.1f}%</p>
                <p><strong>Nodes Visited:</strong> {len(result['visited_nodes'])}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col8:
            if result['time'] > 0:
                steps_per_second = result['steps'] / result['time']
                st.markdown(f"""
                <div class="info-box">
                    <h5>⚡ Performance Metrics</h5>
                    <p><strong>Steps per Second:</strong> {steps_per_second:,.0f}</p>
                    <p><strong>Time per Step:</strong> {(result['time']/result['steps'])*1000:.3f} ms</p>
                    <p><strong>Memory Efficiency:</strong> O(b^d)</p>
                </div>
                """, unsafe_allow_html=True)
        
        # Visited nodes visualization
        if st.checkbox(" Show Algorithm Exploration Process"):
            st.write("**Nodes explored by {algo_used} algorithm (in order):**")
            visited_str = " → ".join(result['visited_nodes'][:20])  # Show first 20
            if len(result['visited_nodes']) > 20:
                visited_str += f" ... (+{len(result['visited_nodes'])-20} more)"
            st.text(visited_str)
    
    else:
        # No path found
        st.error(" No path found between the selected cities!")
        st.write(f"Algorithm explored {result['steps']} nodes in {result['time']:.6f} seconds")

# Footer with algorithm explanation
st.markdown("---")
with st.expander("Learn More About A* Algorithm"):
    st.markdown("""
    ### How A* Works:
    
    1. **Initialization**: Start with source city, set g(start) = 0
    2. **Evaluation**: For each city, calculate f(n) = g(n) + h(n)
       - g(n): Actual distance from start
       - h(n): Heuristic distance to goal (straight-line distance)
    3. **Selection**: Always explore the city with lowest f(n) value
    4. **Expansion**: Update neighbors if better path found
    5. **Termination**: Stop when destination is reached
    
    ### Why A* is Optimal:
    - Uses **admissible heuristic** (never overestimates)
    - **Haversine distance** is perfect heuristic for geographical problems
    - Guarantees shortest path if heuristic is consistent
    
    ### Time Complexity: O(b^d)
    - b: branching factor (average neighbors per city)
    - d: depth of optimal solution
    """)


with st.expander("Learn More About Dijikstra Algorithm"):
    st.markdown("""
     ### How Dijkstra’s Algorithm Works:

1. **Initialization**:
Start with the source city, set d(source) = 0 and all other cities d(city) = ∞. Mark all cities as unvisited.

2. **Selection**:
Select the unvisited city with the smallest tentative distance d(city) and mark it as visited.

3. **Relaxation (Greedy Choice)**:
For the selected city u, update the distances for its unvisited neighbors v:

d(v)=min⁡(d(v),d(u)+w(u,v))
d(v)=min(d(v),d(u)+w(u,v))

where w(u, v) is the weight (distance) between u and v.

4.**Repeat**:
Repeat the selection and relaxation process for all cities until the destination is reached or all cities have been visited.

5.**Termination**:
The algorithm finishes when the shortest path to the destination city is found, or when all cities have been processed.

### Why Dijkstra is Efficient:

- Optimal for non-negative weights: Dijkstra’s algorithm guarantees the shortest path for graphs with non-negative edge weights.

- Greedy approach: It uses a greedy strategy, always exploring the most promising cities first (the ones with the smallest current distance).

- Faster than Bellman-Ford: It is generally faster than Bellman-Ford (O(V * log V + E)) when the graph has no negative weights.

### Time Complexity:
O((V+E)log⁡V)

Where:

- V = Number of cities (vertices).

- E = Number of edges.

The log term comes from using a priority queue (min-heap) for efficient selection of the minimum distance city.
    """
                )


with st.expander("Learn More About BellmanFord Algorithm"):
    st.markdown("""
     ### How Bellman-Ford Works:

1. **Initialization**:
Start with the source city and set the distance d(source) = 0 and all other cities d(city) = ∞.

2.**Relaxation**:
For each edge (u, v) in the graph, if the distance to v through u is shorter than the current distance to v, update d(v).

Relaxation Rule:

d(v)=min⁡(d(v),d(u)+w(u,v))

where w(u, v) is the weight of the edge from u to v.

3.**Repeat Relaxation (V-1 times)**:
Repeat step 2 for all edges V-1 times where V is the number of cities. This ensures that the shortest paths are found.

4.**Negative Cycle Detection (Optional)**:
After V-1 iterations, check for negative weight cycles. If any distance can still be updated, it means there’s a negative weight cycle.

5.**Termination**:
Stop after the V-1 iterations or when no further relaxation is possible. If a negative cycle is detected, report it.

### Why Bellman-Ford is Useful:

- Handles negative weights: Bellman-Ford can work with graphs that contain negative weight edges (unlike Dijkstra).

- Negative cycle detection: It can detect negative weight cycles in the graph, making it useful in applications like currency arbitrage or certain financial models.

- Not optimal for large graphs: It’s slower than Dijkstra’s algorithm since it checks all edges for each city in every iteration (O(V * E) time complexity).

### Time Complexity:
O(V×E)


Where:

- V = Number of cities (vertices).

- E = Number of edges.
    """
                )

# st.markdown("""
# ---
# <div style='text-align: center; color: gray;'>
#     🎓 A* Algorithm Implementation | Built with Streamlit
# </div>
# """, unsafe_allow_html=True)