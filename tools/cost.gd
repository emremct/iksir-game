extends Node
## Measures CPU time per frame while walking in chapter 2, switching parts off one at a time.


func _measure(what: String) -> void:
	for i in 10:
		await get_tree().process_frame
	var t := 0.0
	var r := 0.0
	var n := 150
	for i in n:
		await get_tree().process_frame
		t += Performance.get_monitor(Performance.TIME_PROCESS)
		r += RenderingServer.get_frame_setup_time_cpu() + RenderingServer.viewport_get_measured_render_time_cpu(get_viewport().get_viewport_rid())
	print("OUT %-28s process %.2f ms  render %.2f ms" % [what, t / n * 1000.0, r / n])


func _ready() -> void:
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	var g: Game = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	add_child(g)
	await get_tree().create_timer(0.8).timeout
	var ch := "ch2" if OS.get_cmdline_user_args().is_empty() else "ch" + OS.get_cmdline_user_args()[0]
	g.ui.chosen.emit(ch)
	while not g.player.enabled:
		g.skipping = g.in_scene
		await get_tree().process_frame
	await get_tree().create_timer(1.0).timeout
	await _measure("all")
	for a: Actor in g.people.values():
		a.set_process(false)
	await _measure("no actor animation")
	for s in g.world.find_children("*", "Node", true, false):
		if s.is_processing() and s.get_script():
			print("OUT   processing in world: ", s.name, " ", s.get_script().resource_path)
			s.set_process(false)
		if s.is_physics_processing():
			print("OUT   physics in world: ", s.name)
			s.set_physics_process(false)
	await _measure("no world scripts")
	g.ui.set_process(false)
	await _measure("no ui script")
	g.player.set_process(false)
	await _measure("no player")
	for s in g.find_children("*", "", true, false):
		if s is PhantomCamera3D or s is PhantomCameraHost:
			s.set_process(false)
			s.set_physics_process(false)
	PhantomCameraManager.set_process(false)
	await _measure("no phantom camera")
	g.set_process(false)
	await _measure("no game script")
	g.ui.visible = false
	await _measure("no ui drawing")
	get_tree().quit()
