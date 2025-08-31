
import os, requests
from typing import Optional, Dict, Any
API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

def place_from_latlng(lat: float, lng: float, radius_m: int = 120) -> Optional[Dict[str, Any]]:
    if not API_KEY:
        return None
    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
    params = {
        "key": API_KEY,
        "location": f"{lat},{lng}",
        "radius": radius_m,
        "type": "restaurant"
    }
    r = requests.get(url, params=params, timeout=15)
    if r.status_code != 200:
        return None
    data = r.json()
    results = data.get("results", [])
    if not results:
        return None
    top = results[0]
    return {
        "name": top.get("name"),
        "place_id": top.get("place_id"),
        "vicinity": top.get("vicinity")
    }
