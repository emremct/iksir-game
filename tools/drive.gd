extends Node
## Runs the game from a chapter and takes a picture every few seconds: -- out_prefix chapter interval count [auto] [speed=1]


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var g: Game = (load("res://scenes/main.tscn") as PackedScene).instantiate()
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
