"""Read authored road surfaces and rebuild the surveyed Astro Turf."""

import json
from pathlib import Path
import re

import numpy as np


ASTRO_TURF = "V1_AstroTurf"
SYNTHETIC_TURF = "mat_L1_synthetic_turf"
SITE = Path(__file__).with_name("site_st_peters.json")
COORDINATE = re.compile(r"Vector2\((-?[\d.]+),\s*(-?[\d.]+)\)")
DISTRICT_STUB = re.compile(
    r'"name": "([^"]+)", "road": (\d+), "last": (true|false), "width": ([\d.]+),\s*"points": (\[[^\]]+\])'
)


def coordinates(source):
    return [tuple(map(float, pair)) for pair in COORDINATE.findall(source)]


def game_xz(lonlat):
    # Godot supplies a float32 Vector2 before transforming the axes.
    relative = np.asarray(lonlat, dtype=np.float32) - np.asarray(
        (72.8260536, 19.0546940), dtype=np.float32
    )
    east, north = relative * np.asarray((105220.0, 111320.0), dtype=np.float32)
    return np.array((0.11401 * east - 0.99347 * north, -0.99347 * east - 0.11401 * north))


def foundation_roads(game_source):
    """Read the gameplay carriageways and nominal widths in game coordinates."""
    routes = game_source.split("const ROAD_SOURCE: Array = [", 1)[1].split("\n]", 1)[0]
    paths = [[game_xz(point) for point in coordinates(line)] for line in routes.splitlines() if "Vector2" in line]
    width_source = next(line for line in game_source.splitlines() if line.startswith("const V1_ROAD_WIDTHS:"))
    widths = json.loads(width_source.split("=", 1)[1])
    if len(paths) != len(widths):
        raise ValueError("The four authored route paths have changed; review the keep-out design.")
    return paths, widths


def side_road_stubs(district_source, roads, *, include_chapel):
    records = district_source.split("const STUBS := [", 1)[1].split("\n]", 1)[0]
    for name, route, take_last, width, shape in DISTRICT_STUB.findall(records):
        if int(route) == 0 or (not include_chapel and name == "Chapel Road"):
            continue
        path = [roads[int(route)][-1 if take_last == "true" else 0]]
        path.extend(game_xz(point) for point in coordinates(shape))
        direction = path[-1] - path[-2]
        path.append(path[-1] + direction * (15.0 / np.linalg.norm(direction)))
        yield name, path, float(width)


def build_astro_turf(collection):
    import bpy

    turf = json.loads(SITE.read_text(encoding="utf-8"))["turf"]
    corners = turf["corners_xz"]
    if len(corners) != 4 or len({tuple(corner) for corner in corners}) != 4:
        raise ValueError("The surveyed Astro Turf needs four distinct corners")

    material = bpy.data.materials.get(SYNTHETIC_TURF)
    if material is None:
        raise ValueError("The reviewed Ranwar scene lacks its synthetic turf material")
    # Match the source surface and its 8 m repeat, which spans two rolls.
    height = turf["surface_y"]
    mesh = bpy.data.meshes.new(ASTRO_TURF)
    mesh.from_pydata([(x, -z, height) for x, z in corners], [], [(0, 1, 2, 3)])
    mesh.materials.append(material)
    uv = mesh.uv_layers.new(name="UVMap")
    center_x, center_z = turf["centre_xz"]
    right_x, right_z = turf["right_xz"]
    along_x, along_z = turf["axis_xz"]
    for loop in mesh.loops:
        x, z = corners[loop.vertex_index]
        dx, dz = x - center_x, z - center_z
        uv.data[loop.index].uv = ((dx * right_x + dz * right_z) / 8.0,
                                  (dx * along_x + dz * along_z) / 8.0)
    mesh.update()
    obj = bpy.data.objects.new(ASTRO_TURF, mesh)
    collection.objects.link(obj)
    return obj
