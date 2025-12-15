from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional
import requests, re, math

app = FastAPI()

DEPOT_LAT = -25.2960
DEPOT_LON = -57.6420
SPEED_KMH = 28

class Stop(BaseModel):
    name: str
    link: str
    deadline: Optional[str] = None
    notes: Optional[str] = None

class OptimizeRequest(BaseModel):
    start_time: str
    drivers: int = 1
    use_third_party: bool = False
    far_km_threshold: float = 15
    service_min: int = 6
    stops: List[Stop]

def follow(url):
    try:
        return requests.get(url, allow_redirects=True, timeout=10).url
    except:
        return url

def extract_latlon(url):
    m = re.search(r"@(-?\d+\.\d+),(-?\d+\.\d+)", url)
    if m:
        return float(m.group(1)), float(m.group(2))
    m = re.search(r"(-?\d+\.\d+),(-?\d+\.\d+)", url)
    if m:
        return float(m.group(1)), float(m.group(2))
    return None

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2-lat1)
    dlon = math.radians(lon2-lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
    return 2 * R * math.asin(math.sqrt(a))

@app.post("/optimize")
def optimize(req: OptimizeRequest):
    routes = []

    for stop in req.stops:
        final = follow(stop.link)
        ll = extract_latlon(final)
        if not ll:
            continue

        km = haversine(DEPOT_LAT, DEPOT_LON, ll[0], ll[1])
        eta_minutes = int((km / SPEED_KMH) * 60)

        routes.append({
            "driver_id": "driver_1",
            "total_km": round(km, 1),
            "total_late_min": 0,
            "map_url": f"https://www.google.com/maps/dir/?api=1&origin={DEPOT_LAT},{DEPOT_LON}&destination={ll[0]},{ll[1]}",
            "stops": [{
                "name": stop.name,
                "lat": ll[0],
                "lon": ll[1],
                "deadline": stop.deadline,
                "ready": None,
                "service_min": req.service_min,
                "eta": req.start_time,
                "status": "on_time",
                "notes": stop.notes
            }]
        })

    return {
        "depot": {"lat": DEPOT_LAT, "lon": DEPOT_LON},
        "routes": routes,
        "unresolved": []
    }
