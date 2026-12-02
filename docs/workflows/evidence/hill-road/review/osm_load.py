"""Shared OSM loader for the Hill Road QA review (projection identical to phase1_world.gd)."""
import xml.etree.ElementTree as ET

OSM = r"C:\Suresh\Software\Aamchi-Mumbai-Game\assets\maps\reference\bandra-ranwar-modern-osm-2026-11-20\bandra-ranwar-modern.osm"
FRAME_X = (-50.0, 100.0)
FRAME_Z = (-383.33, -116.67)


def project(lon, lat):
    e = (lon - 72.8260536) * 105220
    n = (lat - 19.0546940) * 111320
    return (e * 0.11401 - n * 0.99347, -(e * 0.99347 + n * 0.11401))


def load():
    root = ET.parse(OSM).getroot()
    nodes = {}
    for nd in root.iter("node"):
        nodes[int(nd.get("id"))] = project(float(nd.get("lon")), float(nd.get("lat")))
    ways = {}
    for w in root.iter("way"):
        tags = {t.get("k"): t.get("v") for t in w.iter("tag")}
        refs = [int(r.get("ref")) for r in w.iter("nd")]
        ways[int(w.get("id"))] = {"tags": tags, "refs": refs, "pts": [nodes[r] for r in refs if r in nodes]}
    rels = {}
    for r in root.iter("relation"):
        tags = {t.get("k"): t.get("v") for t in r.iter("tag")}
        members = [(m.get("type"), int(m.get("ref")), m.get("role")) for m in r.iter("member")]
        rels[int(r.get("id"))] = {"tags": tags, "members": members}
    return nodes, ways, rels


def in_frame(pts, margin=0.0):
    return any(FRAME_X[0] - margin <= x <= FRAME_X[1] + margin and FRAME_Z[0] - margin <= z <= FRAME_Z[1] + margin
               for x, z in pts)
