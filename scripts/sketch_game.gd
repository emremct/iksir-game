class_name SketchGame
extends MiniGame
## Drawing Cafer on squared paper: follow the faint lines or do whatever you like. The picture goes up on the wall.

const W := 512
const H := 384
const COLORS := ["232a3a", "c8323a", "2f6fd0", "8a5a32", "e8b830"]
const FILE := "user://resim.png"

var image: Image
var tex: ImageTexture
var _guide: Array[PackedVector2Array] = []
var _dots: Array[Vector2] = []
var _hit: Array[bool] = []
var _color := 0
var _brush: Array[Image] = []
var _dot: ImageTexture
var _seen := ""
var _last := Vector2.INF
var _open := false
var _done := false
var _in := 0.0
var _scratch := 0.0


func _init() -> void:
	super()
	image = Image.create(W, H, false, Image.FORMAT_RGBA8)
	image.fill(Color("f7f3e6"))
	for x in range(16, W, 24):
		image.fill_rect(Rect2i(x, 0, 1, H), Color("d5e0ea"))
	for y in range(12, H, 24):
		image.fill_rect(Rect2i(0, y, W, 1), Color("d5e0ea"))
	tex = ImageTexture.create_from_image(image)
	for c: String in COLORS:
		var b := Image.create(9, 9, false, Image.FORMAT_RGBA8)
		for x in 9:
			for y in 9:
				b.set_pixel(x, y, Color(Color(c), clampf(4.2 - Vector2(x - 4, y - 4).length(), 0.0, 1.0) * 0.8))
		_brush.append(b)
	var b := Image.create(12, 12, false, Image.FORMAT_RGBA8)
	for x in 12:
		for y in 12:
			b.set_pixel(x, y, Color(1, 1, 1, clampf(5.8 - Vector2(x - 5.5, y - 5.5).length(), 0.0, 1.0)))
	_dot = ImageTexture.create_from_image(b)
	_make_guide()


## Cafer, as seen from the back row.
func _make_guide() -> void:
	var arc := func(cx: float, cy: float, rx: float, ry: float, a: float, b: float) -> PackedVector2Array:
		var p := PackedVector2Array()
		for i in 25:
			var t := deg_to_rad(lerpf(a, b, i / 24.0))
			p.append(Vector2(cx + rx * cos(t), cy + ry * sin(t)))
		return p
	_guide = [
		arc.call(256, 180, 92, 112, 0, 360), # head
		arc.call(158, 186, 18, 28, 60, 300), arc.call(354, 186, 18, 28, -120, 120), # ears
		PackedVector2Array([Vector2(166, 150), Vector2(172, 96), Vector2(210, 62), Vector2(256, 84), Vector2(302, 62), Vector2(340, 96), Vector2(346, 150)]), # hair
		PackedVector2Array([Vector2(184, 134), Vector2(238, 158)]), PackedVector2Array([Vector2(328, 134), Vector2(274, 158)]), # cross eyebrows
		arc.call(216, 172, 15, 11, 0, 360), arc.call(296, 172, 15, 11, 0, 360), # eyes
		PackedVector2Array([Vector2(252, 174), Vector2(236, 214), Vector2(256, 224), Vector2(276, 214)]), # nose
		PackedVector2Array([Vector2(196, 250), Vector2(224, 232), Vector2(256, 238), Vector2(288, 232), Vector2(316, 250), Vector2(286, 252), Vector2(256, 246), Vector2(226, 252), Vector2(196, 250)]), # moustache
		arc.call(256, 278, 30, 11, 190, 350), # mouth
		PackedVector2Array([Vector2(204, 280), Vector2(172, 318), Vector2(110, 372)]), PackedVector2Array([Vector2(308, 280), Vector2(340, 318), Vector2(402, 372)]), # shoulders
		PackedVector2Array([Vector2(256, 304), Vector2(238, 322), Vector2(256, 372), Vector2(274, 322), Vector2(256, 304)]), # tie
	]
	for l in _guide:
		for i in l.size() - 1:
			var n := maxi(1, int(l[i].distance_to(l[i + 1]) / 14.0))
			for k in n:
				_dots.append(l[i].lerp(l[i + 1], k / float(n)))
	_hit.resize(_dots.size())
	_hit.fill(false)


func covered() -> float:
	return _hit.count(true) / float(_hit.size())


func _paper() -> Rect2:
	var s := board.size
	var h := s.y - 116.0
	var w := h * W / H
	return Rect2((s.x - w) / 2 - 80, 86 + (1.0 - _in) * 700.0, w, h)


func _pot(i: int) -> Vector2:
	var r := _paper()
	return Vector2(r.end.x + 78, r.position.y + 44 + i * 86)


func _done_at() -> Rect2:
	var r := _paper()
	return Rect2(r.end.x + 16, r.end.y - 74, 170, 66)


func paint() -> void:
	board.draw_rect(Rect2(Vector2.ZERO, board.size), Color(UI.INK, 0.62 * _in))
	var r := _paper()
	board.draw_style_box(g.ui._box(Color(0, 0, 0, 0.4), 6), Rect2(r.position + Vector2(8, 10), r.size))
	board.draw_texture_rect(tex, r, false)
	var k := r.size.x / W
	for i in _dots.size():
		if not _hit[i]:
			board.draw_texture_rect(_dot, Rect2(r.position + _dots[i] * k - Vector2(3, 3), Vector2(6, 6)), false, Color(0.35, 0.5, 0.75, 0.6)) # one texture: one draw call for all
	for i in COLORS.size():
		var p := _pot(i)
		board.draw_circle(p, 38 if i == _color else 31, UI.PAPER, true, -1, true)
		board.draw_circle(p, 31 if i == _color else 26, Color(COLORS[i]), true, -1, true)
	var b := _done_at()
	board.draw_style_box(g.ui._box(UI.GREEN if covered() > 0.25 else Color(0.5, 0.55, 0.6), 24), b)
	text("Bitti", b.position + Vector2(0, 44), 31, UI.INK, b.size.x, 0)


## Everything the finger passed since the last look, in the colour it had then.
func _draw_trail() -> void:
	if not _open:
		return # the paper is still sliding in: keep the line for when it lies still
	var r := _paper()
	for q in trail:
		if not r.has_point(q):
			_last = Vector2.INF
			continue
		var p := (q - r.position) * W / r.size.x
		if _last == Vector2.INF:
			stroke(p, p)
		elif _last != p:
			stroke(_last, p)
			_scratch += _last.distance_to(p)
			if _scratch > 60.0:
				_scratch = 0.0
				Sound.fx("pencil", -4.0, randf_range(0.85, 1.2))
		_last = p
	trail.clear()


func touched(p: Vector2) -> void:
	if not down:
		_draw_trail()
		trail.append(Vector2(-9999, -9999))
	for i in COLORS.size():
		if p.distance_to(_pot(i)) < 44.0:
			_color = i
			Sound.fx("tab", -6.0)
			board.queue_redraw()
	if _done_at().grow(8).has_point(p):
		if covered() > 0.25:
			_done = true
		else:
			g.ui.hint("Biraz daha çiz", 1.2, 0.02)


func stroke(a: Vector2, b: Vector2) -> void:
	var n := maxi(1, int(a.distance_to(b) / 1.6))
	for i in n:
		var p := a.lerp(b, (i + 1) / float(n)) + Vector2(randf_range(-0.4, 0.4), randf_range(-0.4, 0.4))
		image.blend_rect(_brush[_color], Rect2i(0, 0, 9, 9), Vector2i(p) - Vector2i(4, 4))
	for d in _dots.size():
		if not _hit[d] and _dots[d].distance_squared_to(Geometry2D.get_closest_point_to_segment(_dots[d], a, b)) < 150.0:
			_hit[d] = true
	tex.update(image)


## Returns how much of Cafer can be recognised (0 to 1).
func play() -> float:
	open()
	Input.use_accumulated_input = false # quick curves keep their corners
	Sound.fx("page")
	var t := create_tween()
	t.tween_method(func(k: float) -> void:
		_in = k
		board.queue_redraw(), 0.0, 1.0, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	await t.finished
	g.ui.hint("Parmağınla çiz. Noktaları izle ya da içinden geleni yap!", 5.0, 0.02)
	_open = true
	var told := false
	var line := 0
	while not _done:
		await frame()
		if auto:
			for i in _guide[line].size() - 1:
				stroke(_guide[line][i], _guide[line][i + 1])
			line += 1
			_done = line >= _guide.size()
		_draw_trail()
		if not down:
			_last = Vector2.INF
		if not told and covered() > 0.9:
			told = true
			Sound.fx("ding", -4.0)
			g.ui.hint("Harika! Hazırsan Bitti'ye dokun.", 3.0, 0.02)
		var now := "%s %d %d %s" % [_last, _color, line, board.size]
		if now != _seen:
			_seen = now
			board.queue_redraw()
	Sound.fx("fanfare", -8.0)
	if g.saving:
		image.save_png(FILE)
	await pause(0.4)
	Input.use_accumulated_input = true
	close()
	return covered()
