extends Node
## Runs the game from a chapter and takes a picture every few seconds: -- out_prefix chapter interval count [auto] [speed=1] [after=0] [until=game]


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var g: Game = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	g.saving = false
	add_child(g)
	await get_tree().create_timer(1.0).timeout
	var ch := int(a[1])
	for q in a:
		if q.begins_with("speed="):
			g.speed_up = float(q.substr(6))
			Engine.time_scale = g.speed_up
			g.speed_up = 1.0
	if ch > 0:
		g.ui.chosen.emit("ch%d" % ch)
	for q in a: # after=30: hurry through the first seconds
		if q.begins_with("after="):
			var was := Engine.time_scale
			Engine.time_scale = 6.0
			var e := 0.0
			while e < float(q.substr(6)):
				await get_tree().process_frame
				e += get_process_delta_time()
				_auto(g)
			Engine.time_scale = was
	for q in a: # until=mayo_game: hurry until this small game opens
		if q.begins_with("until="):
			var was := Engine.time_scale
			Engine.time_scale = 6.0
			var there := false
			while not there:
				await get_tree().process_frame
				for n in g.get_children():
					if n is MiniGame and n.board.is_inside_tree() and (n.get_script() as Script).resource_path.contains(q.substr(6)):
						there = true
						n.auto = false
				if not there:
					_auto(g)
			Engine.time_scale = was
	for q in a: # beg=zeynep: chapter 6, Onur asks her from an awkward angle
		if q.begins_with("beg="):
			var who := q.substr(4)
			while not (g.player.enabled and g.story.have.has("money")):
				g.skipping = g.in_scene
				await get_tree().process_frame
			g.skipping = false
			g.player.put((g.people[who] as Node3D).global_position + Vector3(0.9, 0, 0.5), 0.0)
			await get_tree().process_frame
			g.story._beg(who)
	for i in int(a[3]):
		var t := 0.0
		while t < float(a[2]):
			await get_tree().process_frame
			t += get_process_delta_time()
			if "auto" in a:
				_auto(g)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s_%02d.jpg" % [a[0], i], 0.9)
	print("OUT fps ", Engine.get_frames_per_second(), " ch ", g.reached)
	get_tree().quit()


func _auto(g: Game) -> void:
	Bot.tick(g)
