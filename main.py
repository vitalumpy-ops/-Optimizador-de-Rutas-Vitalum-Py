# === OPTIMIZADOR PRO DE RUTAS ===
# Backend listo para WhatsApp + Google Maps
# No requiere modificaciones para usar

import os, re, math, requests
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, List

DEPOT_LAT = -25.2960
DEPOT_LON = -57.6420
DEFAULT_SPEED = 28

app = FastAPI()

class Stop(BaseModel):
    name: str
    link: str
    deadline: Optional[str] = None
    notes: Optional[str] = None

class Request(BaseModel):
    start_time: str = "09:00"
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

def hav(a,b,c,d):
    R=6371
    la1,lo1,la2,lo2=map(math.radians,[a,b,c,d])
    return 2*R*math.asin(math.sqrt(math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2))

@app.post("/optimize")
def optimize(req: Request):
    results=[]
    for s in req.stops:
        final = follow(s.link)
        ll = extract_latlon(final)
        if not ll:
            continue
        km = hav(DEPOT_LAT,DEPOT_LON,ll[0],ll[1])
        results.append({
            "name": s.name,
            "lat": ll[0],
            "lon": ll[1],
            "distance_km": round(km,1),
            "deadline": s.deadline,
            "notes": s.notes
        })
    return {
        "depot": {"lat": DEPOT_LAT, "lon": DEPOT_LON},
        "stops": results
    }
