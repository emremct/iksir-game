extends Node3D
## Poses the cast for the strips of the cartoon magazine; art/make_comics.py turns the pictures into ink: -- out_dir

const SHOTS := [
	["cafer:scold:onur:slouch", "a"], ["cafer:shock:onur:shrug", "b"],
	["sedat:write:burak:folded", "a"], ["sedat:facepalm:burak:point_up", "b"],
	["hazal:offer_both:kantinci:folded", "a"], ["hazal:shock:kantinci:shrug", "b"],
]


func _ready() -> void:
	var out := OS.get_cmdline_user_args()[0]
	get_window().size = Vector2i(1280, 960)
	var e := WorldEnvironment.new()
	e.environment = Environment.new()
	e.environment.background_mode = Environment.BG_COLOR
	e.environment.background_color = Color(0, 1, 0)
	add_child(e)
	var c := Camera3D.new()
	c.fov = 34.0
	add_child(c)
	c.make_current()
	for i in SHOTS.size():
		var q: PackedStringArray = (SHOTS[i][0] as String).split(":")
		var two: Array[Actor] = []
		for k in 2:
			var a := Actor.create(q[k * 2])
			add_child(a)
			a.position = Vector3(-0.52 + k * 1.04, 0, 14.0 + 0.0)
			a.rotation.y = 0.75 if k == 0 else -0.75
			a.pose(q[k * 2 + 1], 100.0)
			a.mood = [-1.0, 0.3, 1.0, 0.6][k + (2 if SHOTS[i][1] == "b" else 0)]
			a.smile = [-0.7, 0.0, -0.5, 0.9][k + (2 if SHOTS[i][1] == "b" else 0)]
			two.append(a)
		two[0].gaze = two[1]
		two[1].gaze = two[0]
		c.position = Vector3(0, 1.32, 17.05 if SHOTS[i][1] == "a" else 16.65)
		c.look_at(Vector3(0, 1.36, 14.0))
		for f in 60:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/c%d.png" % [out, i])
		for a in two:
			a.queue_free()
		await get_tree().process_frame
	get_tree().quit()
