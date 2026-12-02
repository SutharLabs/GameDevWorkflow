"""Fetch the whole-city OSM layers for the Mumbai development map (ODbL, see CITY_MAP.md).

Writes osm/<layer>.json (raw Overpass JSON with geometry) and osm/FETCHED.json (date, query, counts).
Rerun to refresh one layer: python fetch_city.py wards roads
"""
import json, os, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "osm")
ENDPOINTS = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter",
             "https://overpass.kumi.systems/api/interpreter"]
BBOX = "18.87,72.76,19.33,73.00"           # south, west, north, east around Greater Mumbai
CITY = "rel(7964376);rel(7964375);"         # Mumbai City District, Mumbai Suburban District
LAYERS = {
    "districts": f"[out:json][timeout:180];({CITY});out geom;",
    "zones": "[out:json][timeout:180];rel[boundary=administrative][admin_level=9][name~\"^Mumbai Zone\"]" f"({BBOX});out geom;",
    "wards": f"[out:json][timeout:240];({CITY})->.c;.c map_to_area->.a;"
             "rel(area.a)[boundary=administrative][admin_level~\"^(10|11)$\"];out geom;",
    "coast": f"[out:json][timeout:240];way[natural=coastline]({BBOX});out geom;",
    "roads": f"[out:json][timeout:300];way[highway~\"^(motorway|trunk|primary|secondary)$\"]({BBOX});out geom;",
    "rail": f"[out:json][timeout:240];(way[railway=rail][usage~\"^(main|branch)$\"]({BBOX});"
            f"way[railway~\"^(subway|light_rail|monorail)$\"]({BBOX}););out geom;",
    "water": f"[out:json][timeout:240];(way[natural=water][water~\"^(lake|reservoir)$\"]({BBOX});"
             f"rel[natural=water][water~\"^(lake|reservoir)$\"]({BBOX}););out geom;",
    "parks": f"[out:json][timeout:240];(rel[boundary~\"^(national_park|protected_area)$\"]({BBOX});"
             f"way[boundary~\"^(national_park|protected_area)$\"]({BBOX}););out geom;",
    "places": f"[out:json][timeout:120];node[place~\"^(suburb|town)$\"]({BBOX});out;",
}


def fetch(query, tries=6):
    last = None
    for i in range(tries):
        ep = ENDPOINTS[i % len(ENDPOINTS)]
        try:
            req = urllib.request.Request(ep, data=urllib.parse.urlencode({"data": query}).encode(),
                                         headers={"User-Agent": "aamchi-mumbai-game-citymap/1.0"})
            with urllib.request.urlopen(req, timeout=320) as r:
                return json.load(r), ep
        except Exception as ex:          # 429/502/504 and timeouts are routine on public Overpass
            last = ex
            print(f"  {ep}: {ex}; retry in {15 * (i + 1)} s", flush=True)
            time.sleep(15 * (i + 1))
    raise RuntimeError(f"Overpass failed: {last}")


def main():
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[1:] or list(LAYERS)
    meta_path = os.path.join(OUT, "FETCHED.json")
    meta = json.load(open(meta_path, encoding="utf-8")) if os.path.exists(meta_path) else {}
    for name in names:
        print(f"fetch {name}", flush=True)
        data, ep = fetch(LAYERS[name])
        with open(os.path.join(OUT, f"{name}.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        meta[name] = {"elements": len(data.get("elements", [])), "endpoint": ep, "query": LAYERS[name],
                      "osm_base": data.get("osm3s", {}).get("timestamp_osm_base"),
                      "fetched_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        print(f"  {meta[name]['elements']} elements, base {meta[name]['osm_base']}", flush=True)
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
