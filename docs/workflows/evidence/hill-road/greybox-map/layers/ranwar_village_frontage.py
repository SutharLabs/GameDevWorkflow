"""Veronica's at the former Jude Bakery, facing the Waroda Road junction.

Rolling Wheels TV's straight-on view and the operator's storefront show the
short gabled end, left shop glass, inset red bay and right shutter. The painted
graphics use original authored geometry.
"""

from math import cos, pi, sin

import bpy
import numpy as np
from mathutils import Matrix

from L2_facades import Bucket, M
from hill113_frontage import wall_frame


WAY_ID = 1019698315
WAY_IDS = frozenset({WAY_ID})
FOOTPRINT = ((69.42, -74.08), (83.42, -72.65), (82.75, -66.06), (68.46, -67.24))
EAVE = 5.17
RIDGE = 6.06
MATERIALS = {
    "lime": ((0.79, 0.754, 0.65), 0.92),
    "plinth": ((0.49, 0.46, 0.36), 0.91),
    "wood": ((0.36, 0.25, 0.19), 0.79),
    "glass": ((0.32, 0.39, 0.35), 0.40),
    "dark": ((0.17, 0.178, 0.166), 0.78),
    "mint": ((0.54, 0.69, 0.57), 0.86),
    "yellow": ((0.87, 0.62, 0.20), 0.85),
    "orange": ((0.84, 0.372, 0.17), 0.85),
    "red": ((0.76, 0.244, 0.229), 0.85),
    "blue": ((0.25, 0.38, 0.63), 0.87),
    "pink": ((0.86, 0.54, 0.61), 0.88),
    "ivory": ((0.94, 0.876, 0.701), 0.84),
    "gable": ((0.29, 0.135, 0.112), 0.94),
    "roof": ((0.50, 0.53, 0.50), 0.88),
}


def facade_mask(vertices_xz, heights):
    """Remove only the generic frontage detail on the replaced OSM shell."""
    center = vertices_xz.mean(axis=1)
    outline = np.asarray(FOOTPRINT)
    selected = np.flatnonzero(
        np.all((center >= outline.min(axis=0) - 1.0) & (center <= outline.max(axis=0) + 1.0), axis=1)
        & (heights.min(axis=1) <= 7.1)
    )
    result = np.zeros(len(center), dtype=bool)
    for i, (a, b) in enumerate(zip(FOOTPRINT, (*FOOTPRINT[1:], FOOTPRINT[0]))):
        frame, length = wall_frame(a, b)
        relative = center[selected] - a
        along, depth = relative @ frame.t, relative @ frame.n
        # This rear wall is close to the next OSM house, so limit its mask.
        forward_limit = 0.23 if i == 2 else 0.87
        result[selected[(along >= -0.045) & (along <= length + 0.045)
                        & (depth >= -0.11) & (depth <= forward_limit)]] = True
    return result


def letters(frame, collection, label, material, at, size, limit):
    curve = bpy.data.curves.new("Jude Bakery sign lettering", type="FONT")
    curve.body = label
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size
    helper = bpy.data.objects.new("Jude Bakery temporary lettering", curve)
    collection.objects.link(helper)
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(helper.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(helper, do_unlink=True)
    bpy.data.curves.remove(curve)
    mesh.materials.append(material)
    obj = bpy.data.objects.new("V1_JudeBakery_" + label.replace(" ", "_"), mesh)
    collection.objects.link(obj)
    width = max(v.co.x for v in mesh.vertices) - min(v.co.x for v in mesh.vertices)
    scale = min(1.0, limit / width)
    direction = 1 if frame.tb[1] * frame.nb[0] >= frame.tb[0] * frame.nb[1] else -1
    x, y, z = frame.p(*at)
    obj.matrix_world = Matrix(((direction * frame.tb[0] * scale, 0, frame.nb[0], x),
                               (direction * frame.tb[1] * scale, 0, frame.nb[1], y),
                               (0, scale, 0, z),
                               (0, 0, 0, 1)))
    return obj


def window(frame, mats, left, right, low, high):
    frame.quad(mats["dark"], left - 0.05, right + 0.05, low - 0.05, high + 0.06, 0.037)
    frame.quad(mats["glass"], left, right, low, high, 0.097)
    center = (left + right) * 0.5
    for pole in (left, center, right):
        frame.box(mats["wood"], pole - 0.036, pole + 0.036, low, high, 0.045, 0.13)
    frame.box(mats["wood"], left - 0.08, right + 0.08, low - 0.09, low + 0.027, 0.02, 0.166)
    frame.box(mats["ivory"], left - 0.12, right + 0.12, high + 0.01, high + 0.10, 0.024, 0.182)


def shopfront(frame, width, mats, collection):
    frame.box(mats["yellow"], 0.13, width - 0.11, 0.07, 2.61, 0.018, 0.067, "FLRT")
    frame.quad(mats["red"], 2.42, 3.64, 0.14, 2.54, 0.091)
    frame.quad(mats["blue"], 0.24, 2.32, 0.13, 2.51, 0.098)
    for index in range(42):
        height = 0.16 + index * 0.055
        frame.box(mats["dark"], 0.27, 2.30, height, height + 0.013, 0.095, 0.112, "FT")
    for a, b in ((3.78, 4.92), (4.99, width - 0.22)):
        frame.box(mats["dark"], a - 0.035, b + 0.035, 0.12, 2.52, 0.056, 0.087)
        frame.quad(mats["glass"], a, b, 0.22, 2.43, 0.095)
        for y in (0.21, 2.39):
            frame.box(mats["mint"], a, b, y, y + 0.045, 0.063, 0.122)
    frame.box(mats["ivory"], 4.72, 4.756, 0.96, 1.27, 0.096, 0.15)
    frame.box(mats["yellow"], 0.07, width - 0.06, 2.58, 2.75, 0.025, 0.175)
    return [letters(frame, collection, label, mats[ink].mat, at, size, limit)
            for label, ink, at, size, limit in (
                ("OPEN FOR ALL", "ivory", (5.86, 1.76, 0.131), 0.19, 1.32),
                ("VERONICA'S", "ivory", (3.03, 2.04, 0.108), 0.15, 1.09),
                ("COFFEE", "yellow", (1.31, 1.25, 0.131), 0.47, 1.78),
            )]


def painted_facade(frame, width, mats, collection):
    # Original sign painting uses the same vivid street-art cues without reproducing the wall artwork.
    left, right = 0.13, width - 0.14
    span = right - left
    assignments = (
        (0.00, 0.31, 3.15, 5.09, "yellow", "red", "BAKES", 0.55),
        (0.32, 0.67, 3.15, 5.09, "mint", "dark", "RANWAR", 0.48),
        (0.68, 1.00, 3.15, 5.09, "blue", "ivory", "BREAD", 0.57),
        (0.00, 0.49, 2.79, 3.10, "red", "ivory", "FRESH FROM JUDE", 0.16),
        (0.50, 1.00, 2.79, 3.10, "orange", "dark", "VERONICA STREET", 0.16),
    )
    result = []
    for start, end, low, high, backing, ink, title, size in assignments:
        a, b = left + start * span, left + end * span
        frame.quad(mats[backing], a, b, low, high, 0.052)
        result.append(letters(frame, collection, title, mats[ink].mat, ((a + b) * 0.5, (low + high) * 0.5, 0.079),
                              size, b - a - 0.26))
    for origin, paint in ((left + 0.25, "pink"), (right - 0.48, "orange")):
        for offset in range(4):
            x = origin + offset * 0.070
            y = 4.92 - offset * 0.032
            mats[paint].face([frame.p(x, y, 0.071), frame.p(x + 0.037, y + 0.007, 0.071),
                              frame.p(x + 0.06, y - 0.062, 0.071), frame.p(x + 0.020, y - 0.075, 0.071)], frame.nb)
    return result


def gabled_roof(collection, perimeter, mats):
    front, front_width = perimeter[3]
    rear, rear_width = perimeter[1]
    spans = []
    for frame, width, overhang in ((front, front_width, 0.32), (rear, rear_width, 0.20)):
        peak = width * 0.5
        mats["gable"].face([frame.p(0.0, EAVE, 0.006), frame.p(width, EAVE, 0.006),
                            frame.p(peak, RIDGE, 0.006)], frame.nb)
        spans.append([frame.p(-0.14, EAVE - 0.033, overhang), frame.p(peak, RIDGE + 0.095, overhang),
                      frame.p(width + 0.14, EAVE - 0.033, overhang)])
    left, right = spans
    for i in range(2):
        mats["roof"].face([left[i], left[i + 1], right[1 - i], right[2 - i]], (0, 0, 1))
    for portion in (0.12, 0.49, 0.88):
        at, height, radius = front_width * portion, EAVE - 0.02, 0.16
        rings = [[front.p(at + radius * cos(i * pi / 6), height + radius * sin(i * pi / 6), depth)
                  for i in range(12)] for depth in (0.046, 0.22)]
        for i in range(12):
            j = (i + 1) % 12
            normal = (front.tb[0] * cos((i + 0.5) * pi / 6), front.tb[1] * cos((i + 0.5) * pi / 6),
                      sin((i + 0.5) * pi / 6))
            mats["roof"].face([rings[0][i], rings[0][j], rings[1][j], rings[1][i]], normal)
        mats["dark"].face(rings[1], front.nb)
    return letters(front, collection, "JUDE BAKERY", mats["yellow"].mat,
                   (front_width * 0.5, EAVE + 0.30, 0.029), 0.31, front_width * 0.56)


def build(collection):
    mats = {part: Bucket(f"JudeBakery_{part}", M(f"jude_bakery_{part}", *finish))
            for part, finish in MATERIALS.items()}
    perimeter = [wall_frame(a, b) for a, b in zip(FOOTPRINT, (*FOOTPRINT[1:], FOOTPRINT[0]))]
    front, width = perimeter[3]
    objects = []
    for i, (frame, length) in enumerate(perimeter):
        wall = mats["lime"]
        frame.quad(wall, 0, length, 0.01, EAVE, 0.0)
        frame.box(mats["plinth"], 0.03, length - 0.03, 0.01, 0.36, -0.045, 0.071)
        if i in (0, 2):
            frame.box(mats["roof"], 0.03, length - 0.03, EAVE - 0.04, EAVE + 0.06, 0.007, 0.135, "FLRTB")
        if i == 0:
            for at in (2.74, 5.14, 7.54, 9.94, 12.34):
                window(frame, mats, at - 0.55, at + 0.55, 0.68, 2.75)
                window(frame, mats, at - 0.59, at + 0.59, 3.38, 4.71)
            for at in (0.16, 2.39, 4.51, 6.61, 8.98, 11.33, 13.72):
                frame.box(mats["wood"], at - 0.062, at + 0.062, 0.32, 5.04, 0.022, 0.102)
        elif i == 1:
            window(frame, mats, 0.88, 2.21, 0.95, 2.49)
    objects.append(gabled_roof(collection, perimeter, mats))
    objects.extend(shopfront(front, width, mats, collection))
    objects.extend(painted_facade(front, width, mats, collection))
    for part, bucket in mats.items():
        obj = bucket.build(collection)
        if obj is not None:
            obj.name = f"V1_JudeBakery_{part}"
            if part == "lime":
                obj["osm_way"] = WAY_ID
            objects.append(obj)
    return objects
