extends Node3D
## Portraits: -- outdir name=who:pose:angle:distance:height[:x,z[:talk]] ...


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	add_child(World.new())
	var c := Camera3D.new()
	add_child(c)
	c.make_current()
	for i in range(1, a.size()):
		var nq := a[i].split("=")
		var q := nq[1].split(":")
		var p := Actor.create(q[0])
		add_child(p)
		var at := q[5].split_floats(",") if q.size() > 5 else PackedFloat64Array([-0.6, 3.6])
		p.position = Vector3(at[0], 0, at[1])
		p.rotation.y = PI * 0.5
		var h := float(q[4])
		var ang := p.rotation.y + deg_to_rad(float(q[2]))
		var d := float(q[3])
		c.fov = 24.0 if d < 3.0 else 34.0
		c.position = p.position + Vector3(sin(ang) * d, h, cos(ang) * d)
		c.look_at(p.position + Vector3(0, h - 0.02, 0))
		p.pose(q[1], 100.0)
		p.gaze = c
		p.settle()
		if q.size() > 6:
			p.words = "aaoeaaoeaa"
			p.say([0.7, 0.9, 0.8, 0.9, 0.8, 0.9, 0.8, 0.9, 0.7, 0.9, 0.8, 0.9, 0.8, 0.9, 0.7, 0.9, 0.8, 0.9, 0.8, 0.9])
		for k in 14:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s/%s.jpg" % [a[0], nq[0]], 0.93)
		p.queue_free()
	get_tree().quit()
