extends Node
## Pictures of the walking view: -- out_prefix chapter x,z,yaw[,seconds of walking] ...


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var g: Game = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	g.saving = false
	add_child(g)
	await get_tree().create_timer(0.8).timeout
	g.ui.chosen.emit("ch" + a[1])
	while not g.player.enabled:
		if g.in_scene:
			g.skipping = true
		await get_tree().process_frame
	await get_tree().create_timer(0.7).timeout
	for i in range(2, a.size()):
		var v := a[i].split_floats(",")
		g.player.put(Vector3(v[0], 0.13 if v[0] < -3.75 and v[1] > 0.3 and v[1] < 7 and v[0] > -5 else 0.0, v[1]), deg_to_rad(v[2]))
		await get_tree().create_timer(0.35).timeout
		if v.size() > 3:
			g.ui.auto_stick = Vector2(0, -1)
			await get_tree().create_timer(v[3]).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s_%02d.jpg" % [a[0], i], 0.9)
		g.ui.auto_stick = Vector2.ZERO
	print("OUT fps ", Engine.get_frames_per_second(), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	get_tree().quit()
