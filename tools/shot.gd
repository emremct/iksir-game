extends Node3D
## Takes pictures of the world from given points: -- out_dir name:x,y,z:tx,ty,tz[:fov] ...


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var w := World.new()
	add_child(w)
	var c := Camera3D.new()
	c.far = 400.0
	c.near = 0.05
	add_child(c)
	c.make_current()
	for i in 6:
		await get_tree().process_frame
	for s in a.slice(1):
		var q := s.split(":")
		var p := q[1].split_floats(",")
		var t := q[2].split_floats(",")
		c.fov = float(q[3]) if q.size() > 3 else 65.0
		c.position = Vector3(p[0], p[1], p[2])
		c.look_at(Vector3(t[0], t[1], t[2]))
		for i in 4:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(a[0] + "/" + q[0] + ".jpg", 0.9)
	print("fps ", Engine.get_frames_per_second(), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	get_tree().quit()
