"""Prepare Mumbai planning areas and local OSM context from saved source data."""

import argparse
import json
from collections import Counter
from pathlib import Path

from shapely import force_2d, get_coordinates
from shapely.geometry import box, mapping, shape


HERE = Path(__file__).resolve().parent
REGISTRY = HERE / "areas.json"
WARDS = HERE / "bmc-wards.geojson"
EVIDENCE = HERE.parent / "evidence/hill-road"
PBF = HERE / "osm/Bombay.osm.pbf"
CONTEXT = HERE / "osm/context.geojson"
CONTEXT_SOURCE = "https://download.bbbike.org/osm/bbbike/Bombay/"
LON0, LAT0 = 72.8260536, 19.0546940
A, B = 0.11401, 0.99347
EXPECTED_WARDS = set("A B C D E F/N F/S G/N G/S H/E H/W K/E K/W L M/E M/W N P/N P/S R/N R/C R/S S T".split())
OSM_WINDOW = box(72.75, 18.87, 73.045, 19.33)


def game_to_lonlat(x, z):
    return [round(LON0 + (A * x - B * z) / 105220, 8), round(LAT0 + (-B * x - A * z) / 111320, 8)]


def game_bounds(geometry):
    longitudes, latitudes = get_coordinates(geometry).T
    easting = (longitudes - LON0) * 105220
    northing = (latitudes - LAT0) * 111320
    x = A * easting - B * northing
    z = -B * easting - A * northing
    return [round(float(value), 2) for value in (x.min(), z.min(), x.max(), z.max())]


def seed_registry():
    source = json.loads(WARDS.read_text(encoding="utf-8"))
    ward_shapes = {
        feature["properties"]["NAME2"].strip(): force_2d(shape(feature["geometry"]))
        for feature in source["features"]
    }
    if set(ward_shapes) != EXPECTED_WARDS or len(source["features"]) != len(EXPECTED_WARDS):
        raise ValueError("The source must contain exactly one feature for each of the 24 BMC administrative wards.")

    areas = []
    for code, geometry in sorted(ward_shapes.items()):
        if not geometry.is_valid or geometry.geom_type not in {"Polygon", "MultiPolygon"}:
            raise ValueError(f"Invalid ward polygon for {code}.")
        areas.append({
            "id": f"ward-{code.lower().replace('/', '-')}",
            "name": f"Ward {code}",
            "ward_code": code,
            "kind": "ward",
            "status": "TBD",
            "locked": True,
            "game_frame_bounds_xz": game_bounds(geometry),
            "lonlat_polygon": mapping(geometry),
            "evidence_path": None,
            "review_verdict": None,
            "date": "2026-11-28",
        })

    bounds = json.loads((EVIDENCE / "greybox-map/scene.json").read_text(encoding="utf-8"))["bounds_xz"]
    xmin, zmin, xmax, zmax = bounds
    footprint = [game_to_lonlat(x, z) for x, z in ((xmin, zmin), (xmax, zmin), (xmax, zmax), (xmin, zmax))]
    areas.append({
        "id": "ranwar-hill-road",
        "name": "Ranwar / Hill Road",
        "ward_code": "H/W",
        "kind": "area",
        "status": "v1",
        "locked": False,
        "game_frame_bounds_xz": bounds,
        "lonlat_polygon": {"type": "Polygon", "coordinates": [footprint + [footprint[0]]]},
        "evidence_path": "../evidence/hill-road/",
        "review_verdict": "PASS WITH DEFECTS",
        "date": "2026-11-28",
    })
    with REGISTRY.open("x", encoding="utf-8") as stream:
        json.dump({"status_unit": "BMC administrative ward", "areas": areas}, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(f"Seeded {len(areas)} entries in {REGISTRY.name}.")


def osm_features(source):
    import osmium

    factory = osmium.geom.GeoJSONFactory()
    features = []
    skipped = Counter()
    processor = osmium.FileProcessor(source).with_areas()
    base = processor.header.get("osmosis_replication_timestamp") or None
    for entity in processor:
        tags = entity.tags
        if entity.is_way() and (tags.get("railway") in {"subway", "light_rail", "monorail"}
                                or (tags.get("railway") == "rail" and tags.get("usage") in {"main", "branch"})):
            layer, create, identity, osm_type = "rail", factory.create_linestring, entity.id, "way"
        elif entity.is_area() and tags.get("natural") == "water" and tags.get("water") in {"lake", "reservoir"}:
            layer, create, identity = "water", factory.create_multipolygon, entity.orig_id()
            osm_type = "way" if entity.from_way() else "relation"
        elif entity.is_area() and tags.get("boundary") in {"national_park", "protected_area"}:
            layer, create, identity = "parks", factory.create_multipolygon, entity.orig_id()
            osm_type = "way" if entity.from_way() else "relation"
        elif entity.is_node() and tags.get("place") in {"suburb", "town"}:
            layer, create, identity, osm_type = "places", factory.create_point, entity.id, "node"
        else:
            continue
        try:
            geometry = shape(json.loads(create(entity))).intersection(OSM_WINDOW)
        except (osmium.InvalidLocationError, osmium.geom.GeometryError):
            skipped[layer] += 1
            continue
        if geometry.is_empty:
            continue
        features.append({
            "type": "Feature",
            "properties": {
                "layer": layer, "osm_type": osm_type, "osm_id": identity,
                "name": tags.get("name:en") or tags.get("name"),
            },
            "geometry": mapping(geometry),
        })
    return features, base, skipped


def extract_context(source):
    features, base, skipped = osm_features(source)
    features.sort(key=lambda item: tuple(item["properties"][key] for key in ("layer", "osm_type", "osm_id")))
    counts = Counter(feature["properties"]["layer"] for feature in features)
    if not all(counts[layer] for layer in ("rail", "water", "parks", "places")):
        raise ValueError(f"The PBF is missing one or more context layers: {dict(counts)}")
    receipt = {
        "provider": CONTEXT_SOURCE, "osm_base": base, "license": "ODbL-1.0",
        "counts": dict(counts), "unassembled_geometry": dict(skipped),
    }
    context = {"type": "FeatureCollection", "source": receipt, "features": features}
    pending = CONTEXT.with_suffix(".tmp")
    pending.write_text(json.dumps(context, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    pending.replace(CONTEXT)
    print(json.dumps(receipt, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--init-registry", action="store_true", help="Create the initial registry without overwriting it.")
    parser.add_argument("--pbf", type=Path, metavar="PATH", help=f"Extract context from a local PBF such as {PBF.name}.")
    args = parser.parse_args()
    if not args.init_registry and args.pbf is None:
        parser.error("Choose --init-registry, --pbf, or both.")
    if args.init_registry:
        seed_registry()
    if args.pbf is not None:
        extract_context(args.pbf)


if __name__ == "__main__":
    main()
