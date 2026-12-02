"""Original meter-scale foliage for the runtime Ranwar street trees."""

import math
import random

import bpy
import numpy as np
from mathutils import Vector

from common import pbr, unit_mesh
from L3_props import _uvl, build_palm, tube


UP = Vector((0, 0, 1))
FORMS = {
    # Main limbs, terminal sprays, trunk flare, main fork heights, crown tip heights.
    "spreading": (6, 5, 0.094, (0.25, 0.53), (0.60, 0.91)),
    "mature": (8, 8, 0.108, (0.24, 0.52), (0.55, 0.91)),
    "upright": (6, 4, 0.081, (0.32, 0.62), (0.66, 0.93)),
    "ornamental": (5, 4, 0.073, (0.31, 0.53), (0.66, 0.91)),
    "airy": (5, 5, 0.088, (0.31, 0.52), (0.64, 0.94)),
}
SEEDS = {"spreading": 2286, "mature": 6174, "upright": 6997, "ornamental": 3655, "airy": 8295, "palm": 5327}
ATLAS_SIDE = 4
SPRAY_PIXELS = 128


def spray_pixels(randomizer):
    coordinates = (np.arange(SPRAY_PIXELS, dtype=np.float32) + .5) / SPRAY_PIXELS
    u, v = np.meshgrid(coordinates, coordinates)
    grain = randomizer.uniform(-.024, .024, u.shape).astype(np.float32)
    pixels = np.empty((SPRAY_PIXELS, SPRAY_PIXELS, 4), dtype=np.float32)
    pixels[:, :, :3] = (.30, .43, .13)
    lean = randomizer.uniform(-.20, .20)
    stem = .5 + lean * v + .018 * np.sin(v * 6.0)
    core = np.abs(u - stem)
    pixels[:, :, 3] = np.clip((.014 - .008 * v - core) * SPRAY_PIXELS + .32, 0, 1) * (v < .87)
    pixels[core < .014, :3] = (.32, .29, .155)
    for height in np.linspace(.12, .76, 8):
        for side in (-1, 1):
            y = height + randomizer.uniform(-.039, .039)
            x = .5 + lean * y + .018 * math.sin(y * 6.0)
            dx = side * randomizer.uniform(.14, .34) * (1 - .38 * y)
            dy = randomizer.uniform(.07, .18)
            length = math.hypot(dx, dy)
            along = ((u - x) * dx + (v - y) * dy) / (length * length)
            across = ((u - x) * dy - (v - y) * dx) / length
            position = np.clip(along, 0, 1)
            width = randomizer.uniform(.030, .061)
            outline = width * np.maximum(np.sin(math.pi * position), 0) ** .76 * (1.12 - .29 * position)
            edge = outline * (1 + .08 * np.sin(28 * position)) - np.abs(across)
            mask = np.clip(edge * SPRAY_PIXELS + .53, 0, 1) * (along > 0) * (along < 1)
            pigment = np.array((randomizer.uniform(.255, .43), randomizer.uniform(.39, .56),
                                randomizer.uniform(.108, .24)), dtype=np.float32)
            veins = .048 * np.exp(-(across * 125) ** 2)
            light = grain + veins + .027 * (1 - position) + .16 * across * side
            active = mask > .16
            pixels[active, :3] = pigment + light[active, None]
            pixels[:, :, 3] = np.maximum(pixels[:, :, 3], mask)
    return pixels


def foliage_material():
    name = "mat_V1_tree_canopy"
    existing = bpy.data.materials.get(name)
    if existing:
        return existing
    size = ATLAS_SIDE * SPRAY_PIXELS
    pixels = np.empty((size, size, 4), dtype=np.float32)
    randomizer = np.random.default_rng(849731)
    for row in range(ATLAS_SIDE):
        for column in range(ATLAS_SIDE):
            y, x = row * SPRAY_PIXELS, column * SPRAY_PIXELS
            pixels[y:y + SPRAY_PIXELS, x:x + SPRAY_PIXELS] = spray_pixels(randomizer)
    atlas = bpy.data.images.new("Ranwar_Tree_Leaf_Sprays_512", size, size, alpha=True)
    atlas.alpha_mode = "STRAIGHT"
    atlas.pixels.foreach_set(pixels.ravel())
    atlas.pack()
    material = pbr("V1_tree_canopy", (.36, .52, .17), .82)
    material.use_backface_culling = False
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = atlas
    texture.extension = "EXTEND"
    texture.location = (-640, 140)
    cutoff = nodes.new("ShaderNodeMath")
    cutoff.operation = "GREATER_THAN"
    cutoff.inputs[1].default_value = .32
    cutoff.location = (-340, -80)
    links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    links.new(texture.outputs["Alpha"], cutoff.inputs[0])
    links.new(cutoff.outputs[0], shader.inputs["Alpha"])
    return material


def polar(angle):
    return Vector((math.cos(angle), math.sin(angle), 0.0))


def leaf_spray(bm, uv, base, tip, blade, width, rise, card, randomizer):
    side = width * blade
    face = bm.faces.new([bm.verts.new(position) for position in (
        base - side * .78, base + side * .78, tip + side - rise * width * .27, tip - side - rise * width * .16,
    )])
    face.material_index = 1
    face.smooth = True
    column = (int(randomizer.random() * ATLAS_SIDE) + card) % ATLAS_SIDE
    row = int(randomizer.random() * ATLAS_SIDE)
    u0, v0 = (column + .012) / ATLAS_SIDE, (row + .012) / ATLAS_SIDE
    u1, v1 = (column + .988) / ATLAS_SIDE, (row + .988) / ATLAS_SIDE
    for loop, coordinates in zip(face.loops, (
        (u0, v0), (u1, v0), (u1, v1), (u0, v1),
    ), strict=True):
        loop[uv].uv = coordinates


def grow_spray(bm, uv, base, direction, length, height, randomizer):
    stem = direction * length + UP * height
    tip = base + stem
    side = direction.cross(UP)
    rose = (UP + direction * randomizer.uniform(-.48, .54)).normalized()
    stem_face = bm.faces.new([bm.verts.new(position) for position in (
        base - .0043 * side, base + .0043 * side, tip + .0018 * side, tip - .0018 * side,
    )])
    stem_face.material_index = 0
    for loop, coordinates in zip(stem_face.loops, ((0, 0), (1, 0), (1, 1), (0, 1)), strict=True):
        loop[uv].uv = coordinates
    for station, reach in ((.16, .39), (.38, .36), (.60, .31), (.79, .25)):
        span = length * reach
        for sign in (-1, 1):
            departure = base + stem * (station + randomizer.uniform(-.065, .065))
            axis = (side * sign + direction * randomizer.uniform(.40, .78)).normalized()
            target = departure + axis * span * randomizer.uniform(.82, 1.14) + rose * randomizer.uniform(-.035, .040)
            leaf_width = span * randomizer.uniform(.32, .46)
            card = randomizer.choices((1, 2, 3), weights=(5, 7, 1))[0]
            leaf_spray(bm, uv, departure, target, axis.cross(rose), leaf_width, rose, card, randomizer)


def crown_tips(bm, uv, trunk, style, randomizer):
    limb_count, _, flare, forks, tops = FORMS[style]
    bearing = randomizer.uniform(0, math.tau)
    shoots = []
    for limb in range(limb_count):
        along = polar(bearing + math.tau * limb / limb_count + randomizer.uniform(-.31, .31))
        across = along.cross(UP)
        level = randomizer.uniform(*forks)
        lower, upper = next((a, b) for a, b in zip(trunk, trunk[1:]) if a.z <= level <= b.z)
        start = lower.lerp(upper, (level - lower.z) / (upper.z - lower.z))
        reach = randomizer.uniform(.76, 1.03)
        tip = along * reach + across * randomizer.uniform(-.09, .09) + UP * randomizer.uniform(*tops)
        elbow = start.lerp(tip, .46) + across * randomizer.uniform(-.16, .17)
        elbow.z -= randomizer.uniform(.026, .142 if style in {"spreading", "airy", "mature"} else .085)
        knee = elbow.lerp(tip, .54) + across * randomizer.uniform(-.08, .08)
        tube(bm, uv, (start, elbow, knee, tip), (flare * .62, flare * .37, flare * .19, flare * .055),
             6, 0, vlen=0.55)
        shoots.append((tip, math.atan2(along.y, along.x)))
        for index, junction in enumerate((elbow, knee)):
            side = -1 if (limb + index) % 2 else 1
            offset = (across * side + along * randomizer.uniform(.24, .54)).normalized()
            end = junction + offset * randomizer.uniform(.24, .49) + UP * randomizer.uniform(.08, .20)
            bend = junction.lerp(end, .50) + UP * randomizer.uniform(-.026, .018)
            tube(bm, uv, (junction, bend, end), (flare * .18, flare * .095, flare * .038), 4, 0, vlen=0.5)
            shoots.append((end, math.atan2(offset.y, offset.x)))
    return shoots


def build_broadleaf(bm, style, randomizer):
    uv = _uvl(bm)
    _, sprays, flare, _, _ = FORMS[style]
    lean = Vector((randomizer.uniform(-.19, .19), randomizer.uniform(-.18, .18), 0))
    bend = Vector((randomizer.uniform(-.07, .07), randomizer.uniform(-.09, .09), 0))
    trunk = [lean * station * station + bend * math.sin(station * 5.1) + UP * station
             for station in (-.015, .08, .23, .35, .51, .66, .81)]
    trunk[0] = Vector((0, 0, -.015))
    tube(bm, uv, trunk, [flare * radius for radius in (1.18, .88, .73, .65, .51, .34, .095)],
         8, 0, vlen=.45, cap_top=True)
    shoots = crown_tips(bm, uv, trunk, style, randomizer)
    shoots.append((trunk[-1], randomizer.uniform(0, math.tau)))
    for shoot, bearing in shoots:
        for index in range(sprays):
            angle = bearing + math.tau * index / sprays + randomizer.uniform(-.35, .35)
            length = randomizer.uniform(.34, .62) * (.76 if style == "airy" else 1)
            rise = randomizer.uniform(-.12, .16)
            grow_spray(bm, uv, shoot, polar(angle), length, rise, randomizer)


def tree_template(style):
    name = f"V1_foliage_{style}"
    existing = bpy.data.meshes.get(name)
    if existing is not None:
        return existing
    if style == "palm":
        palette = [bpy.data.materials[name] for name in ("mat_L3_palm_trunk", "mat_L3_frond")]
    else:
        palette = [bpy.data.materials["mat_L3_bark"], foliage_material()]
    randomizer = random.Random(SEEDS[style])

    def build(bm):
        if style == "palm":
            build_palm(bm, 1, randomizer)
        else:
            build_broadleaf(bm, style, randomizer)
        # Match physical crown radius and whole height about the trunk origin.
        radius = max(math.hypot(vertex.co.x, vertex.co.y) for vertex in bm.verts)
        height = max(vertex.co.z for vertex in bm.verts)
        for vertex in bm.verts:
            vertex.co.x /= radius
            vertex.co.y /= radius
            vertex.co.z /= height

    return unit_mesh(name, build, palette)


def plant_tree(collection, name, xz, style, height, crown_radius, yaw=0.0, ground_y=0.0):
    """Place a mesh at a confirmed trunk origin, in game meters."""
    obj = bpy.data.objects.new(name, tree_template(style))
    x, z = xz
    obj.location = (x, -z, ground_y)
    obj.rotation_euler.z = yaw
    obj.scale = (crown_radius, crown_radius, height)
    obj["tree_style"] = style
    obj["tree_height_m"] = round(height, 2)
    obj["crown_radius_m"] = round(crown_radius, 2)
    collection.objects.link(obj)
    return obj


def points_in_ring(points, ring):
    x, z = points.T
    inside = np.zeros(len(points), dtype=bool)
    for a, b in zip(ring, np.roll(ring, -1, axis=0), strict=True):
        if a[1] != b[1]:
            crosses = (z > a[1]) != (z > b[1])
            inside ^= crosses & (x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0])
    return inside


def edge_distance(point, ring):
    starts = ring
    edges = np.roll(ring, -1, axis=0) - starts
    offsets = point - starts
    squares = np.einsum("ij,ij->i", edges, edges)
    span = np.einsum("ij,ij->i", offsets, edges) / np.maximum(squares, 1e-10)
    return float(np.min(np.linalg.norm(offsets - edges * np.clip(span, 0.0, 1.0)[:, None], axis=1)))


def planting_style(road_name, draw):
    if "hill road" in road_name:
        if draw < .22:
            return "palm", (10.5, 14.4), (2.25, 3.15)
        if draw < .74:
            return "spreading", (9.4, 14.0), (3.6, 5.25)
        return "ornamental", (5.0, 7.8), (2.1, 3.15)
    if "vaidya" in road_name:
        return ("airy" if draw < .55 else "spreading"), (10.2, 15.0), (3.2, 5.0)
    if draw < .16:
        return "palm", (9.1, 12.8), (1.95, 2.7)
    if draw < .58:
        return "upright", (7.3, 11.3), (2.35, 3.85)
    return "ornamental", (5.2, 8.8), (1.8, 3.1)


def roadside_trees(scene, keep_out, access, collection, seed, parking):
    randomizer = random.Random(seed)
    styles = random.Random(seed ^ 47389)
    footprints = [np.asarray(item["fp"]) for item in scene["buildings"]]
    bins = {}
    for ring in footprints:
        lower = np.floor((ring.min(axis=0) - 6.5) / 16).astype(int)
        upper = np.floor((ring.max(axis=0) + 6.5) / 16).astype(int)
        for x in range(lower[0], upper[0] + 1):
            for z in range(lower[1], upper[1] + 1):
                bins.setdefault((x, z), []).append(ring)
    entrances = np.array([(item["x"], item["z"]) for item in access] + parking)
    bounds = np.asarray(scene["bounds_xz"])
    points = [np.asarray((obj.location.x, -obj.location.y))
              for obj in collection.objects if obj.name.startswith("V1_tree_")]
    trees = []
    angles = np.linspace(0, math.tau, 18, endpoint=False)
    circle = np.column_stack((np.cos(angles), np.sin(angles)))
    trunk_space = np.vstack(((0, 0), circle * .95))

    def put(point, name):
        if np.any(point <= bounds[:2] + .95) or np.any(point >= bounds[2:] - .95):
            return
        if keep_out.mask(point + trunk_space).any():
            return
        if len(entrances) and np.min(np.linalg.norm(entrances - point, axis=1)) < 4.1:
            return
        if any(np.linalg.norm(point - previous) < 9.5 for previous in points):
            return
        cell = tuple(np.floor(point / 16).astype(int))
        neighbors = bins.get(cell, ())
        if any(points_in_ring(point[None, :], ring).any() for ring in neighbors):
            return
        edge = min((edge_distance(point, ring) for ring in neighbors), default=7.0)
        if edge < 1.45:
            return
        style, scale, widths = planting_style(name, styles.random())
        height = styles.uniform(*scale)
        radius = min(styles.uniform(*widths), edge - 0.37)
        if radius < 1.24:
            return
        # Nearest building limits the crown. Clearance is checked again against
        # the actual low branches and overhanging foliage during mesh collection.
        yaw = styles.uniform(0, math.tau)
        points.append(point)
        trees.append(plant_tree(collection, f"V1_tree_{len(trees):03d}", point, style, height, radius, yaw))

    for road in scene["road_lines"]:
        if road["hw"] not in {"tertiary", "secondary", "residential", "unclassified", "living_street"}:
            continue
        path = np.asarray(road["xz"])
        for a, b in zip(path, path[1:]):
            delta = b - a
            length = float(np.linalg.norm(delta))
            if length >= 12.0:
                direction = delta / length
                across = np.array([-direction[1], direction[0]])
                for distance in range(6, int(length) - 5, 19):
                    side = randomizer.choice((-1, 1))
                    along = a + direction * (distance + randomizer.uniform(-2.0, 2.0))
                    offset = side * (road["w"] * .5 + randomizer.uniform(3.1, 5.9))
                    put(along + across * offset, (road.get("name") or "").lower())
    return trees
