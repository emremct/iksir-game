extends Node3D
## Pictures of the evening street, with people for scale: -- out_dir name:x,y,z:tx,ty,tz[:fov] ... (metres from the street's own origin)


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var w := World.new()
	add_child(w)
	w.show_street(true)
	var i := 0
	for n in ["omer", "onur", "emre", "guzin", "sedat", "cafer"]:
		var p := Actor.create(n)
		add_child(p)
		var m := 2.0 if i < 3 else 60.0
		p.position = Look.STREET + Vector3((i % 3) * 0.8 - 0.8, SmokeGame.ground(m), -m)
		p.rotation.y = 0.0
		p.pose("smoke" if n == "onur" else "slouch", 100.0)
		i += 1
	var c := Camera3D.new()
	c.far = 500.0
	add_child(c)
	c.make_current()
	for s in a.slice(1):
		if s.begins_with("time="):
			w.sky.current_time = float(s.substr(5))
			continue
		var q := s.split(":")
		var p := q[1].split_floats(",")
		var t := q[2].split_floats(",")
		c.fov = float(q[3]) if q.size() > 3 else 55.0
		c.position = Look.STREET + Vector3(p[0], p[1], p[2])
		c.look_at(Look.STREET + Vector3(t[0], t[1], t[2]))
		for k in 30:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(a[0] + "/" + q[0] + ".jpg", 0.9)
	print("OUT draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	get_tree().quit()
