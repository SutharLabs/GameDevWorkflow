"""Render the local Greater Mumbai development map from the area status registry."""

import json
from collections import defaultdict
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patheffects
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, PathPatch, Rectangle
from matplotlib.path import Path as DrawPath
from shapely import force_2d, make_valid, orient_polygons, prepare
from shapely.geometry import LineString, box, shape
from shapely.ops import unary_union


HERE = Path(__file__).resolve().parent
PAPER, INK, MUTED = "#f9f8f4", "#203437", "#4d6365"
OCEAN, COAST = "#e4eef0", "#73939a"
DISTRICT, WARD, HATCH = "#445c61", "#7b8c8d", "#b7c2c0"
PARK, WATER = "#c7d5b9", "#a7c4cf"
RAIL = "#806e8b"
ROADS = {"secondary": ("#bd9b7e", 0.29), "primary": ("#b4815d", 0.46),
         "trunk": ("#a86745", 0.55), "motorway": ("#a86745", 0.55)}
STYLES = {"TBD": ("#e3e8e5", WARD), "in-progress": ("#e8c999", "#946a2d"), "v1": ("#ea684d", "#8d3427")}
CITY_VIEW = (72.767, 18.884, 72.999, 19.284)
BANDRA_VIEW = (72.804, 19.038, 72.861, 19.090)
LABEL_EFFECT = [patheffects.withStroke(linewidth=2.5, foreground=PAPER)]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def pieces(geometry, kinds):
    if geometry.is_empty:
        return
    if geometry.geom_type in kinds:
        yield geometry
    elif hasattr(geometry, "geoms"):
        for piece in geometry.geoms:
            yield from pieces(piece, kinds)


def load_registry():
    registry = read_json(HERE / "areas.json")["areas"]
    areas = []
    ids = set()
    for entry in registry:
        if entry["id"] in ids or entry["status"] not in STYLES or type(entry["locked"]) is not bool:
            raise ValueError(f"Invalid ID, status, or lock in {entry['id']}.")
        ids.add(entry["id"])
        geometry = force_2d(shape(entry["lonlat_polygon"]))
        if geometry.is_empty or not geometry.is_valid or geometry.geom_type not in {"Polygon", "MultiPolygon"}:
            raise ValueError(f"Invalid area geometry for {entry['id']}.")
        areas.append((entry, geometry))
    reference = next((geometry for entry, geometry in areas if entry["id"] == "ranwar-hill-road"), None)
    if reference is None:
        raise ValueError("The Bandra inset requires the Ranwar / Hill Road entry.")
    return areas, reference


def osm_lines(element):
    coords = [(node["lon"], node["lat"]) for node in element.get("geometry", ()) if node is not None]
    if len(coords) >= 2:
        yield LineString(coords)
    for member in element.get("members", ()):
        if member.get("role") in {"outer", "inner"}:
            yield from osm_lines(member)


def load_layers():
    layers = defaultdict(list)
    for name in ("coast", "roads", "districts"):
        for element in read_json(HERE / "osm" / f"{name}.json")["elements"]:
            key = element.get("tags", {}).get("highway") if name == "roads" else name
            layers[key].extend(osm_lines(element))

    for feature in read_json(HERE / "osm/context.geojson")["features"]:
        layers[feature["properties"]["layer"]].append(shape(feature["geometry"]))
    for key in ("coast", "districts", "rail", "parks", "water", *ROADS):
        if not layers[key]:
            raise ValueError(f"No source geometry for {key}.")
    return layers


def add_polygons(ax, geometry, **style):
    for polygon in pieces(orient_polygons(geometry), {"Polygon"}):
        paths = [DrawPath(list(ring.coords), closed=True) for ring in (polygon.exterior, *polygon.interiors)]
        ax.add_patch(PathPatch(DrawPath.make_compound_path(*paths), **style))


def draw_lines(ax, geometries, clip, **style):
    segments = []
    prepare(clip)
    for geometry in geometries:
        if clip.intersects(geometry):
            intersection = geometry if clip.covers(geometry) else geometry.intersection(clip)
            segments.extend(list(line.coords) for line in pieces(intersection, {"LineString"}))
    if segments:
        ax.add_collection(LineCollection(segments, capstyle="round", joinstyle="round", **style))


def draw_geography(ax, view, areas, layers):
    west, south, east, north = view
    ax.set(xlim=(west, east), ylim=(south, north), aspect=1.058, xticks=[], yticks=[], facecolor=OCEAN)
    for spine in ax.spines.values():
        spine.set(color="#9eafae", linewidth=0.65)

    viewport = box(*view)
    wards = [geometry for entry, geometry in areas if entry["kind"] == "ward"]
    city = unary_union(wards)
    corridor = viewport.intersection(city.buffer(0.0025))
    for entry, geometry in areas:
        if entry["kind"] != "ward" or not geometry.intersects(viewport):
            continue
        fill, edge = STYLES[entry["status"]]
        clipped = geometry.intersection(viewport)
        add_polygons(ax, clipped, facecolor=fill, edgecolor="none", zorder=1)
        if entry["locked"]:
            add_polygons(ax, clipped, facecolor="none", edgecolor=HATCH, hatch="///", linewidth=0, zorder=3.5)
        draw_lines(ax, [geometry.boundary], viewport, colors=edge, linewidths=0.65, zorder=8)

    for layer, color in (("parks", PARK), ("water", WATER)):
        for geometry in layers[layer]:
            if geometry.intersects(viewport):
                clipped = make_valid(geometry).intersection(viewport)
                add_polygons(ax, clipped, facecolor=color, edgecolor="none", alpha=0.9, zorder=3)

    draw_lines(ax, layers["coast"], viewport, colors=COAST, linewidths=0.65, zorder=4)
    for road, (color, width) in ROADS.items():
        draw_lines(ax, layers[road], corridor, colors=color, linewidths=width, alpha=0.85, zorder=5)
    draw_lines(ax, layers["rail"], corridor, colors=RAIL, linewidths=0.64, linestyles=(0, (2.2, 1.7)), zorder=7)
    draw_lines(ax, layers["districts"], viewport, colors=DISTRICT, linewidths=0.65,
               linestyles=(0, (4, 2.5)), alpha=0.78, zorder=9)

    for entry, geometry in areas:
        if entry["kind"] == "ward" or not geometry.intersects(viewport):
            continue
        fill, edge = STYLES[entry["status"]]
        add_polygons(ax, geometry.intersection(viewport), facecolor=fill, edgecolor=edge,
                     hatch="///" if entry["locked"] else None, linewidth=1.0, zorder=12)


def label_wards(ax, areas, view, overview):
    viewport = box(*view)
    for entry, geometry in areas:
        if entry["kind"] != "ward" or not geometry.intersects(viewport):
            continue
        clipped = geometry.intersection(viewport)
        if clipped.area < 0.00004:
            continue
        if not overview and entry["ward_code"] not in {"H/W", "H/E", "G/N", "K/W"}:
            continue
        primary = max(pieces(clipped, {"Polygon"}), key=lambda polygon: polygon.area)
        point = primary.representative_point()
        if not overview and entry["ward_code"] == "H/W":
            point = primary.intersection(box(72.814, 19.067, 72.842, 19.083)).representative_point()
            if point.is_empty:
                point = primary.representative_point()
        status = "LOCKED" if entry["locked"] else entry["status"]
        style = {"ha": "center", "va": "center", "path_effects": LABEL_EFFECT, "zorder": 14}
        horizontal_offset = {"B": 3.5, "C": -2.0}.get(entry["ward_code"], 0) if overview else 0
        ax.annotate(entry["ward_code"], (point.x, point.y), xytext=(horizontal_offset, 2.2), textcoords="offset points",
                    color=INK, weight="bold", fontsize=7.8, **style)
        ax.annotate(status, (point.x, point.y), xytext=(horizontal_offset, -5.0), textcoords="offset points",
                    color=MUTED, fontsize=5.2, **style)


def compass_and_scale(ax, view, kilometres, compass_ratio_x=0.08, scale_ratio_y=0.065):
    west, south, east, north = view
    compass_x = west + (east - west) * compass_ratio_x
    compass_y = north - (north - south) * 0.09
    ax.annotate("N", (compass_x, compass_y), (compass_x, compass_y - (north - south) * 0.048),
                arrowprops={"arrowstyle": "-|>", "color": INK, "lw": 0.9, "shrinkA": 1, "shrinkB": 0},
                ha="center", va="top", color=INK, weight="bold", fontsize=7.4, zorder=17)
    x = west + (east - west) * 0.075
    y = south + (north - south) * scale_ratio_y
    dx = kilometres / 105.22
    ax.plot([x, x + dx], [y, y], color=MUTED, lw=1.0, marker="|", markersize=4.0, zorder=17)
    ax.annotate(f"{kilometres:g} km" if kilometres >= 1 else f"{kilometres * 1000:g} m",
                (x + dx / 2, y), xytext=(0, 4), textcoords="offset points", ha="center", fontsize=7, color=MUTED)


def label_ranwar(ax, view, reference, overview):
    point = reference.centroid
    if overview:
        ax.plot(point.x, point.y, "o", ms=4.5, color=STYLES["v1"][0], markeredgecolor=PAPER,
                markeredgewidth=0.75, zorder=18)
        position = (view[0] + 0.009, point.y + 0.013)
        label = "v1 Ranwar /\nHill Road"
    else:
        position = (view[0] + 0.004, view[1] + 0.0057)
        label = "v1 Ranwar / Hill Road"
    ax.annotate(label, (point.x, point.y), position, ha="left", va="bottom", fontsize=8.8,
                weight="bold", color=STYLES["v1"][1], path_effects=LABEL_EFFECT, zorder=20,
                arrowprops={"arrowstyle": "-", "color": STYLES["v1"][1], "lw": 0.85})


def add_legend(fig, areas):
    legend_colors = [
        Patch(facecolor=STYLES["v1"][0], edgecolor=STYLES["v1"][1], label="v1 preview footprint"),
        Patch(facecolor=STYLES["TBD"][0], edgecolor=WARD, hatch="///", label="TBD / locked ward"),
        Line2D([0], [0], color=DISTRICT, linestyle="--", lw=0.85, label="District boundary"),
        Line2D([0], [0], color=ROADS["trunk"][0], lw=1.0, label="Major roads"),
        Line2D([0], [0], color=RAIL, linestyle="--", lw=0.95, label="Rail and metro"),
        Line2D([0], [0], color=COAST, lw=1.0, label="Coastline"),
        Patch(facecolor=PARK, label="Protected area"),
        Patch(facecolor=WATER, label="Lakes and reservoirs"),
    ]
    if any(entry["status"] == "in-progress" for entry, _ in areas):
        fill, edge = STYLES["in-progress"]
        legend_colors.insert(2, Patch(facecolor=fill, edgecolor=edge, label="In progress"))
    fig.legend(handles=legend_colors, loc="upper left", bbox_to_anchor=(0.562, 0.326), ncol=2,
               frameon=False, fontsize=9, labelcolor=INK, handlelength=2.35, handleheight=0.85,
               columnspacing=1.5, labelspacing=1.05, borderaxespad=0)


def render():
    areas, reference = load_registry()
    layers = load_layers()
    updated = max(date.fromisoformat(entry["date"]) for entry, _ in areas)
    updated_label = f"{updated.day} {updated:%B %Y}"
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none",
                         "svg.hashsalt": "mumbai-development-map", "hatch.linewidth": 0.55})
    fig = plt.figure(figsize=(11.8, 9.2), facecolor=PAPER)
    city = fig.add_axes((0.052, 0.100, 0.469, 0.773))
    bandra = fig.add_axes((0.562, 0.413, 0.388, 0.430))
    bandra.set_anchor("W")

    draw_geography(city, CITY_VIEW, areas, layers)
    label_wards(city, areas, CITY_VIEW, overview=True)
    x0, y0, x1, y1 = BANDRA_VIEW
    city.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor="none", edgecolor=STYLES["v1"][1],
                             linestyle=(0, (3, 2.5)), linewidth=0.75, alpha=0.8, zorder=13))
    label_ranwar(city, CITY_VIEW, reference, overview=True)
    city.text(72.970, 19.175, "Mumbai\nSuburban\nDistrict", ha="center", color=MUTED, fontsize=7.4,
              va="center", path_effects=LABEL_EFFECT, zorder=16)
    city.text(72.920, 18.943, "Mumbai City\nDistrict", ha="center", color=MUTED, fontsize=7.4,
              va="center", path_effects=LABEL_EFFECT, zorder=16)
    city.text(72.790, 19.095, "Arabian Sea", color=COAST, fontsize=8.3, fontstyle="italic", zorder=16)
    compass_and_scale(city, CITY_VIEW, 5, compass_ratio_x=0.94, scale_ratio_y=0.02)

    draw_geography(bandra, BANDRA_VIEW, areas, layers)
    label_wards(bandra, areas, BANDRA_VIEW, overview=False)
    label_ranwar(bandra, BANDRA_VIEW, reference, overview=False)
    compass_and_scale(bandra, BANDRA_VIEW, 0.5)

    fig.text(0.052, 0.967, "Mumbai development map", color=INK, fontsize=27, weight="bold", va="top")
    fig.text(0.054, 0.908, f"Greater Mumbai  /  Area status  /  {updated_label}", color=MUTED, fontsize=10.5)
    fig.text(0.562, 0.856, "Bandra West", color=INK, fontsize=16, weight="bold")
    fig.text(0.562, 0.389, "The v1 footprint covers part of H/West ward.\nThe rest of the ward remains TBD and locked.",
             color=MUTED, fontsize=10.3, linespacing=1.4, va="top")
    add_legend(fig, areas)
    fig.text(0.562, 0.141, "v1 denotes the area preview.\nThe greybox lock remains unsigned.",
             color=MUTED, fontsize=9.3, linespacing=1.4)
    fig.text(0.053, 0.061, "© OpenStreetMap contributors, ODbL  ·  openstreetmap.org/copyright", color=MUTED, fontsize=8)
    fig.text(0.053, 0.041, "Ward boundaries from BMC / OpenCity via Bharatlas (CC0-1.0)", color=MUTED, fontsize=8)

    png = HERE / "mumbai-development-map.png"
    svg = HERE / "mumbai-development-map.svg"
    fig.savefig(png, dpi=220)
    fig.savefig(svg, metadata={"Date": None, "Title": "Mumbai development map"})
    plt.close(fig)
    print(f"Rendered {png.name} and {svg.name} from {len(areas)} registry entries.")


if __name__ == "__main__":
    render()
