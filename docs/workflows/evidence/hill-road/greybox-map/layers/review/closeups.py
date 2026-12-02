"""Re-review close-ups of gates and enclosure walls in the stacked L5 blend (Workbench, fast).

blender -b --factory-startup ..\\out\\ranwar-L5.blend --python closeups.py -- <out_dir>
Shots are given in game coordinates (x, z); Blender = (x, -z, y). Heading is Godot yaw
(0 = -Z); the camera stands on the outward side of the gate unless 'side' = -1.
"""
import math
import sys

import bpy
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1]

# name, game x, game z, heading_deg (outward normal), distance, height, side, lens
SHOTS = [
    ("stpeters_frontage_gate", 12.24, -410.34, 95.5, 14, 6, 1, 28),
    ("stpeters_parking_gate", 23.96, -410.53, None, 0, 45, 1, 35),
    ("stpeters_turf_wall", 65.0, -455.0, None, 0, 70, 1, 35),
    ("stpeters_turf_edge_low", 65.0, -455.0, 270.0, 32, 2, 1, 35),
    ("vaidya_kit_gate", 307.07, -451.13, None, 0, 40, 1, 35),
    ("vaidya_garden_gate", 287.5, -504.7, None, 0, 40, 1, 35),
    ("st_andrews_compound", -45.0, 105.0, None, 0, 75, 1, 35),
    ("st_andrews_arch", -54.84, 88.85, 6.1, 14, 4, 1, 28),
    ("st_stanislaus_gap", 19.2, -286.4, None, 0, 60, 1, 35),
]


def V(x, z, y):
    return Vector((x, -z, y))


scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light = "STUDIO"
sh.color_type = "MATERIAL"
sh.show_shadows = True
sh.show_cavity = True
sh.cavity_type = "WORLD"
scene.display.shadow_focus = 0.5
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
scene.render.use_compositing = False
scene.render.use_sequencer = False
try:
    scene.view_settings.view_transform = "Standard"
except TypeError:
    pass

cam_data = bpy.data.cameras.new("review_cam")
cam_data.clip_start = 0.1
cam_data.clip_end = 2000
cam = bpy.data.objects.new("review_cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

for name, x, z, heading, dist, height, side, lens in SHOTS:
    target = V(x, z, 1.0)
    if heading is None:
        # near top-down, nudged south so walls read with a little depth
        eye = V(x, z + height * 0.25, height)
    else:
        h = math.radians(heading)
        nx, nz = -math.sin(h) * side, -math.cos(h) * side
        eye = V(x + nx * dist, z + nz * dist, height)
    cam.location = eye
    cam.rotation_euler = (target - eye).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = lens
    scene.render.filepath = f"{OUT}\\closeup-{name}.png"
    bpy.ops.render.render(write_still=True)
    print("wrote", scene.render.filepath)
