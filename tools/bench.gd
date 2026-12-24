extends Node3D
## Frame time of the back corner with the three boys: -- [room] [people] [freeze]: which parts are drawn the old way


func _ready() -> void:
	var arg := OS.get_cmdline_user_args()
	Actor.cartoon = "room" in arg
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	add_child(World.new())
	Actor.cartoon = "people" in arg
	var c := Camera3D.new()
	add_child(c)
	c.make_current()
	var who := ["emre", "onur", "omer"]
	for i in 3:
		var p := Actor.create(who[i])
		add_child(p)
		p.position = Vector3(1.6 + i * 0.75, 0, 4.4)
		p.rotation.y = PI * 1.25
		p.pose("idle", 100.0)
		p.gaze = c
		if "nolight" in arg:
			p.mats.clear()
		if "wiggle" in arg:
			_who.append(p)
		if "freeze" in arg:
			p.settle()
			p.process_mode = Node.PROCESS_MODE_DISABLED
		for a in arg:
			if a.begins_with("no_"):
				_drop(p, a.trim_prefix("no_"))
	var out := []
	for v: Array in [["near", 1.7, 1.25], ["wide", 4.6, 1.7]]:
		c.fov = 40.0
		c.position = Vector3(2.35 - v[1] * 0.7, v[2], 4.4 - v[1] * 0.7)
		c.look_at(Vector3(2.35, 1.2, 4.4))
		for k in 60:
			await get_tree().process_frame
		var t := Time.get_ticks_usec()
		var n := 0
		while Time.get_ticks_usec() - t < 2500000:
			await get_tree().process_frame
			n += 1
		out.append("%s %.2f ms, %d k points, %d draws" % [v[0] + " script %.2f," % (Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0), (Time.get_ticks_usec() - t) / 1000.0 / n, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
	print("BENCH ", OS.get_cmdline_user_args(), out)
	get_tree().quit()


var _who: Array[Actor] = []


func _process(_dt: float) -> void:
	for p in _who: # bends the meshes without the script that thinks about it
		p.skel.set_bone_pose_rotation(0, Quaternion(Vector3.UP, sin(Time.get_ticks_msec() * 0.003) * 0.05))


func _drop(p: Node, surface: String) -> void:
	for m: MeshInstance3D in p.find_children("*", "MeshInstance3D", true, false):
		if surface == "all":
			m.visible = false
		for i in m.mesh.get_surface_count():
			var k := m.mesh.surface_get_material(i)
			if k and k.resource_name.begins_with(surface):
				var none := StandardMaterial3D.new()
				none.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				none.albedo_color.a = 0.0
				m.set_surface_override_material(i, none)
