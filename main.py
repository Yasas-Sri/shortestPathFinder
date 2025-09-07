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
    algo_choice = st.selectbox("Algorithm", algo_names, index=0) 

    # Calculate button
    if st.button(" Find Shortest Path", type="primary", use_container_width=True):
        if not source_city or not destination_city:
            st.error("Please select both source and destination cities!")
        elif source_city == destination_city:
            st.error("Please select different source and destination cities!")
        else:
            solver = REGISTRY[algo_choice]
            with st.spinner(f"Running {algo_choice}..."):
                    result = solver(finder,source_city, destination_city)
            st.session_state.result = result
            print("DEBUG result:", result)
            # st.session_state.algo = result.get("algorithm", algo_choice)
            # st.write("result"+ result)




                # result = finder.a_star(source_city, destination_city)
                # st.session_state.result = result

with col3:
    st.subheader(" Cities Visualization")
    
    # Create map visualization
    df_cities = pd.DataFrame([
        {
            'city': city,
            'lat': data['lat'],
            'lon': data['lon'],
            'type': 'Source' if city == (source_city if 'source_city' in locals() else None) else ('Destination' if city == (destination_city if 'destination_city' in locals() else None) else 'Other')
        }
        for city, data in finder.cities.items()
    ])
    
    # Color mapping
    color_map = {'Source': 'red', 'Destination': 'blue', 'Other': 'green'}
    size_map = {'Source': 15, 'Destination': 15, 'Other': 8}
    
    df_cities['color'] = df_cities['type'].map(color_map)
    df_cities['size'] = df_cities['type'].map(size_map)
    
    fig_map = px.scatter_mapbox(
        df_cities,
        lat="lat",
        lon="lon",
        hover_name="city",
        color="type",
        size="size",
        size_max=20,
        zoom=6.5,
        height=400,
        color_discrete_map=color_map,
        title="Cities from CSV Data"
    )
    
    fig_map.update_layout(
        mapbox_style="open-street-map",
        margin={"r": 0, "t": 30, "l": 0, "b": 0}
    )
    
    st.plotly_chart(fig_map, use_container_width=True)

    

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
  
    """
                )


with st.expander("Learn More About BellmanFord Algorithm"):
    st.markdown("""
  
    """
                )

# st.markdown("""
# ---
# <div style='text-align: center; color: gray;'>
#     🎓 A* Algorithm Implementation | Built with Streamlit
# </div>
# """, unsafe_allow_html=True)