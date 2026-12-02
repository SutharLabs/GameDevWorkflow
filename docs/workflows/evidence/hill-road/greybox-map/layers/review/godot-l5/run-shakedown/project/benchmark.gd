extends SceneTree
## Measure the day GLB in a standalone rendered window with the prototype's Low MSAA setting.

const SAMPLE_COUNT := 240
const WARMUP_COUNT := 60
const WINDOW_SIZE := Vector2i(1280, 720)
const VIEWS := [
	{"id": "st-peters-hill-road", "from": Vector3(-8.97, 2.5, -421.77), "to": Vector3(40.97, 6.0, -419.29)},
	{"id": "st-andrews-gate", "from": Vector3(-55.88, 2.5, 76.8), "to": Vector3(-54.79, 4.25, 126.79)},
	{"id": "vaidya-fence-gate", "from": Vector3(255.41, 1.8, -423.14), "to": Vector3(276.02, 9.27, -468.69)},
	{"id": "hill-road-sweep", "from": Vector3(3.5, 1.72, -370.0), "to": Vector3(15.0, 1.72, -319.0),
		"end_from": Vector3(14.5, 1.72, -292.0), "end_to": Vector3(12.0, 1.72, -240.0)}
]

var _camera: Camera3D
var _output: String


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	_output = OS.get_environment("AMG_GODOT_L5_REPORT_DIR")
	var asset := OS.get_environment("AMG_GODOT_L5_GLB")
	if _output.is_empty() or not DirAccess.dir_exists_absolute(_output) or not FileAccess.file_exists(asset):
		push_error("Run the benchmark through run.ps1.")
		quit(2)
		return
	if DisplayServer.get_name() == "headless":
		push_error("A rendered Godot run is required.")
		quit(2)
		return

	root.size = WINDOW_SIZE
	root.msaa_3d = Viewport.MSAA_DISABLED
	root.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	root.scaling_3d_scale = 1.0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var import_begin := Time.get_ticks_usec()
	var scene := _import_glb(asset)
	if scene == null:
		quit(3)
		return
	root.add_child(scene)
	var import_ms := (Time.get_ticks_usec() - import_begin) / 1000.0
	var daylight := preload("res://district_daylight.gd").new()
	daylight.minutes_per_second = 0.0
	root.add_child(daylight)
	_camera = Camera3D.new()
	_camera.far = 1200.0
	_camera.fov = 65.0
	root.add_child(_camera)
	_camera.make_current()

	var reports: Dictionary = {}
	for view: Dictionary in VIEWS:
		reports[view["id"]] = await _measure(view)

	var report := {
		"engine": Engine.get_version_info()["string"],
		"os": OS.get_name() + " " + OS.get_version(),
		"cpu": OS.get_processor_name(),
		"gpu": RenderingServer.get_video_adapter_name(),
		"gpu_vendor": RenderingServer.get_video_adapter_vendor(),
		"api": RenderingServer.get_video_adapter_api_version(),
		"renderer": RenderingServer.get_current_rendering_method(),
		"resolution": [root.size.x, root.size.y],
		"viewport": [root.get_visible_rect().size.x, root.get_visible_rect().size.y],
		"msaa_3d": root.msaa_3d,
		"screen_space_aa": root.screen_space_aa,
		"render_scale": root.scaling_3d_scale,
		"vsync_mode": DisplayServer.window_get_vsync_mode(),
		"fps_cap": Engine.max_fps,
		"import_ms": import_ms,
		"focus_at_finish": root.has_focus(),
		"resource_static_peak_bytes": OS.get_static_memory_peak_usage(),
		"views": reports
	}
	var file := FileAccess.open(_output.path_join("frames.json"), FileAccess.WRITE)
	if file == null or not file.store_string(JSON.stringify(report, "  ") + "\n"):
		push_error("Could not write frame report.")
		quit(4)
		return
	file.close()
	print("L5 GLB benchmark complete.")
	quit(0)


func _import_glb(asset: String) -> Node:
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	var error := document.append_from_file(asset, state)
	if error != OK:
		push_error("GLTFDocument could not read the GLB: %s" % error_string(error))
		return null
	return document.generate_scene(state)


func _measure(view: Dictionary) -> Dictionary:
	_place(view, 0.0)
	for i in range(WARMUP_COUNT):
		await RenderingServer.frame_post_draw

	var times := PackedFloat64Array()
	var draws := PackedInt32Array()
	var primitives := PackedInt32Array()
	var unfocused := 0
	var last := Time.get_ticks_usec()
	for i in range(SAMPLE_COUNT):
		_place(view, float(i) / (SAMPLE_COUNT - 1))
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		times.append((now - last) / 1000.0)
		last = now
		draws.append(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
		primitives.append(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		if not root.has_focus():
			unfocused += 1

	var capture := root.get_texture().get_image()
	var status := capture.save_png(_output.path_join(view["id"] + ".png"))
	times.sort()
	draws.sort()
	primitives.sort()
	var p95 := ceili(SAMPLE_COUNT * 0.95) - 1
	var result := {
		"frames": SAMPLE_COUNT,
		"warmup_frames": WARMUP_COUNT,
		"unfocused_frames": unfocused,
		"p50_ms": times[ceili(SAMPLE_COUNT * 0.50) - 1],
		"p95_ms": times[p95],
		"p99_ms": times[ceili(SAMPLE_COUNT * 0.99) - 1],
		"max_ms": times[-1],
		"p95_draw_calls": draws[p95],
		"p95_primitives": primitives[p95],
		"capture_status": status
	}
	print("%s: p95 %.2f ms, p95 draw calls %d" % [view["id"], result["p95_ms"], result["p95_draw_calls"]])
	return result


func _place(view: Dictionary, t: float) -> void:
	if view.has("end_from"):
		_camera.position = (view["from"] as Vector3).lerp(view["end_from"], t)
		_camera.look_at((view["to"] as Vector3).lerp(view["end_to"], t))
	else:
		_camera.position = view["from"]
		_camera.look_at(view["to"])
