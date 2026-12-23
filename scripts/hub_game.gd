class_name HubGame
extends MiniGame
## Choose one of a few things in the picture by touching it.

var things: Array = [] ## each: id, at, label
var _t := 0.0


func paint() -> void:
	for t: Dictionary in things:
		var p := g.cam.unproject_position(t.at)
		var bob := sin(_t * 3.4 + p.x) * 5.0
		var w := g.ui._bold.get_string_size(t.label, HORIZONTAL_ALIGNMENT_LEFT, -1, 27).x + 44
		var r := Rect2(p.x - w / 2, p.y - 92 + bob, w, 50)
		board.draw_style_box(g.ui._box(UI.INK, 22), r.grow(4))
		board.draw_style_box(g.ui._box(UI.GREEN, 20), r)
		board.draw_colored_polygon([Vector2(p.x - 13, r.end.y - 1), Vector2(p.x + 13, r.end.y - 1), Vector2(p.x, r.end.y + 19)], UI.GREEN)
		text(t.label, Vector2(r.position.x, r.position.y + 34), 27, UI.INK, w, 0)


func play() -> String:
	open()
	while true:
		await frame()
		_t += get_process_delta_time()
		board.queue_redraw()
		if auto:
			close()
			return things[0].id
		if tapped():
			var near := 125.0
			var id := ""
			for t: Dictionary in things:
				var p := g.cam.unproject_position(t.at)
				var d := minf(p.distance_to(at), (p - Vector2(0, 68)).distance_to(at))
				if d < near:
					near = d
					id = t.id
			if id != "":
				Sound.fx("click", -4.0)
				close()
				return id
	return ""
