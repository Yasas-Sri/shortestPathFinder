# Shortest Path Finder

## Overview
<img width="1920" height="955" alt="Image" src="https://github.com/user-attachments/assets/c65072d4-79e1-47f0-b5bc-97648c7d2056" />
This project implements an interactive **Shortest Path Finder** for Sri Lankan cities. The application allows users to:

- Select a **source** and **destination** city from a predefined list.
- Compute the **shortest path** using multiple algorithms.
- Compare results between **A\***, **Dijkstra**, and **Bellman-Ford** algorithms.
- Visualize paths on an interactive map.
- Optionally calculate **real road distances** using the **OSRM API**.

The application is implemented using **Python**, **Streamlit**, and **Plotly** for visualization.

---

## Features

- **Algorithms Implemented**
  - **A\***: Heuristic-based shortest path using Haversine distance.
  - **Dijkstra**: Greedy shortest path algorithm for non-negative weights.
  - **Bellman-Ford**: Dynamic programming-based shortest path algorithm with negative weight handling.

- **Visualization**
  - Interactive map with **source**, **destination**, and **intermediate path nodes** highlighted.
  - Optional **highlighting of non-path nodes**.
  - Scroll-zoom enabled for smooth navigation.

- **Real Road Distance Calculation**
  - Uses **OSRM API** to calculate actual road distances along the path.
  - Cached for efficiency to avoid repeated API requests.

- **User Controls**
  - Select algorithm from a dropdown.
  - Adjust **k-nearest neighbors** for sparse graphs.
  - Toggle **real road distances**.
  - Hide or show nodes not on the path.

---

## Installation

1. Clone the repository:

```bash
git clone https://github.com/yourusername/shortest-path-finder.git
cd shortest-path-finder
```
2.Create a Python virtual environment (recommended):

```bash
python -m venv venv
source venv/bin/activate  # Linux / macOS
venv\Scripts\activate     # Windows
```
3.Install dependencies:

```bash
pip install -r requirements.txt
```
## Usage
Launch the Streamlit app:

```bash
streamlit run main.py
```
## Web app
```bash
https://pathfinderdeployment-xsmrynaisbucguk6fc9yi3.streamlit.app/ 
```

