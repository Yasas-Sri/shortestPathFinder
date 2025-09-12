import requests
import streamlit as st

@st.cache_data(ttl=24*3600, show_spinner=False)  # Cache for 24 hours
def osrm_route(lat1, lon1, lat2, lon2, overview="simplified"):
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
    coords = route["geometry"]["coordinates"]  # [ [lon, lat], ... ]
    latlon = [(lat, lon) for lon, lat in coords]
    return dist_km, latlon
