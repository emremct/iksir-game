extends Node3D
## Frame time of the school yard (with the rows) and the evening street: -- [old] for the drawn style


func _ready() -> void:
	Actor.cartoon = "old" in OS.get_cmdline_user_args()
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var w := World.new()
	add_child(w)
	var c := Camera3D.new()
	c.far = 500.0
	c.fov = 50.0
	add_child(c)
	c.make_current()
	var people: Array[Actor] = []
	for n in ["omer", "onur", "emre", "cafer", "hazal"]:
		var p := Actor.create(n)
		add_child(p)
		p.pose("idle", 100.0)
		people.append(p)
	var rows := Node3D.new()
	add_child(rows)
	var light := Look.light_at(Vector3(-6, 0, 13))
	var i := 0
	for k: String in ["hazal", "recep", "kiz", "oglan", "burak"]:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = Props.mesh(("crowd_" if Actor.cartoon else "rcrowd_") + k)
		mm.instance_count = 6
		for j in 6:
			mm.set_instance_transform(j, Transform3D(Basis(), Vector3(-8.2 + i % 4 * 1.35, 0, 10.1 + i / 4 * 0.98)))
			i += 1
		for s in mm.mesh.get_surface_count():
			var part := mm.mesh.surface_get_material(s).resource_name.get_slice(".", 0)
			var m := Look.material("eye" if part == "eyes" else "actor") if Actor.cartoon else Actor.cloth_of(k, part)
			Look.apply_light([m], light)
			mm.mesh.surface_set_material(s, m)
		var node := MultiMeshInstance3D.new()
		node.multimesh = mm
		rows.add_child(node)
	for j in 5:
		people[j].position = Vector3(-3 + j * 0.8, 0, 15)
	await _measure("yard", c, Vector3(4, 1.7, 21), Vector3(-6, 1.4, 11))
	rows.visible = false
	w.show_street(true)
	for j in 5:
		people[j].position = Look.STREET + Vector3(j * 0.7 - 1.4, SmokeGame.ground(20.0), -20)
	await _measure("street", c, Look.STREET + Vector3(0, SmokeGame.ground(15.0) + 1.7, -15), Look.STREET + Vector3(0, SmokeGame.ground(40.0) + 2, -40))
	get_tree().quit()


func _measure(what: String, c: Camera3D, from: Vector3, to: Vector3) -> void:
	c.position = from
	c.look_at(to)
	for k in 90:
		await get_tree().process_frame
	var t := Time.get_ticks_usec()
	var n := 0
	while Time.get_ticks_usec() - t < 3000000:
		await get_tree().process_frame
		n += 1
	print("BENCH %s %s %.2f ms, %d k points, %d draws" % ["old" if Actor.cartoon else "new", what, (Time.get_ticks_usec() - t) / 1000.0 / n, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
