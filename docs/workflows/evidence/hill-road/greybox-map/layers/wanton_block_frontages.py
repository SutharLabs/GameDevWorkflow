"""Hill Road storefronts and Ferns Mansion, interpreted from the supplied street views."""

import math

import bpy
from mathutils import Vector

from bandra_studio import write_sign
from L2_facades import Bucket, Frame, M
from L3_props import materials as plant_materials
from ranwar_v1_trees import plant_tree


FERNS_WAY = 255362057
FERNS_FOOTPRINT = ((-19.80, 40.66), (-26.34, 61.76), (-72.79, 47.40), (-66.27, 26.30))
STOREFRONTS = ((6.84, 11.01), (11.20, 15.75), (15.94, 22.54))
STOREFRONT_OPENING_HEIGHT = 2.73

PALETTE = {
    "peach": ((0.515, 0.335, 0.234), 0.92),
    "mortar": ((0.582, 0.481, 0.346), 0.94),
    "lime": ((0.765, 0.733, 0.615), 0.84),
    "stone": ((0.312, 0.291, 0.246), 0.92),
    "tile": ((0.288, 0.132, 0.076), 0.94),
    "tile_light": ((0.375, 0.181, 0.104), 0.92),
    "green": ((0.118, 0.199, 0.137), 0.75),
    "wood": ((0.245, 0.155, 0.105), 0.84),
    "iron": ((0.078, 0.073, 0.067), 0.67, 0.35),
    "black": ((0.038, 0.031, 0.024), 0.84),
    "steel": ((0.387, 0.409, 0.395), 0.58, 0.37),
    "glass": ((0.105, 0.181, 0.160), 0.34, 0.21),
    "frost": ((0.203, 0.367, 0.378), 0.46, 0.11),
    "rust": ((0.596, 0.175, 0.080), 0.75),
    "yellow": ((0.90, 0.595, 0.085), 0.78),
    "warm_white": ((0.905, 0.835, 0.66), 0.84),
    "rose": ((0.714, 0.437, 0.479), 0.83),
}
SURFACE = {
    "peach": {"tex": "weathered_paint.jpg", "normal": "weathered_paint_normal.png", "normal_strength": 0.42},
    "mortar": {"tex": "weathered_paint.jpg", "normal": "weathered_paint_normal.png", "normal_strength": 0.36},
    "lime": {"tex": "weathered_paint.jpg", "normal": "plaster_normal.png", "normal_strength": 0.22},
    "wood": {"tex": "timber.jpg"},
}


def facade_edge(start, end):
    length = math.dist(start, end)
    tangent = tuple((b - a) / length for a, b in zip(start, end))
    return Frame(start, tangent, (tangent[1], -tangent[0])), length


def finish(collection, title, buckets, collision, way=None):
    objects = []
    for part, bucket in buckets.items():
        obj = bucket.build(collection)
        if obj is not None:
            obj.name = f"V1_{title}_{part}"
            if part in collision:
                if way is None:
                    obj["ranwar_square_collision"] = True
                else:
                    obj["osm_way"] = way
            objects.append(obj)
    return objects


def materials(title):
    return {part: Bucket(f"{title}_{part}", M(f"hill_front_{part}", *pbr, **SURFACE.get(part, {})), uv=2.15)
            for part, pbr in PALETTE.items()}


def beam(bucket, start, end, radius, sides=6):
    """Join arbitrary local points with a round metal tube."""
    start, end = Vector(start), Vector(end)
    direction = (end - start).normalized()
    axis = direction.orthogonal().normalized()
    normal = direction.cross(axis)
    offsets = [radius * (math.cos(angle) * axis + math.sin(angle) * normal)
               for angle in (math.tau * index / sides for index in range(sides))]
    for index, first in enumerate(offsets):
        second = offsets[(index + 1) % sides]
        bucket.face([tuple(p) for p in (start + first, start + second, end + second, end + first)],
                    tuple((first + second).normalized()))


def globe(frame, bucket, a, top, depth, radius):
    profile = ((-1.0, 0.025), (-0.73, 0.683), (-0.37, 0.929), (0.1, 0.995),
               (0.52, 0.854), (0.84, 0.543), (1.0, 0.025))
    sides = 9
    rows = [[frame.p(a + r * radius * math.cos(theta), top + y * radius,
                     depth + r * radius * math.sin(theta))
             for theta in (math.tau * i / sides for i in range(sides))] for y, r in profile]
    for ring, next_ring in zip(rows, rows[1:]):
        for index in range(sides):
            other = (index + 1) % sides
            radial = Vector(ring[index]) - Vector(frame.p(a, top, depth))
            bucket.face([ring[index], ring[other], next_ring[other], next_ring[index]], tuple(radial))


def arch_profile(at, width, level):
    radius = width / 2
    return [(at + math.cos(t) * radius, level + math.sin(t) * radius)
            for t in (math.pi * i / 12 for i in range(13))]


def window(frame, buckets, center, width, bottom, shoulder, depth, arched=False, shutter=False):
    left, right = center - width / 2, center + width / 2
    arc = arch_profile(center, width, shoulder) if arched else [(right, shoulder), (left, shoulder)]
    inner = [(left, bottom), (right, bottom), *arc]
    trim, glass = buckets["lime"], buckets["glass"]
    frame.prism(glass, inner, depth - 0.021, depth + 0.008)
    frame.box(trim, left - 0.07, right + 0.07, bottom - 0.065, bottom + 0.012, depth - 0.014, depth + 0.128)
    for side in (left, right):
        frame.box(trim, side - 0.037, side + 0.037, bottom + 0.008, shoulder, depth - 0.015, depth + 0.082)
    for a, b in zip(arc, arc[1:]):
        start, stop = frame.p(*a, depth + 0.055), frame.p(*b, depth + 0.055)
        beam(trim, start, stop, 0.049)
    for side in (left + width / 3, right - width / 3):
        frame.box(buckets["wood"], side - 0.018, side + 0.018, bottom + 0.025, shoulder, depth + 0.011, depth + 0.045)
    frame.box(buckets["wood"], left, right, shoulder - 0.037, shoulder + 0.01, depth + 0.012, depth + 0.051)
    if shutter:
        frame.box(buckets["green"], left - 0.19, left - 0.042, bottom, shoulder, depth + 0.043, depth + 0.143)
        for row in range(1, 7):
            at = bottom + (shoulder - bottom) * row / 7
            frame.box(buckets["wood"], left - 0.185, left - 0.038, at - 0.018, at + 0.018,
                      depth + 0.137, depth + 0.154, faces="FT")


def shop_room(frame, buckets, left, right, fascia, depth):
    floor, ceiling = 0.145, STOREFRONT_OPENING_HEIGHT
    for a0, a1 in ((left - 0.075, left + 0.08), (right - 0.08, right + 0.075)):
        frame.box(buckets["stone"], a0, a1, floor, ceiling, -depth, 0.057, faces="FLRTBK")
    frame.box(buckets["stone"], left, right, 0.006, floor, -depth, 0.023, faces="FLRTBK")
    frame.box(buckets["stone"], left, right, floor, ceiling, -depth - 0.10, -depth, faces="FLRTBK")
    frame.box(buckets["mortar"], left, right, ceiling - 0.025, ceiling, -depth, 0.03, faces="BF")
    frame.box(fascia, left - 0.044, right + 0.044, 2.34, 2.94, 0.067, 0.19, faces="FLRTBK")


def pocket_planter(frame, buckets, a, depth):
    frame.box(buckets["tile_light"], a - 0.23, a + 0.23, 0.145, 0.433, depth - 0.205, depth + 0.205,
              faces="FLRTBK")
    for i in range(8):
        theta = math.tau * i / 8
        t, d = math.cos(theta), math.sin(theta)
        buckets["green"].face([frame.p(a, 0.405, depth), frame.p(a + 0.25 * t + 0.06 * d, 0.64, depth + 0.27 * d),
                               frame.p(a + 0.45 * t, 0.76 + 0.13 * (i % 3), depth + 0.44 * d),
                               frame.p(a + 0.25 * t - 0.06 * d, 0.65, depth + 0.27 * d)], (0.0, 0.0, 1.0))


def shop_row(collection, frame, way):
    buckets = materials("Hill113_Shops")
    white, black, yellow, rust = (buckets[p] for p in ("warm_white", "black", "yellow", "rust"))
    fries, clothing, salon = STOREFRONTS
    for (left, right), fascia, depth in zip(STOREFRONTS, (yellow, black, buckets["wood"]), (3.1, 2.5, 2.85)):
        shop_room(frame, buckets, left, right, fascia, depth)

    left, right = fries
    width = right - left
    write_sign(frame, rust, "FRYS", left + 0.66 * width, 2.52, 0.202, 1.28, 0.32)
    write_sign(frame, white, "FRIES", left + 0.31 * width, 2.49, 0.202, 1.20, 0.29)
    frame.box(buckets["wood"], left + 0.34, right - 0.19, 0.15, 0.98, -2.45, -1.68, faces="FLRTBK")
    frame.box(buckets["steel"], left + 0.30, right - 0.17, 0.98, 1.03, -2.48, -1.64, faces="FLRTBK")
    frame.box(buckets["glass"], left + 1.78, right - 0.19, 1.04, 1.27, -2.40, -1.69, faces="FLRTBK")
    for row in (1.42, 1.69, 1.96):
        frame.box(yellow, left + 0.29, right - 0.31, row, row + 0.062, -2.57, -2.48)
    for a in (left + 0.14, right - 0.16):
        frame.box(rust, a - 0.054, a + 0.054, 0.14, 2.30, -0.17, 0.017)
    pocket_planter(frame, buckets, right - 0.24, 0.56)

    left, right = clothing
    write_sign(frame, white, "KACHINS CLOTHING", (left + right) / 2, 2.54, 0.201, 2.95, 0.27)
    for step in range(9):
        y = 1.785 + step * 0.063
        frame.box(buckets["steel"], left + 0.09, right - 0.09, y, y + 0.063, -0.042, -0.009)
        frame.box(buckets["iron"], left + 0.09, right - 0.09, y, y + 0.012, -0.009, 0.007, faces="F")
    for row in range(3):
        y = 0.62 + row * 0.34
        frame.box(buckets["wood"], left + 0.3, right - 0.31, y, y + 0.05, -2.22, -1.76)
        for index in range(7):
            at = left + 0.41 + index * 0.51
            fabric = (buckets["frost"], buckets["rose"], white)[(index + row) % 3]
            frame.box(fabric, at, at + 0.34, y + 0.05, y + 0.16, -2.15, -1.79)
    frame.box(buckets["glass"], left + 0.13, left + 1.93, 0.145, 1.78, -0.09, -0.056, faces="FK")

    left, right = salon
    center = (left + right) / 2
    write_sign(frame, rust, "CITRUS", center, 2.58, 0.202, 3.07, 0.29)
    write_sign(frame, rust, "SALON", center, 2.39, 0.202, 1.05, 0.12)
    for index, at in enumerate((left + 1.18, center, right - 1.18)):
        radius, sill, shoulder = 0.85, 0.15, 1.40
        arc = arch_profile(at, 2 * radius, shoulder)
        points = [(at - radius, sill), (at - radius, shoulder), *reversed(arc[1:-1]),
                  (at + radius, shoulder), (at + radius, sill)]
        for a, b in zip(points, points[1:]):
            beam(rust, frame.p(*a, 0.048), frame.p(*b, 0.048), 0.042, 7)
        if index != 1:
            frame.prism(buckets["glass"], [(at - radius, sill), (at + radius, sill), *arc], -0.07, -0.04)
            frame.box(buckets["frost"], at - radius + 0.018, at + radius - 0.018, sill + 0.02, 1.13,
                      -0.036, -0.027, faces="FK")
        frame.box(buckets["wood"], at - 0.47, at + 0.47, 0.94, 1.01, -2.72, -2.33)
        frame.box(buckets["steel"], at - 0.38, at + 0.38, 1.09, 2.07, -2.71, -2.66)
        frame.box(buckets["iron"], at - 0.27, at + 0.27, 0.48, 0.64, -1.66, -1.10)
        frame.box(buckets["iron"], at - 0.27, at + 0.27, 0.56, 1.12, -1.16, -1.09)
    for a in (left + 0.30, right - 0.34):
        pocket_planter(frame, buckets, a, 0.65)
    # Meet the high side of the mapped sidewalk, behind the stop, without widening the road curb.
    inside_start = frame.p(fries[0] - 0.07, 0.15, 0.061)
    inside_end = frame.p(salon[1], 0.15, 0.061)
    apron = [inside_start, inside_end, (-13.43, -34.06, 0.151), (-13.22, -18.39, 0.151)]
    buckets["stone"].face(apron, (0.0, 0.0, 1.0))
    return finish(collection, "Hill113_Shops", buckets, {"stone"}, way)


def tiled_roof(frame, buckets, length, depth):
    left, right = -0.45, length + 0.48
    near, far = 0.55, -depth - 0.47
    eave, crest = 8.33, 10.32
    ridge = ((left + 3.25, crest, -depth + 3.4), (right - 3.25, crest, -depth + 3.4),
             (right - 3.25, crest, -3.4), (left + 3.25, crest, -3.4))
    edge = ((left, eave, far), (right, eave, far), (right, eave, near), (left, eave, near))
    for side in range(4):
        one, two = side, (side + 1) % 4
        buckets["tile"].face([frame.p(*p) for p in (edge[one], edge[two], ridge[two], ridge[one])], (0.0, 0.0, 1.0))
    buckets["tile"].face([frame.p(*p) for p in ridge], (0.0, 0.0, 1.0))
    frame.box(buckets["green"], left, right, eave - 0.11, eave + 0.005, near - 0.19, near)

    # Overlapping raised rolls follow the clay courses across the visible front pitch.
    for row in range(11):
        fraction = row / 11
        along, y, d = 3.25 * fraction, eave + (crest - eave) * fraction, near - (near + 3.4) * fraction
        finish = buckets["tile_light"] if row % 3 != 2 else buckets["tile"]
        beam(finish, frame.p(left + along, y + 0.023, d), frame.p(right - along, y + 0.023, d), 0.042, 5)
    for index in range(80):
        along = left + 0.12 + (right - left - 0.24) * index / 79
        length_fraction = min(1, (along - left) / 3.25, (right - along) / 3.25)
        beam(buckets["tile_light"], frame.p(along, eave + 0.031, near + 0.025),
             frame.p(along, eave + (crest - eave) * length_fraction + 0.032, near - (near + 3.4) * length_fraction),
             0.037, 5)

    gable_left, gable_right, gable_peak = 10.97, 17.92, 9.91
    span = gable_right - gable_left
    center = (gable_left + gable_right) / 2
    frame.prism(buckets["peach"], [(gable_left, eave), (gable_right, eave), (center, gable_peak)], 0.34, 0.74)
    for begin, end in ((gable_left - 0.23, center), (center, gable_right + 0.23)):
        height0 = gable_peak if begin == center else eave - 0.052
        height1 = gable_peak if end == center else eave - 0.052
        a, b = frame.p(begin, height0, 0.95), frame.p(end, height1, 0.95)
        buckets["tile"].face([a, b, frame.p(end, height1 + 0.34, -2.32),
                              frame.p(begin, height0 + 0.34, -2.32)], (0.0, 0.0, 1.0))
        beam(buckets["green"], a, b, 0.069, 6)
    for a in (center - span * 0.29, center + span * 0.29):
        frame.box(buckets["lime"], a - 0.097, a + 0.097, 7.42, 8.42, 0.735, 0.80)


def landing_rail(frame, buckets, left, right, floor, depth):
    frame.box(buckets["stone"], left, right, floor - 0.16, floor, 0.005, depth, faces="FLRTBK")
    for y in (floor + 0.10, floor + 0.92):
        frame.box(buckets["green"], left, right, y, y + 0.057, depth - 0.062, depth + 0.005)
    bars = max(2, round((right - left) / 0.22))
    for index in range(bars + 1):
        a = left + (right - left) * index / bars
        frame.box(buckets["green"], a - 0.016, a + 0.016, floor + 0.10, floor + 0.94, depth - 0.059, depth - 0.013)


def spiral_stairs(frame, buckets, center, depth):
    low, high = 3.10, 5.94
    inner, outer = 0.12, 0.89
    steps, turn = 16, 1.20 * math.tau
    angle_start = -math.pi / 2 - turn
    frame.box(buckets["stone"], center - 0.97, center + 1.37, low - 0.18, low, 0.0, depth + outer + 0.23,
              faces="FLRTBK")
    frame.box(buckets["stone"], center - 0.76, center + 0.78, high - 0.15, high, 0.0, depth - 0.13,
              faces="FLRTBK")

    def p(radius, angle, y):
        return frame.p(center + radius * math.cos(angle), y, depth + radius * math.sin(angle))

    beam(buckets["iron"], frame.p(center, low - 0.11, depth), frame.p(center, high + 0.63, depth), 0.062, 9)
    for index in range(steps):
        angle = angle_start + turn * index / steps
        next_angle = angle_start + turn * (index + 1) / steps
        y = low + (high - low) * (index + 1) / steps
        top = [p(inner, angle, y), p(outer, angle, y), p(outer, next_angle, y), p(inner, next_angle, y)]
        buckets["iron"].face(top, (0.0, 0.0, 1.0))
        buckets["iron"].face([p(inner, angle, y - 0.042), p(outer, angle, y - 0.042), *top[:2][::-1]], frame.nb)
        next_y = y + (high - low) / steps * (index < steps - 1)
        beam(buckets["iron"], p(outer, angle, y - 0.025), p(outer, next_angle, next_y - 0.025), 0.024, 5)
        beam(buckets["iron"], p(outer, angle, y + 0.91), p(outer, next_angle, next_y + 0.91), 0.026, 6)
        if index % 2 == 0:
            beam(buckets["iron"], p(outer, angle, y), p(outer, angle, y + 0.91), 0.018, 5)
    for a in (center - 0.95, center + 1.35):
        frame.box(buckets["wood"], a - 0.053, a + 0.053, 0.12, low - 0.13, 0.96, 1.10)


def fern_compound(buckets):
    # Match the local eastbound Hill Road tangent and retain Ferns' setback.
    # The two globe piers, short grille and end wall flank the photographed drive.
    curb, _ = facade_edge((-16.48, 36.59), (-17.16, 60.84))
    base, shell, iron = (buckets[p] for p in ("stone", "lime", "gate_iron"))
    curb.box(buckets["apron"], -0.94, 5.87, -0.015, 0.04, -2.35, 1.34, faces="FLRTBK")
    curb.box(base, 5.18, 5.86, 0.0, 0.52, -0.39, 0.0, faces="FLRTBK")
    curb.box(shell, 5.18, 5.89, 0.52, 0.635, -0.44, 0.051, faces="FLRTBK")
    curb.box(shell, -0.94, -0.59, 0.0, 1.38, -0.42, 0.027, faces="FLRTBK")
    curb.box(base, -0.97, -0.56, 1.36, 1.46, -0.454, 0.051, faces="FLRTBK")
    for at, height, width in ((0.83, 1.52, 0.50), (5.09, 1.52, 0.54)):
        a, b = at - width / 2, at + width / 2
        curb.box(shell, a, b, 0.0, height, -width, 0.035, faces="FLRTBK")
        curb.box(base, a - 0.032, b + 0.032, height - 0.06, height + 0.06, -width - 0.03, 0.061)
        cap = [(a - 0.029, height + 0.064), (b + 0.029, height + 0.064), (at, height + 0.29)]
        curb.prism(shell, cap, -width - 0.01, 0.039)
        curb.box(base, at - 0.07, at + 0.07, height + 0.28, height + 0.344,
                 -width * 0.5 - 0.07, -width * 0.5 + 0.07, faces="FLRTBK")
        globe(curb, buckets["warm_white"], at, height + 0.443, -width * 0.5, 0.108)
    # The narrow grille opens inward beside the vehicle gate.
    p = curb.p(-0.585, 0.0, -0.18)
    tangent = tuple(0.58 * t - 0.815 * n for t, n in zip(curb.t, curb.n))
    grille = Frame((p[0], -p[1]), tangent, (tangent[1], -tangent[0]))
    for y in (0.11, 0.73, 1.38):
        grille.box(iron, 0.008, 0.90, y, y + 0.035, -0.019, 0.020, "FLRTBK")
    for at in (0.025, 0.16, 0.30, 0.44, 0.58, 0.72, 0.87):
        grille.box(iron, at - 0.012, at + 0.012, 0.11, 1.42, -0.019, 0.020, "FLRTBK")
    for position, direction in ((1.11, 1), (4.82, -1)):
        p = curb.p(position, 0.0, -0.22)
        tangent = tuple(-0.82 * n + 0.57 * direction * t for t, n in zip(curb.t, curb.n))
        leaf = Frame((p[0], -p[1]), tangent, (tangent[1], -tangent[0]))
        pier_face = 1.08 if direction > 0 else 4.82
        for height in (0.34, 1.16):
            curb.box(iron, pier_face - 0.038, pier_face + 0.057, height, height + 0.046,
                     -0.25, -0.188, faces="FLRTBK")
        for y in (0.25, 0.73, 1.35):
            leaf.box(iron, 0.0, 1.23, y, y + 0.035, -0.015, 0.015)
        for k in range(10):
            at = 0.137 * k
            leaf.box(iron, at - 0.014, at + 0.014, 0.24, 1.40 - abs(0.55 - at) * 0.075, -0.016, 0.016)
        for center in (0.31, 0.90):
            points = [leaf.p(center + math.cos(t) * r, 0.96 + math.sin(t) * r, 0.006)
                      for t, r in ((i * 0.54, 0.19 - 0.012 * i) for i in range(13))]
            for a, b in zip(points, points[1:]):
                beam(iron, a, b, 0.013, 5)


def fern_mansion(collection):
    buckets = materials("Ferns_Mansion")
    buckets["gate_iron"] = Bucket("Ferns_Mansion_gate_iron", buckets["iron"].mat)
    buckets["apron"] = Bucket("Ferns_Mansion_apron", buckets["lime"].mat, uv=1.75)
    edges = [facade_edge(a, b) for a, b in zip(FERNS_FOOTPRINT, (*FERNS_FOOTPRINT[1:], FERNS_FOOTPRINT[0]))]
    front, length = edges[0]
    for index, (frame, width) in enumerate(edges):
        frame.quad(buckets["mortar"], 0.0, width, 0.0, 8.33, 0.0)
        frame.box(buckets["stone"], 0.0, width, 0.00, 0.25, -0.045, 0.027)
        frame.box(buckets["green"], -0.12, width + 0.12, 8.16, 8.31, -0.06, 0.13)
        for band_y in (3.07, 5.98):
            frame.box(buckets["wood"], 0.0, width, band_y, band_y + 0.075, 0.012, 0.105)
        if index != 0:
            count = round(width / 3.3)
            for i in range(count):
                a = (i + 0.5) * width / count
                for bottom in (1.03, 3.73, 6.42):
                    window(frame, buckets, a, 1.07, bottom, bottom + 1.22, 0.024, shutter=i % 3 == 1)
    tiled_roof(front, buckets, length, edges[1][1])

    left, right = 10.97, 17.92
    door_left, door_right = 13.80, 15.08
    peach = buckets["peach"]
    front.box(peach, left, right, 2.38, 8.33, -0.04, 0.735, faces="FLRTBK")
    for a, b in ((left, door_left), (door_right, right)):
        front.box(peach, a, b, 0.05, 2.38, -0.04, 0.735, faces="FLRTBK")
    # The glazed bakery door opens off the sidewalk beside the roadside tree.
    # Keep its approach and low threshold clear of the compound fence.
    front.box(buckets["apron"], door_left - 0.35, door_right + 0.35, -0.012, 0.045,
              0.22, 8.48, faces="FLRTBK")
    front.box(buckets["stone"], door_left, door_right, 0.045, 0.087, 0.12, 0.52, faces="FLRTBK")
    for a, b in ((door_left, door_left + 0.08), (door_right - 0.08, door_right)):
        front.box(buckets["wood"], a, b, 0.082, 2.35, 0.17, 0.26, faces="FLRTBK")
    front.box(buckets["wood"], door_left, door_right, 2.29, 2.38, 0.17, 0.26, faces="FLRTBK")
    front.box(buckets["wood"], door_left + 0.075, door_right - 0.075, 0.086, 0.76,
              0.172, 0.23, faces="FLRTBK")
    front.quad(buckets["glass"], door_left + 0.08, door_right - 0.08, 0.76, 2.29, 0.226)
    front.box(buckets["iron"], door_right - 0.233, door_right - 0.203, 1.01, 1.175,
              0.228, 0.283, faces="FLRTBK")
    for a in (left + 0.17, right - 0.17):
        for y0, y1 in ((3.09, 5.98), (6.10, 8.26)):
            front.box(buckets["lime"], a - 0.09, a + 0.09, y0, y1, 0.730, 0.825)
    for at in (left + 1.86, right - 1.88):
        for bottom, shoulder in ((0.68, 2.08), (3.41, 4.78), (6.22, 7.62)):
            window(front, buckets, at, 1.28, bottom, shoulder, 0.746, arched=True, shutter=bottom > 3.0)
    for y in (3.02, 5.99, 8.25):
        front.box(buckets["lime"], left - 0.035, right + 0.035, y - 0.055, y + 0.065, 0.724, 0.875)
    front.box(buckets["wood"], left + 0.13, right - 0.12, 2.60, 3.01, 0.732, 0.83)
    write_sign(front, buckets["warm_white"], "Nostalgia", (left + right) / 2, 2.746, 0.841, 2.83, 0.22)
    write_sign(front, buckets["warm_white"], "THE OLD SCHOOL BAKERY", (left + right) / 2, 2.655, 0.841, 2.37, 0.072)

    for at in (1.36, 3.05, 5.59, 7.11, 9.68, 18.73, 20.38):
        for bottom in (1.0, 3.59, 6.28):
            window(front, buckets, at, 1.05, bottom, bottom + 1.29, 0.036, shutter=True)
    for floor in (3.10, 6.0):
        landing_rail(front, buckets, 18.10, length + 0.03, floor, 0.99)
        for at in (18.12, 20.1, length):
            front.box(buckets["green"], at - 0.054, at + 0.054, floor, floor + 2.22, 0.88, 0.991)
    spiral_stairs(front, buckets, 8.37, 1.14)
    for a in (2.34, 6.47, 10.81):
        beam(buckets["stone"], front.p(a, 0.22, 0.12), front.p(a + 0.15, 7.41, 0.13), 0.027, 5)
    fern_compound(buckets)
    fern_objects = finish(collection, "Ferns_Mansion", buckets,
                          {"mortar", "peach", "stone", "lime", "gate_iron", "apron"}, FERNS_WAY)
    if "mat_L3_bark" not in bpy.data.materials:
        plant_materials()
    tree = plant_tree(collection, "V1_tree_fern_mansion_reference", (-17.50, 51.90), "airy", 11.25, 4.10,
                      yaw=0.8, ground_y=0.04)
    return [*fern_objects, tree]


def best_stop(collection):
    buckets = materials("Hill113_BEST_Stop")
    stop, width = facade_edge((-12.51, 24.66), (-12.97, 32.87))
    steel, backing = buckets["steel"], buckets["warm_white"]
    for at in (0.12, 2.77, 5.42, width - 0.12):
        stop.box(steel, at - 0.042, at + 0.042, 0.12, 3.12, -0.046, 0.046, faces="FLRTBK")
        stop.box(steel, at - 0.10, at + 0.10, 0.141, 0.188, -0.11, 0.085, faces="FLRTBK")
    for index in range(3):
        a0, a1 = 0.16 + index * 2.65, 2.73 + index * 2.65
        stop.box(steel, a0, a1, 0.28, 1.03, -0.046, 0.046, faces="FLRTBK")
        stop.box(backing, a0 + 0.035, a1 - 0.032, 0.338, 0.972, 0.048, 0.054, faces="FLRTB")
        center = (a0 + a1) / 2
        write_sign(stop, buckets["rose"], "BEST", center, 0.57, 0.060, 0.85, 0.22)
        stop.box(buckets["wood"], a0 + 0.16, a1 - 0.13, 0.55, 0.61, -0.48, -0.055, faces="FLRTBK")
        for leg in (a0 + 0.33, a1 - 0.29):
            stop.box(steel, leg - 0.023, leg + 0.023, 0.145, 0.55, -0.394, -0.347, faces="FLRTBK")
    stop.box(steel, 0.07, width - 0.04, 2.19, 3.35, -0.081, 0.133, faces="FLRTBK")
    stop.box(buckets["rose"], 0.132, width - 0.098, 2.24, 3.298, 0.134, 0.148, faces="FTBLR")
    write_sign(stop, buckets["black"], "HILL ROAD", width / 2, 2.65, 0.155, 4.25, 0.39)
    write_sign(stop, backing, "BEST  BUS STOP", width / 2, 2.40, 0.155, 2.25, 0.145)
    return finish(collection, "Hill113_BEST_Stop", buckets, {"steel", "wood"})

