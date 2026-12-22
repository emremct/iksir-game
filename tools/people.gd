extends Node3D
## Pose sheets of the characters: -- out.jpg who:pose[:vanish] ...


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var w := World.new()
	add_child(w)
	var n := a.size() - 1
	var c := Camera3D.new()
	c.fov = 30.0
	add_child(c)
	var where := Vector3(1.5, 0, 14) if not a[0].contains("in_") else Vector3(2, 0, -1.6)
	for i in n:
		var q := a[i + 1].split(":")
		var p := Actor.create(q[0])
		add_child(p)
		p.position = where + Vector3((i - (n - 1) / 2.0) * 1.25, 0, 0)
		if q[1] == "walk":
			p.speed = 1.6
		elif q[1] == "run":
			p.speed = 4.0
		elif q[1] == "talk":
			p.say([0.7, 0.9, 0.8, 0.9, 0.8, 0.9, 0.8, 0.9, 0.7, 0.9, 0.8, 0.9, 0.8, 0.9, 0.7, 0.9, 0.8, 0.9, 0.8, 0.9, 0.8, 0.9, 0.8, 0.9])
		else:
			p.pose(q[1], 100.0)
		p.gaze = c
		if q.size() > 2:
			p.vanish = float(q[2])
	var close := a[0].contains("close")
	c.position = where + Vector3(0, 1.25 if not close else 1.58, 0) + (Vector3(1.5, 0.3, 6.6) if where.z > 0 else Vector3(-9.5, 0.4, 0.3)) * (n / 5.0) * (0.42 if close else 1.0)
	c.look_at(where + Vector3(0, 0.9 if not close else 1.5, 0))
	if where.z < 0:
		for p in get_children():
			if p is Actor:
				p.position = where + Vector3(0, 0, (p.position.x - where.x) * 0.5)
				p.rotation.y = -PI / 2
	c.make_current()
	for i in 40:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(a[0], 0.92)
	get_tree().quit()
