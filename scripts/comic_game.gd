class_name ComicGame
extends MiniGame
## The cartoon magazine: one balloon in every strip is empty. Which joke makes the back row laugh?

const STRIPS := [
	{"title": "MÜDÜR BEY", "first": "Saçını ne zaman keseceksin?", "ask": ["Yarın hocam.", "Siz ne zaman uzatacaksınız hocam?", "Berber beni görünce kaçıyor."], "fun": [0, 2, 1]},
	{"title": "MATEMATİK", "first": "x'i bulun!", "ask": ["Buldum hocam. Tahtada, sağda duruyor.", "Dün buradaydı.", "Bulamadım."], "fun": [2, 1, 0]},
	{"title": "KANTİN", "first": "Abi, bu sosislinin içinde sosis yok!", "ask": ["Pardon.", "O yüzden ucuz.", "Kedi dilinde kedi var mı?"], "fun": [0, 1, 2]},
]

var _i := 0
var _said := ""
var _in := 0.0
var _laughs := 0
var _tex: Texture2D


func _page() -> Rect2:
	var s := board.size
	var h := s.y - 268.0
	var w := minf((h - 74.0) / 0.75 * 2.0 + 60.0, s.x - 60.0)
	return Rect2((s.x - w) / 2, 14.0 + (1.0 - _in) * 700.0, w, h)


func paint() -> void:
	var r := _page()
	board.draw_rect(Rect2(Vector2.ZERO, board.size), Color(UI.INK, 0.62 * _in))
	board.draw_style_box(g.ui._box(Color(0, 0, 0, 0.35), 6), Rect2(r.position + Vector2(8, 10), r.size))
	board.draw_style_box(g.ui._box(Color("f3ead2"), 5), r)
	var s: Dictionary = STRIPS[_i]
	text("SİVRİ DİL", r.position + Vector2(24, 42), 27, Color("c8202a"), -1, 0)
	text(s.title, r.position + Vector2(0, 42), 27, UI.INK, r.size.x, 0)
	text("%d / 3" % (_i + 1), r.position + Vector2(r.size.x - 84, 40), 22, Color("8a7a60"), -1, 0)
	var w := (r.size.x - 60.0) / 2.0
	for k in 2:
		var p := Rect2(r.position + Vector2(20 + k * (w + 20), 56), Vector2(w, w * 0.75))
		if _tex:
			board.draw_texture_rect_region(_tex, p, Rect2(k * 640, _i * 480, 640, 480))
		board.draw_rect(p, UI.INK, false, 4.0)
		var t: String = s.first if k == 0 else _said
		_balloon(p, t if t != "" else "?", k == 1)


func _balloon(p: Rect2, t: String, right: bool) -> void:
	var f := g.ui._bold
	var px := 23
	var lines: Array[String] = [""]
	for w in t.split(" "):
		if f.get_string_size(lines[-1] + w, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > p.size.x * 0.60:
			lines.append("")
		lines[-1] += w + " "
	var wide := 60.0
	for l in lines:
		wide = maxf(wide, f.get_string_size(l.strip_edges(), HORIZONTAL_ALIGNMENT_LEFT, -1, px).x)
	var b := Rect2(p.position + Vector2(12, 10), Vector2(wide + 34, lines.size() * 28 + 16))
	if right:
		b.position.x = p.end.x - b.size.x - 12
	var tail := b.position + Vector2(b.size.x * (0.35 if not right else 0.65), b.size.y - 3)
	var tip := Vector2(p.position.x + p.size.x * (0.30 if not right else 0.70), minf(b.end.y + 34, p.end.y - 40))
	for o: float in [4.0, 0.0]:
		var c := UI.INK if o > 0.0 else Color.WHITE
		board.draw_style_box(g.ui._box(c, 20), b.grow(o))
		board.draw_colored_polygon([tail + Vector2(-13 - o, 0), tail + Vector2(13 + o, 0), tip + Vector2(0, o * 2.0)], c)
	for i in lines.size():
		text(lines[i].strip_edges(), Vector2(b.position.x, b.position.y + 31 + i * 28), px, UI.INK, b.size.x, 0)


func play() -> int:
	_tex = load("res://assets/textures/comic.jpg")
	open()
	g.ui.pause_button(false)
	Sound.fx("page")
	var t := create_tween()
	t.tween_method(func(k: float) -> void:
		_in = k
		board.queue_redraw(), 0.0, 1.0, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	await t.finished
	for i in STRIPS.size():
		_i = i
		_said = ""
		board.queue_redraw()
		var a: int = await g.ui.ask(STRIPS[i].ask)
		_said = STRIPS[i].ask[maxi(a, 0)]
		board.queue_redraw()
		Sound.fx("pencil")
		await pause(0.7)
		var fun: int = STRIPS[i].fun[maxi(a, 0)]
		_laughs += fun
		if fun == 2:
			Sound.fx("laugh", 2.0)
		elif fun == 0:
			Sound.fx("wah", -10.0)
		await g.say(["dergi4", "dergi3", "dergi2"][fun], 0.3)
		Sound.fx("page")
	t = create_tween()
	t.tween_method(func(k: float) -> void:
		_in = k
		board.queue_redraw(), 1.0, 0.0, 0.3)
	await t.finished
	close()
	return clampi(int(ceil(_laughs / 2.0)), 1, 3)
