extends SceneTree
## QA review probe (read-only): dumps the Hill Road model inside the capture 'plan' frame to model_dump.json
## next to this file. Building/landmark roles replicate hill_road_capture.gd (_role). With --l5 it also applies
## the reference dressing (hill_road_reference_dressing.gd, compiled from source, unmodified) and dumps its
## instances plus raycast roof heights under every tank and tarp sample. Nothing is written to the project.
##   & $godot --headless --path prototype --script <abs path to this file> [-- --l5]

const World := preload("res://world/phase1_world.gd")
const DRESSING := "C:/Suresh/Software/Aamchi-Mumbai-Game/.toolchain/agent-tools/hill_road_reference_dressing.gd"
const FRAME_X := Vector2(-50.0, 100.0)
const FRAME_Z := Vector2(-383.4, -116.6)
const LANDMARK_NAMES := ["StPetersChurch", "MeenaHillRoad"]
const DRIVABLE_NAMES := ["Road", "Junction", "CenterDash", "StreetDetail", "BaySurface", "BayArrow", "BayEndPaint", "BaySidePaint", "SlopeDeck", "SlopeUp", "SlopeDown", "RecoveryYard", "HillRoadGroundFinish", "GullyGrates"]
const WALKABLE_NAMES := ["Sidewalk", "Footway", "Paving", "Platform", "Apron", "Curb"]
const DRIVABLE_MATERIALS := ["asphalt", "bay", "white_paint", "stop_red"]
const WALKABLE_MATERIALS := ["paving", "curb", "gully"]

var _material_roles := {}


func _initialize() -> void:
	_run.call_deferred()


func _v3(p: Vector3) -> Array:
	return [snappedf(p.x, 0.001), snappedf(p.y, 0.001), snappedf(p.z, 0.001)]


func _path(points: PackedVector3Array) -> Array:
	var out := []
	for p in points:
		out.append(_v3(p))
	return out


func _role(node: GeometryInstance3D) -> String:
	var path := str(node.get_path())
	for key: String in LANDMARK_NAMES:
		if key in path:
			return "landmark"
	if node is Label3D or node is MultiMeshInstance3D:
		return "prop"
	var box := node.global_transform * node.get_aabb()
	if box.size.y <= 0.45 and box.position.y < 0.35:
		if node is MeshInstance3D and (node as MeshInstance3D).mesh:
			var material := (node as MeshInstance3D).get_active_material(0)
			if _material_roles.has(material):
				return _material_roles[material]
		for key: String in DRIVABLE_NAMES:
			if key in path:
				return "drivable"
		for key: String in WALKABLE_NAMES:
			if key in path:
				return "walkable"
		return "ground"
	if box.size.y > 2.4 and maxf(box.size.x, box.size.z) > 3.0:
		return "building"
	return "prop"


func _in_frame(box: AABB) -> bool:
	return box.end.x >= FRAME_X.x and box.position.x <= FRAME_X.y and box.end.z >= FRAME_Z.x and box.position.z <= FRAME_Z.y


func _top_triangles(node: GeometryInstance3D) -> Array:
	# Faces facing up or down project to the footprint; walls project to lines and are skipped.
	var out := []
	if not node is MeshInstance3D or (node as MeshInstance3D).mesh == null:
		return out
	var faces := (node as MeshInstance3D).mesh.get_faces()
	var xf := node.global_transform
	for i in range(0, faces.size(), 3):
		var a := xf * faces[i]
		var b := xf * faces[i + 1]
		var c := xf * faces[i + 2]
		var n := (b - a).cross(c - a)
		if n.length() < 1e-6 or absf(n.normalized().y) < 0.5:
			continue
		out.append([snappedf(a.x, 0.01), snappedf(a.z, 0.01), snappedf(b.x, 0.01), snappedf(b.z, 0.01),
			snappedf(c.x, 0.01), snappedf(c.z, 0.01), snappedf(maxf(a.y, maxf(b.y, c.y)), 0.01)])
	return out


func _roof_y(space: PhysicsDirectSpaceState3D, x: float, z: float, from_y: float) -> float:
	var query := PhysicsRayQueryParameters3D.create(Vector3(x, from_y, z), Vector3(x, -1.0, z))
	var hit := space.intersect_ray(query)
	return (hit["position"] as Vector3).y if not hit.is_empty() else NAN


func _run() -> void:
	var l5 := "--l5" in OS.get_cmdline_user_args()
	var world := World.new()
	root.add_child(world)
	await physics_frame
	await physics_frame
	var materials: Dictionary = world.get("_materials")
	for key: String in DRIVABLE_MATERIALS:
		if materials.has(key):
			_material_roles[materials[key]] = "drivable"
	for key: String in WALKABLE_MATERIALS:
		if materials.has(key):
			_material_roles[materials[key]] = "walkable"
	var nodes := []
	var faces_available := false
	var stack: Array[Node] = [world]
	while not stack.is_empty():
		var node: Node = stack.pop_back()
		for child in node.get_children():
			stack.append(child)
		if not node is GeometryInstance3D:
			continue
		var g := node as GeometryInstance3D
		var box := g.global_transform * g.get_aabb()
		if not _in_frame(box):
			continue
		var role := _role(g)
		var big := box.size.y > 2.4 and maxf(box.size.x, box.size.z) > 3.0
		if not (role in ["building", "landmark", "walkable", "drivable"] or big):
			continue
		var entry := {"path": str(world.get_path_to(g)), "class": g.get_class(), "role": role,
			"aabb_min": _v3(box.position), "aabb_max": _v3(box.end), "visible": g.is_visible_in_tree()}
		if role in ["building", "landmark"] or big:
			var tris := _top_triangles(g)
			if not tris.is_empty():
				faces_available = true
			entry["tris"] = tris
			var local := g.get_aabb()
			var corners := []
			for i in 8:
				var c := g.global_transform * local.get_endpoint(i)
				corners.append([snappedf(c.x, 0.01), snappedf(c.z, 0.01)])
			entry["obb_xz"] = corners
		if role in ["walkable", "drivable"] and g is MeshInstance3D and (g as MeshInstance3D).mesh is BoxMesh:
			var size := ((g as MeshInstance3D).mesh as BoxMesh).size
			entry["box_size"] = _v3(size)
			entry["box_origin"] = _v3(g.global_position)
			entry["box_axis_x"] = _v3(g.global_transform.basis.x.normalized())
		nodes.append(entry)
	var entrances := []
	for e: Dictionary in world.building_entrances():
		entrances.append({"name": e.get("name", ""), "osm_way": e.get("osm_way", 0), "threshold": _v3(e["threshold"]),
			"outside": _v3(e["outside"])})
	var landmarks := []
	for m: Dictionary in world.landmark_markers():
		var lm := {}
		for k in m:
			lm[k] = _v3(m[k]) if m[k] is Vector3 else str(m[k])
		landmarks.append(lm)
	var roads := []
	for r: PackedVector3Array in world.get("_roads"):
		roads.append(_path(r))
	var shelter := world.get_node_or_null("StPetersStopPlatform") as Node3D
	var out := {
		"godot": Engine.get_version_info()["string"], "headless": DisplayServer.get_name() == "headless",
		"faces_available": faces_available,
		"road_names": World.ROAD_NAMES, "road_widths": World.ROAD_WIDTHS, "sidewalk_width": World.SIDEWALK_WIDTH,
		"roads": roads, "gully": _path(world.get("_gully")),
		"arrival": _v3(world.arrival_position()), "stop_pin": _v3(world.facility_markers()[0]["position"]),
		"shelter": _v3(shelter.global_position) if shelter else null, "st_peters_front": _v3(World.ST_PETERS_FRONT),
		"entrances": entrances, "landmarks": landmarks, "nodes": nodes,
	}
	if l5:
		var dressing := GDScript.new()
		dressing.source_code = FileAccess.get_file_as_string(DRESSING)
		if dressing.reload() != OK:
			push_error("dressing failed to compile")
			quit(3)
			return
		out["l5_counts"] = dressing.call("apply", world)
		await physics_frame
		out["l5_verify"] = dressing.call("verify", world)
		var space := world.get_world_3d().direct_space_state
		var dressing_root := world.get_node("HillRoadReferenceDressing")
		for label: String in ["StreetTreeTrunks", "StreetTreeCanopy", "RooftopWaterTanks", "MonsoonTarpaulins"]:
			var mmi := dressing_root.get_node(label) as MultiMeshInstance3D
			var mm := mmi.multimesh
			var items := []
			for i in mm.instance_count:
				var t := mm.get_instance_transform(i)
				var item := {"origin": _v3(t.origin), "bx": _v3(t.basis.x), "by": _v3(t.basis.y), "bz": _v3(t.basis.z)}
				if label == "RooftopWaterTanks":
					var bottom := t.origin - t.basis.y * 0.5
					item["bottom_y"] = snappedf(bottom.y, 0.001)
					item["roof_y_center"] = snappedf(_roof_y(space, bottom.x, bottom.z, bottom.y + 1.0), 0.001)
					var r := t.basis.x.length() * 0.5
					var rim := []
					for k in 8:
						var a := TAU * k / 8.0
						rim.append(snappedf(_roof_y(space, bottom.x + cos(a) * r, bottom.z + sin(a) * r, bottom.y + 1.0), 0.001))
					item["roof_y_rim"] = rim
				elif label == "MonsoonTarpaulins":
					var verts := mm.mesh.get_faces()
					var samples := []
					var seen := {}
					for v in verts:
						var key := "%0.3f,%0.3f" % [v.x, v.z]
						if seen.has(key):
							continue
						seen[key] = true
						var w := t * v
						samples.append([snappedf(w.x, 0.01), snappedf(w.y, 0.001), snappedf(w.z, 0.01),
							snappedf(_roof_y(space, w.x, w.z, w.y + 3.0), 0.001)])
					item["samples"] = samples
				items.append(item)
			out["l5_" + label] = items
	var path := (get_script() as Script).resource_path.get_base_dir().path_join("model_dump%s.json" % ("_l5" if l5 else ""))
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(JSON.stringify(out))
	file.close()
	print("DUMP %s nodes=%d faces=%s" % [path, nodes.size(), faces_available])
	quit(0)
