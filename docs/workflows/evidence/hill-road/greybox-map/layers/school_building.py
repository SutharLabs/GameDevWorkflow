"""Blender mesh builder for the St Stanislaus courtyard wings."""

import math

import bpy

from L2_facades import Bucket, Frame
from ranwar_location_landmarks import ARCADE_RECESS, ARCADE_SOFFIT, EAVE, PLINTH, SCHOOL_WAY


def wall_frame(start, finish):
    dx, dz = finish[0] - start[0], finish[1] - start[1]
    length = math.hypot(dx, dz)
    tangent = dx / length, dz / length
    return Frame(start, tangent, (tangent[1], -tangent[0])), length


def rings_of_edges(footprint):
    return zip(footprint, footprint[1:] + footprint[:1])


def walls(bucket, footprint, floor, ceiling):
    for start, finish in rings_of_edges(footprint):
        if math.dist(start, finish) <= 0.0001:
            continue
        frame, length = wall_frame(start, finish)
        frame.quad(bucket, 0.0, length, floor, ceiling, 0.0)


def horizontal(bucket, triangle, height):
    bucket.face([(x, -z, height) for x, z in triangle], (0.0, 0.0, 1.0))


def arch_ring(frame, bucket, a0, a1):
    spring = 2.42
    rise = 0.67
    width = a1 - a0
    points = [(a0 + (1 + math.sin(angle)) * width / 2, spring + rise * math.cos(angle))
              for angle in (math.pi * (step / 8 - 0.5) for step in range(9))]
    for (left, y_left), (right, y_right) in zip(points, points[1:]):
        p = frame.p
        outer, inner = -0.035, -0.25
        bucket.face([p(left, y_left, outer), p(right, y_right, outer),
                     p(right, ARCADE_SOFFIT, outer), p(left, ARCADE_SOFFIT, outer)], frame.nb)
        bucket.face([p(left, y_left, inner), p(right, y_right, inner),
                     p(right, y_right, outer), p(left, y_left, outer)], (0.0, 0.0, -1.0))


def window(frame, glass, trim, center, floor, depth):
    a0, a1 = center - 0.58, center + 0.58
    y0, y1 = floor, floor + 1.53
    frame.quad(glass, a0, a1, y0, y1, depth + 0.035)
    for left, right in ((a0 - 0.085, a0 + 0.07), (a1 - 0.07, a1 + 0.085),
                        (center - 0.025, center + 0.025)):
        frame.box(trim, left, right, y0, y1, depth + 0.02, depth + 0.105)
    frame.box(trim, a0 - 0.10, a1 + 0.10, y0 - 0.075, y0 + 0.085, depth + 0.015, depth + 0.165)
    frame.box(trim, a0 - 0.085, a1 + 0.085, y1 - 0.07, y1 + 0.085, depth + 0.015, depth + 0.105)


def build_school(layout, collection):
    materials = {
        "walls": ("mat_L2_wall_mint", 3.5),
        "roof": ("mat_L2_roof_clay", 2.4),
        "slab": ("mat_L2_concrete_light", 4.0),
        "arcade": ("mat_L2_wall_cream", 3.0),
        "trim": ("mat_L2_wall_pale_yellow", 3.0),
        "glass": ("mat_L2_glass", 2.5),
        "rail": ("mat_L2_iron", 3.0),
    }
    buckets = {name: Bucket(f"StStanislaus_{name}", bpy.data.materials[material], scale)
               for name, (material, scale) in materials.items()}
    wall, roof, slab, arcade, trim, glass, rail = (buckets[name] for name in materials)
    boundary = layout["school_footprint"]
    verandahs = layout["school_arcades"]
    upper_levels = ((ARCADE_SOFFIT, 6.02), (6.02, EAVE - 0.14))

    for triangle in layout["school_plinth_triangles"]:
        horizontal(slab, triangle, PLINTH)
    walls(slab, boundary, 0.0, PLINTH)
    for ring in layout["school_wall_rings"]:
        walls(wall, ring, PLINTH, EAVE)

    for roof_section in layout["school_roofs"]:
        for triangle in roof_section:
            roof.face([(x, -z, height) for x, z, height in triangle], (0.0, 0.0, 1.0))

    for a, b in rings_of_edges(boundary):
        if math.dist(a, b) < 3.0:
            continue
        frame, length = wall_frame(a, b)
        for y, band in ((3.41, 0.21), (6.02, 0.095), (EAVE - 0.245, 0.24)):
            frame.box(trim, 0.0, length, y, y + band, -0.005, 0.085)
        if length < 5.0 or any(math.dist(a, side["start"]) < 0.66 and
                              math.dist(b, side["end"]) < 0.66 for side in verandahs):
            continue
        count = max(1, round(length / 3.6))
        for bay in range(count):
            center = (bay + 0.5) * length / count
            if center < 1.05 or length - center < 1.05:
                continue
            for y in (4.13, 6.51):
                if y + 1.53 < EAVE - 0.23:
                    window(frame, glass, trim, center, y, 0.0)

    for side in verandahs:
        a, b = side["start"], side["end"]
        frame, length = wall_frame(a, b)
        if sum(value * expected for value, expected in zip(frame.n, side["outward"])) < 0.99:
            raise ValueError("A school verandah faces into its recess.")
        count = max(2, round(length / 3.32))
        bay_size = length / count
        for floor, ceiling in upper_levels:
            frame.box(slab, 0, length, floor - 0.16, floor, -ARCADE_RECESS, -0.01, faces="FLRTBK")
            frame.box(rail, 0, length, floor + 0.84, floor + 0.89, -0.14, -0.08)
            frame.box(rail, 0, length, floor + 0.15, floor + 0.19, -0.13, -0.09)
            bars = max(2, round(length / 0.34))
            for bar in range(1, bars):
                at = bar * length / bars
                frame.box(rail, at - 0.016, at + 0.016, floor + 0.19, floor + 0.85, -0.13, -0.09)
            for i in range(count + 1):
                at = i * bay_size
                frame.box(arcade, max(0.0, at - 0.145), min(length, at + 0.145),
                          floor, ceiling, -0.28, -0.02, faces="FLRTBK")

        for i in range(count + 1):
            at = i * bay_size
            left, right = max(0.0, at - 0.18), min(length, at + 0.18)
            frame.box(arcade, left, right, PLINTH, ARCADE_SOFFIT, -0.31, -0.015, faces="FLRTBK")
            frame.box(trim, max(0.0, at - 0.23), min(length, at + 0.23), PLINTH, 0.44, -0.33, 0.025)
            frame.box(trim, max(0.0, at - 0.22), min(length, at + 0.22), 2.30, 2.45, -0.33, 0.025)
        for i in range(count):
            left, right = i * bay_size + 0.18, (i + 1) * bay_size - 0.18
            arch_ring(frame, arcade, left, right)
            for y in (0.91, 4.13, 6.51):
                window(frame, glass, trim, (left + right) / 2, y, -ARCADE_RECESS)

    result = []
    for name, bucket in buckets.items():
        obj = bucket.build(collection)
        if obj is None:
            raise ValueError(f"The St Stanislaus export has no {name}.")
        obj.name = f"V1_StStanislaus_{name}"
        if name in {"walls", "roof", "slab", "arcade", "rail"}:
            obj["osm_way"] = SCHOOL_WAY
        result.append(obj)
    return result
