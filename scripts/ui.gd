class_name UI
extends CanvasLayer
## Everything drawn on the glass: thumb stick, action button, subtitles, goals, cards, menus. Sizes are for a 720 high screen.

signal tapped
signal acted
signal chosen(id: String)

const INK := Color(0.05, 0.08, 0.13)
const PAPER := Color(1.0, 0.985, 0.94)
const GREEN := Color(0.40, 0.90, 0.58)
const NAMES := {"omer": ["Ömer", Color("9fd4ff")], "onur": ["Onur", Color("ffb08a")], "emre": ["Emre", Color("ffe28a")], "ghost": ["Onur (görünmez)", Color("8df5c0")], "cafer": ["Müdür Cafer", Color("e8c9a4")], "guzin": ["Güzin Hoca", Color("e5b0f0")], "sedat": ["Sedat Hoca", Color("a9e0b0")], "burak": ["Burak", Color("ffdca0")], "crowd": ["Hep birlikte", Color("ffe9b8")], "kantinci": ["Kantinci", Color("b9e3ff")], "hazal": ["Hazal", Color("f7b6d8")], "recep": ["Recep", Color("c9f09a")], "w6": ["Yoldan geçen kadın", Color("ffb3a0")], "n": ["", Color.WHITE]}

var controls := false:
	set(v):
		controls = v
		_stick_id = -1
		_look_id = -1
		_knob = Vector2.ZERO
		_layer.queue_redraw()
var action := "": ## label of the round button, "" hides it
	set(v):
		if v != action:
			action = v
			_layer.queue_redraw()
var marker := Vector2.INF ## where the goal is on the screen
var marker_far := 0.0
var danger := 0.0
var sub_lift := 0.0 ## moves the subtitle up when something stands at the bottom
var asking := 0 ## how many answers are on the screen
var ask_stop := false
var _answer := -1

var _font: Font
var _bold: FontVariation
var _root: Control
var _layer: Control
var _sub: PanelContainer
var _sub_name: Label
var _sub_text: Label
var _goal: PanelContainer
var _goal_text: Label
var _items: HBoxContainer
var _hint: PanelContainer
var _hint_text: Label
var _bars: Array[ColorRect] = []
var _fade: ColorRect
var _skip: Button
var _pause: Button
var _menu: Control
var _turn: Control
var _card: Label
var _stick_id := -1
var _stick_from := Vector2.ZERO
var _knob := Vector2.ZERO
var _look_id := -1
var _drag := Vector2.ZERO
var _typed := 0.0
var _time := 0.0
var _hint_tween: Tween
var _hint_left := 0.0
var _press := 0.0
var _grade: CanvasLayer
var _film: ColorRect
var _film_tween: Tween
var _toast: PanelContainer


func _ready() -> void:
	layer = 5
	process_mode = Node.PROCESS_MODE_ALWAYS
	_font = ThemeDB.fallback_font
	_bold = FontVariation.new()
	_bold.base_font = _font
	_bold.variation_embolden = 0.75
	# the look of an old print lies under the buttons, over the picture
	_grade = CanvasLayer.new()
	_grade.layer = 2
	add_child(_grade)
	_film = ColorRect.new()
	_film.material = Look.material("film")
	_film.visible = false
	var print_ := ColorRect.new()
	print_.material = Look.material("grade")
	for r: ColorRect in [_film, print_]:
		r.set_anchors_preset(Control.PRESET_FULL_RECT)
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_grade.add_child(r)
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	for i in 2:
		var b := ColorRect.new()
		b.color = Color(0.01, 0.015, 0.03)
		b.set_anchors_preset(Control.PRESET_TOP_WIDE if i == 0 else Control.PRESET_BOTTOM_WIDE)
		b.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_root.add_child(b)
		_bars.append(b)
	_layer = Control.new()
	_layer.set_anchors_preset(Control.PRESET_FULL_RECT)
	_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layer.draw.connect(_draw_layer)
	_root.add_child(_layer)
	_goal = _panel(Color(INK, 0.72), 16)
	_goal.position = Vector2(24, 20)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	_goal.add_child(v)
	_goal_text = _label("", 25, PAPER, true)
	v.add_child(_goal_text)
	_items = HBoxContainer.new()
	_items.add_theme_constant_override("separation", 6)
	v.add_child(_items)
	_goal.visible = false
	_root.add_child(_goal)
	_hint = _panel(Color(PAPER, 0.95), 18)
	_hint_text = _label("", 27, INK, true)
	_hint_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hint.add_child(_hint_text)
	_hint.modulate.a = 0.0
	_root.add_child(_hint)
	_sub = _panel(Color(INK, 0.80), 18)
	var sv := VBoxContainer.new()
	sv.add_theme_constant_override("separation", 0)
	_sub.add_child(sv)
	_sub_name = _label("", 23, Color.WHITE, true)
	_sub_text = _label("", 31, PAPER)
	for l: Label in [_sub_name, _sub_text]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		sv.add_child(l)
	_sub_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_sub.visible = false
	_root.add_child(_sub)
	_fade = ColorRect.new()
	_fade.color = Color(0.01, 0.015, 0.03, 0)
	_fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_fade)
	_card = _label("", 58, PAPER, true)
	_card.set_anchors_preset(Control.PRESET_FULL_RECT)
	_card.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_card.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_card.add_theme_color_override("font_outline_color", INK)
	_card.add_theme_constant_override("outline_size", 14)
	_card.modulate.a = 0.0
	_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_card)
	_skip = button("Atla", func() -> void: chosen.emit("skip"), 24, 118)
	_skip.visible = false
	_root.add_child(_skip)
	_pause = button("II", func() -> void: chosen.emit("pause"), 26, 66)
	_pause.visible = false
	_root.add_child(_pause)
	_turn = _build_turn()
	_root.add_child(_turn)
	get_viewport().size_changed.connect(_resized)
	_resized()
	_fps_label()


func size() -> Vector2:
	return _root.get_viewport_rect().size


func _resized() -> void:
	var s := size()
	_skip.position = Vector2(s.x - 118 - 24, 20)
	_pause.position = Vector2(s.x - 66 - 24, 20)
	_turn.visible = s.y > s.x * 1.05
	_layer.queue_redraw()


func _panel(c: Color, r: int) -> PanelContainer:
	var p := PanelContainer.new()
	var b := StyleBoxFlat.new()
	b.bg_color = c
	b.set_corner_radius_all(r)
	b.content_margin_left = 20
	b.content_margin_right = 20
	b.content_margin_top = 9
	b.content_margin_bottom = 11
	b.anti_aliasing_size = 1.2
	p.add_theme_stylebox_override("panel", b)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p


func _label(t: String, px: int, c: Color, bold := false) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_override("font", _bold if bold else _font)
	l.add_theme_font_size_override("font_size", px)
	l.add_theme_color_override("font_color", c)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


func button(t: String, f: Callable, px := 30, width := 320.0, strong := false) -> Button:
	var b := Button.new()
	b.text = t
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(width, px * 2.1)
	b.size = b.custom_minimum_size
	b.add_theme_font_override("font", _bold)
	b.add_theme_font_size_override("font_size", px)
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(k, INK if strong else PAPER)
	for k in ["normal", "hover", "pressed"]:
		var s := StyleBoxFlat.new()
		s.bg_color = GREEN if strong else Color(INK, 0.74)
		if k == "pressed":
			s.bg_color = s.bg_color.lightened(0.25)
		s.set_corner_radius_all(int(px * 0.8))
		s.border_color = Color(PAPER, 0.85 if strong else 0.35)
		s.set_border_width_all(2)
		s.anti_aliasing_size = 1.2
		b.add_theme_stylebox_override(k, s)
	b.pressed.connect(func() -> void:
		Sound.fx("click", -4.0)
		f.call())
	return b


func _build_turn() -> Control:
	var c := ColorRect.new()
	c.color = Color("14333a")
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_STOP
	var d := Control.new()
	d.set_anchors_preset(Control.PRESET_FULL_RECT)
	d.mouse_filter = Control.MOUSE_FILTER_IGNORE
	d.draw.connect(func() -> void:
		var m := d.size / 2.0
		var k := d.size.x / 640.0
		var a := clampf(sin(_time * 1.6) * 1.6, 0.0, 1.0) * PI / 2.0
		d.draw_set_transform(m - Vector2(0, 70 * k), -a, Vector2.ONE * k)
		d.draw_style_box(_box(PAPER, 26), Rect2(-75, -140, 150, 280))
		d.draw_style_box(_box(Color("2f8f6a"), 10), Rect2(-61, -112, 122, 224))
		d.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		d.draw_string(_bold, Vector2(0, m.y + 170 * k), "Telefonu yan çevir", HORIZONTAL_ALIGNMENT_CENTER, d.size.x, int(44 * k), PAPER))
	c.add_child(d)
	c.visible = false
	return c


func _box(c: Color, r: int) -> StyleBoxFlat:
	var b := StyleBoxFlat.new()
	b.bg_color = c
	b.set_corner_radius_all(r)
	b.anti_aliasing_size = 1.2
	return b


# ------------------------------------------------------------------ touch

func _action_at() -> Vector2:
	return size() - Vector2(132, 128)


func _input(e: InputEvent) -> void:
	if _turn.visible or _menu != null:
		return
	if e is InputEventScreenTouch:
		var p: Vector2 = e.position
		if e.pressed:
			if (_skip.visible and _skip.get_global_rect().grow(10).has_point(p)) or (_pause.visible and _pause.get_global_rect().grow(10).has_point(p)):
				return
			if action != "" and p.distance_to(_action_at()) < 92.0:
				_press = 1.0
				acted.emit()
				return
			tap_at = p
			tapped.emit()
			if not controls:
				return
			if p.x < size().x * 0.45 and _stick_id < 0:
				_stick_id = e.index
				_stick_from = p.clamp(Vector2(110, 200), size() - Vector2(110, 110))
				_knob = Vector2.ZERO
			elif _look_id < 0:
				_look_id = e.index
		else:
			if e.index == _stick_id:
				_stick_id = -1
				_knob = Vector2.ZERO
			if e.index == _look_id:
				_look_id = -1
		_layer.queue_redraw()
	elif e is InputEventScreenDrag:
		if e.index == _stick_id:
			_knob = ((e.position - _stick_from) / 82.0).limit_length(1.0)
			_layer.queue_redraw()
		elif e.index == _look_id:
			_drag += e.relative
	elif e is InputEventKey and e.pressed and not e.echo:
		if e.physical_keycode in [KEY_E, KEY_SPACE, KEY_ENTER]:
			if action != "":
				_press = 1.0
				acted.emit()
			else:
				tapped.emit()
		elif e.physical_keycode == KEY_ESCAPE and _pause.visible:
			chosen.emit("pause")


var tap_at := Vector2.ZERO ## where the last tap was
var auto_stick := Vector2.ZERO ## tests walk with this


func stick() -> Vector2:
	if auto_stick != Vector2.ZERO:
		return auto_stick
	var k := Vector2(float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT)), float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)) - float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP)))
	if k != Vector2.ZERO:
		return k.normalized() * (0.5 if Input.is_physical_key_pressed(KEY_SHIFT) else 1.0)
	return _knob


func take_drag() -> Vector2:
	var d := _drag
	_drag = Vector2.ZERO
	return d


func _process(delta: float) -> void:
	_time += delta
	_press = move_toward(_press, 0.0, delta * 5.0)
	if _sub.visible:
		_seat_subtitle()
	if _sub.visible:
		_seat_subtitle()
	if _sub.visible and _sub_text.visible_ratio < 1.0:
		_typed += delta * 46.0
		_sub_text.visible_characters = int(_typed)
	if _hint_left > 0.0:
		_hint_left -= delta
		if _hint_left <= 0.0:
			create_tween().tween_property(_hint, "modulate:a", 0.0, 0.3)
	if _turn.visible:
		_turn.get_child(0).queue_redraw()
	if marker != Vector2.INF or danger > 0.0 or _press > 0.0 or action != "":
		_layer.queue_redraw()


func _draw_layer() -> void:
	var s := size()
	if danger > 0.01:
		var c := Color(1.0, 0.25, 0.15, danger * 0.55)
		var o := Color(c, 0.0)
		var w := 150.0
		_layer.draw_polygon([Vector2.ZERO, Vector2(s.x, 0), Vector2(s.x - w, w), Vector2(w, w)], [c, c, o, o])
		_layer.draw_polygon([Vector2(0, s.y), Vector2(s.x, s.y), Vector2(s.x - w, s.y - w), Vector2(w, s.y - w)], [c, c, o, o])
		_layer.draw_polygon([Vector2.ZERO, Vector2(0, s.y), Vector2(w, s.y - w), Vector2(w, w)], [c, c, o, o])
		_layer.draw_polygon([Vector2(s.x, 0), s, Vector2(s.x - w, s.y - w), Vector2(s.x - w, w)], [c, c, o, o])
	if marker != Vector2.INF:
		var m := marker
		var edge := m.x < 60 or m.x > s.x - 60 or m.y < 90 or m.y > s.y - 60
		var p := m.clamp(Vector2(60, 100), s - Vector2(60, 60))
		var bob := sin(_time * 4.0) * 6.0
		if edge:
			var a := (m - s / 2.0).angle()
			_layer.draw_set_transform(p, a)
			_layer.draw_circle(Vector2.ZERO, 27, Color(INK, 0.7))
			_layer.draw_colored_polygon([Vector2(18, 0), Vector2(-9, 14), Vector2(-9, -14)], GREEN)
		else:
			_layer.draw_set_transform(p + Vector2(0, bob - 14))
			_layer.draw_colored_polygon([Vector2(0, 17), Vector2(-17, -11), Vector2(17, -11)], INK)
			_layer.draw_colored_polygon([Vector2(0, 10), Vector2(-11, -8), Vector2(11, -8)], GREEN)
			if marker_far > 4.0:
				_layer.draw_string_outline(_bold, Vector2(-50, -20), "%d m" % int(marker_far), HORIZONTAL_ALIGNMENT_CENTER, 100, 20, 8, INK)
				_layer.draw_string(_bold, Vector2(-50, -20), "%d m" % int(marker_far), HORIZONTAL_ALIGNMENT_CENTER, 100, 20, PAPER)
		_layer.draw_set_transform(Vector2.ZERO)
	if controls:
		var at := _stick_from if _stick_id >= 0 else Vector2(150, s.y - 150)
		var a := 0.9 if _stick_id >= 0 else 0.45
		_layer.draw_circle(at, 88, Color(INK, 0.32 * a))
		_layer.draw_arc(at, 88, 0, TAU, 64, Color(PAPER, 0.55 * a), 3.0, true)
		_layer.draw_circle(at + _knob * 60.0, 40, Color(PAPER, 0.80 * a), true, -1.0, true)
	if action != "":
		var at := _action_at()
		var r := 78.0 + sin(_time * 5.0) * 3.0 - _press * 10.0
		_layer.draw_circle(at, r + 7, Color(INK, 0.5), true, -1.0, true)
		_layer.draw_circle(at, r, GREEN.lightened(_press * 0.4), true, -1.0, true)
		_layer.draw_arc(at, r, 0, TAU, 64, PAPER, 4.0, true)
		_layer.draw_string(_bold, at + Vector2(-80, 11), action, HORIZONTAL_ALIGNMENT_CENTER, 160, 31 if action.length() < 7 else 25, INK)


# ------------------------------------------------------------------ words

func subtitle(who: String, text: String) -> void:
	var n: Array = NAMES[who]
	_sub_name.text = n[0]
	_sub_name.visible = n[0] != ""
	_sub_name.add_theme_color_override("font_color", n[1])
	_sub_text.text = text
	_typed = 0.0
	_sub_text.visible_characters = 0
	var told := who == "n" # the film's own captions: white letters with a black edge, no box
	_sub.self_modulate.a = 0.0 if told else 1.0
	_sub_text.add_theme_constant_override("outline_size", 12 if told else 0)
	_sub_text.add_theme_color_override("font_outline_color", Color.BLACK)
	film(told)
	if told:
		_sub_text.visible_characters = -1
		_typed = 10000.0
	var px := 40 if told else 31
	_sub_text.add_theme_font_size_override("font_size", px)
	var w := clampf(_font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x + 10, 160, minf(size().x - 320, 860))
	_sub_text.custom_minimum_size = Vector2(w, 0)
	_sub.visible = true
	_seat_subtitle()


## The box grows upwards when a line needs two rows, so its place is worked out again every frame.
func _seat_subtitle() -> void:
	_sub.reset_size()
	_sub.position = Vector2((size().x - _sub.size.x) / 2.0, size().y - _sub.size.y - (30.0 if controls else 14.0) - sub_lift)


func typed_all() -> bool:
	return _sub_text.visible_ratio >= 1.0


func type_all() -> void:
	_sub_text.visible_ratio = 1.0


func no_subtitle() -> void:
	_sub.visible = false
	film(false)


## The picture as the phone of 2006 saw it.
func film(on: bool) -> void:
	var m := _film.material as ShaderMaterial
	if _film_tween:
		_film_tween.kill()
	var now: float = m.get_shader_parameter("amount") if m.get_shader_parameter("amount") != null else 0.0
	if on:
		_film.visible = true
		m.set_shader_parameter("amount", 1.0)
	elif now > 0.0:
		_film_tween = create_tween()
		_film_tween.tween_interval(0.12)
		_film_tween.tween_method(func(v: float) -> void: m.set_shader_parameter("amount", v), now, 0.0, 0.35)
		_film_tween.tween_callback(func() -> void: _film.visible = false)


## Somebody comes online, bottom right, like the messenger did.
func toast(who: String, says: String) -> void:
	if _toast:
		_toast.queue_free()
	_toast = _panel(Color("eaf3ff"), 8)
	var sb: StyleBoxFlat = _toast.get_theme_stylebox("panel").duplicate()
	sb.border_color = Color("5b86c4")
	sb.set_border_width_all(2)
	sb.border_width_top = 22
	_toast.add_theme_stylebox_override("panel", sb)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 14)
	_toast.add_child(h)
	var face := Control.new()
	face.custom_minimum_size = Vector2(54, 54)
	var col: Color = NAMES[who][1]
	face.draw.connect(func() -> void:
		face.draw_rect(Rect2(0, 0, 54, 54), Color("5b86c4"))
		face.draw_rect(Rect2(3, 3, 48, 48), col.darkened(0.1))
		face.draw_circle(Vector2(27, 21), 10, Color.WHITE, true, -1, true)
		face.draw_circle(Vector2(27, 50), 19, Color.WHITE, true, -1, true)
		face.draw_rect(Rect2(3, 51, 48, 3), Color("5b86c4"))
		face.draw_rect(Rect2(3, 54, 48, 16), Color("eaf3ff")))
	h.add_child(face)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", -2)
	h.add_child(v)
	v.add_child(_label(NAMES[who][0] + " çevrimiçi oldu", 21, Color("1d3557"), true))
	v.add_child(_label(says, 18, Color("4a6a94")))
	_toast.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_toast)
	_toast.reset_size()
	var mine := _toast
	var s := size()
	mine.position = Vector2(s.x - mine.size.x - 26, s.y + 10)
	var t := mine.create_tween()
	t.tween_property(mine, "position:y", s.y - mine.size.y - 112, 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	t.tween_interval(3.4)
	t.tween_property(mine, "position:y", s.y + 10, 0.4).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	t.tween_callback(mine.queue_free)


## Green letters painted on black, like the titles of the film.
func title_card(small: String, big: String, secs := 1.5) -> void:
	var c := Control.new()
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(c)
	c.draw.connect(func() -> void:
		var m := c.size / 2.0
		var paint := Color("37d24a")
		var x := m.x - _bold.get_string_size(big, HORIZONTAL_ALIGNMENT_LEFT, -1, 92).x / 2.0
		for i in big.length(): # every letter a little crooked
			var w := _bold.get_string_size(big[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 92).x
			c.draw_set_transform(Vector2(x + w / 2.0, m.y + 24 + sin(i * 2.3) * 5.0), sin(i * 4.1 + 0.6) * 0.06, Vector2.ONE * (1.0 + 0.05 * sin(i * 3.1)))
			c.draw_string_outline(_bold, Vector2(-w / 2.0, 0), big[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 92, 9, Color("0b5a1c"))
			c.draw_string(_bold, Vector2(-w / 2.0, 0), big[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 92, paint)
			x += w
		c.draw_set_transform(Vector2.ZERO)
		c.draw_string(_font, Vector2(0, m.y - 92), small, HORIZONTAL_ALIGNMENT_CENTER, c.size.x, 30, Color(1, 1, 1, 0.75)))
	c.modulate.a = 0.0
	var t := c.create_tween()
	t.tween_property(c, "modulate:a", 1.0, 0.18)
	t.tween_interval(secs)
	t.tween_property(c, "modulate:a", 0.0, 0.25)
	await t.finished
	c.queue_free()


## The pictures of the day fall on a desk, one on the other. `photos`: [texture, words]
func album(photos: Array, date: String) -> void:
	var desk := Control.new()
	desk.set_anchors_preset(Control.PRESET_FULL_RECT)
	desk.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(desk)
	_root.move_child(desk, _card.get_index())
	var wood := Look.texture("oak")
	desk.draw.connect(func() -> void:
		desk.draw_rect(Rect2(Vector2.ZERO, desk.size), Color("2a180d"))
		desk.draw_texture_rect(wood, Rect2(Vector2.ZERO, desk.size), true, Color(0.55, 0.38, 0.26)))
	desk.modulate.a = 0.0
	desk.create_tween().tween_property(desk, "modulate:a", 1.0, 0.7)
	await get_tree().create_timer(0.8).timeout
	for i in photos.size():
		var p := Control.new()
		var tex: Texture2D = photos[i][0]
		var words: String = photos[i][1]
		p.size = Vector2(620, 530)
		p.pivot_offset = p.size / 2.0
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.draw.connect(func() -> void:
			p.draw_rect(Rect2(8, 12, 620, 530), Color(0, 0, 0, 0.35))
			p.draw_rect(Rect2(0, 0, 620, 530), Color("f6f0e2"))
			p.draw_texture_rect(tex, Rect2(22, 22, 576, 432), false, Color(1.0, 0.95, 0.86))
			p.draw_rect(Rect2(22, 22, 576, 432), Color(0.9, 0.55, 0.2, 0.07))
			p.draw_string_outline(_bold, Vector2(0, 438), date, HORIZONTAL_ALIGNMENT_RIGHT, 582, 23, 7, Color(0.6, 0.15, 0.0, 0.55))
			p.draw_string(_bold, Vector2(0, 438), date, HORIZONTAL_ALIGNMENT_RIGHT, 582, 23, Color("ffb347"))
			p.draw_set_transform(Vector2(310, 500), -0.012)
			p.draw_string(_font, Vector2(-290, 4), words, HORIZONTAL_ALIGNMENT_CENTER, 580, 30, Color("27407a"))
			p.draw_set_transform(Vector2.ZERO))
		desk.add_child(p)
		var s := size()
		var to := (s - p.size) / 2.0 + Vector2([-150, 160, -40, 190, -200, 60, 0][i % 7], [-14, 10, 22, -20, 14, -6, 0][i % 7])
		if i == photos.size() - 1:
			to = (s - p.size) / 2.0
		p.position = to + Vector2(260 if i % 2 else -260, -s.y * 0.9)
		p.rotation = 0.35 if i % 2 else -0.35
		var t := p.create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		t.tween_property(p, "position", to, 0.6)
		t.tween_property(p, "rotation", [-0.07, 0.06, -0.03, 0.09, -0.10, 0.03, 0.0][i % 7] if i < photos.size() - 1 else 0.02, 0.6)
		Sound.fx("page", -4.0)
		await get_tree().create_timer(2.5 if i < photos.size() - 1 else 3.6).timeout
	var out := desk.create_tween()
	out.tween_property(desk, "modulate:a", 0.0, 1.0)
	await out.finished
	desk.queue_free()


func goal(t: String) -> void:
	_goal.visible = t != ""
	_goal_text.text = t
	_goal.reset_size()
	if t != "":
		_goal.modulate.a = 0.0
		create_tween().tween_property(_goal, "modulate:a", 1.0, 0.4)
		Sound.fx("tab", -8.0)


## Row of little pictures: [[icon, have], ...]
func items(list: Array) -> void:
	for c in _items.get_children():
		_items.remove_child(c)
		c.queue_free()
	for i: Array in list:
		var p := PanelContainer.new()
		p.add_theme_stylebox_override("panel", _box(Color(GREEN, 0.9) if i[1] else Color(1, 1, 1, 0.14), 12))
		var t := TextureRect.new()
		t.texture = load("res://assets/ui/%s.png" % i[0])
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.custom_minimum_size = Vector2(62, 62)
		t.modulate = Color.WHITE if i[1] else Color(0.55, 0.6, 0.7, 0.55)
		p.add_child(t)
		_items.add_child(p)
	_items.visible = not list.is_empty()
	_goal.reset_size()


func hint(t: String, secs := 4.0, y := 0.16) -> void:
	_hint_text.text = t
	_hint.reset_size()
	_hint.position = Vector2((size().x - _hint.size.x) / 2.0, size().y * y)
	_hint_left = secs
	if _hint_tween:
		_hint_tween.kill()
	_hint_tween = create_tween()
	_hint_tween.tween_property(_hint, "modulate:a", 1.0, 0.25)


func no_hint() -> void:
	if _hint_tween:
		_hint_tween.kill()
	_hint_left = 0.0
	_hint.modulate.a = 0.0


func bars(on: bool) -> void:
	var h := 58.0 if on else 0.0
	var t := create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
	t.tween_property(_bars[0], "offset_bottom", h, 0.5)
	t.tween_property(_bars[1], "offset_top", -h, 0.5)
	_skip.visible = on
	_pause.visible = false if on else controls


func pause_button(on: bool) -> void:
	_pause.visible = on


## Opening the page with ?fps shows the speed in the corner.
func _fps_label() -> void:
	if OS.has_feature("web") and str(JavaScriptBridge.eval("location.search")).contains("fps"):
		var l := _label("", 22, Color.WHITE)
		l.position = Vector2(520, 16)
		_root.add_child(l)
		var t := Timer.new()
		t.wait_time = 0.5
		t.autostart = true
		t.timeout.connect(func() -> void: l.text = "%d fps  %d%%  cpu %.1f ms  %d draws %dk" % [Engine.get_frames_per_second(), int(get_viewport().scaling_3d_scale * 100.0), Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000])
		add_child(t)


func is_dark() -> bool:
	return _fade.color.a > 0.9


func fade(to: float, secs := 0.5) -> void:
	if secs <= 0.0:
		_fade.color.a = to
		return
	var t := create_tween()
	t.tween_property(_fade, "color:a", to, secs)
	await t.finished


func card(t: String, secs := 2.0) -> void:
	_card.text = t
	var w := create_tween()
	w.tween_property(_card, "modulate:a", 1.0, 0.35)
	w.tween_interval(secs)
	w.tween_property(_card, "modulate:a", 0.0, 0.4)
	await w.finished


## Three stars that pop in one after another.
func stars(n: int, title: String) -> void:
	var c := Control.new()
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(c)
	var at := [0.0]
	c.draw.connect(func() -> void:
		var m := c.size / 2.0
		c.draw_rect(Rect2(Vector2.ZERO, c.size), Color(INK, 0.45 * minf(at[0] * 3.0, 1.0)))
		c.draw_string_outline(_bold, Vector2(0, m.y - 110), title, HORIZONTAL_ALIGNMENT_CENTER, c.size.x, 54, 16, INK)
		c.draw_string(_bold, Vector2(0, m.y - 110), title, HORIZONTAL_ALIGNMENT_CENTER, c.size.x, 54, PAPER)
		for i in 3:
			var k := clampf((at[0] - 0.3 - i * 0.35) * 4.0, 0.0, 1.0)
			var r := 66.0 * (1.0 + 0.5 * sin(k * PI)) * (k if i < n else 1.0)
			var p := m + Vector2((i - 1) * 160, 20 + absf(i - 1.0) * 16)
			_star(c, p, 70, Color(INK, 0.8))
			_star(c, p, 58, Color(1, 1, 1, 0.16))
			if i < n and k > 0.0:
				_star(c, p, r, Color("ffd23f")))
	for i in n:
		get_tree().create_timer(0.35 + i * 0.35).timeout.connect(Sound.fx.bind("star", 0.0, 1.0 + i * 0.12))
	var t := create_tween()
	t.tween_method(func(v: float) -> void:
		at[0] = v
		c.queue_redraw(), 0.0, 2.6, 2.6)
	t.tween_property(c, "modulate:a", 0.0, 0.3)
	await t.finished
	c.queue_free()


func _star(c: Control, p: Vector2, r: float, col: Color) -> void:
	if r < 1.0:
		return
	var v := PackedVector2Array()
	for i in 10:
		v.append(p + Vector2.from_angle(-PI / 2 + i * PI / 5) * (r if i % 2 == 0 else r * 0.5))
	c.draw_colored_polygon(v, col)


## Shows answers to tap and returns the number of the chosen one, or -1 when the time is up.
func ask(list: Array, secs := 0.0, width := 640.0) -> int:
	_answer = -1
	ask_stop = false
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 9)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var line := ColorRect.new()
	line.color = GREEN
	line.custom_minimum_size = Vector2(width, 7)
	line.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.modulate.a = 1.0 if secs > 0.0 else 0.0
	box.add_child(line)
	for i in list.size():
		var b := button(list[i], func() -> void: _answer = i, 27, width)
		(b.get_theme_stylebox("normal") as StyleBoxFlat).bg_color.a = 0.9
		box.add_child(b)
	_root.add_child(box)
	_root.move_child(box, _fade.get_index())
	box.reset_size()
	box.position = Vector2((size().x - box.size.x) / 2.0, size().y - box.size.y - 14.0)
	sub_lift = box.size.y + 6.0
	asking = list.size()
	var t := 0.0
	while _answer < 0 and not ask_stop and (secs <= 0.0 or t < secs):
		await get_tree().process_frame
		if not get_tree().paused:
			t += get_process_delta_time()
		if secs > 0.0:
			line.custom_minimum_size.x = width * (1.0 - t / secs)
			line.color = GREEN.lerp(Color(1.0, 0.35, 0.2), t / secs)
	asking = 0
	sub_lift = 0.0
	box.queue_free()
	return _answer


func answer(i: int) -> void:
	if asking > 0:
		_answer = i


# ------------------------------------------------------------------ menus

func close_menu() -> void:
	if _menu:
		_menu.queue_free()
		_menu = null


## A column of buttons, or a row at the bottom: [[text, id], ...]; the first one stands out.
func menu(title: String, list: Array, dark := 0.55, row := false) -> void:
	close_menu()
	_menu = ColorRect.new()
	_menu.color = Color(INK, dark)
	_menu.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.add_child(_menu)
	var v: BoxContainer = HBoxContainer.new() if row else VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 14)
	v.set_anchors_preset(Control.PRESET_FULL_RECT)
	if row: # along the bottom
		v.anchor_top = 0.86
		v.offset_top = -40
		v.offset_bottom = -24
	_menu.add_child(v)
	if title != "":
		var l := _label(title, 46, PAPER, true)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
	for i in list.size():
		var b := button(list[i][0], chosen.emit.bind(list[i][1]), 30, 340 if not row else 270, i == 0)
		b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		v.add_child(b)
	move_turn_up()


func move_turn_up() -> void:
	_root.move_child(_turn, -1)


func in_menu() -> bool:
	return _menu != null


## The title picture; add it to the open menu.
func logo() -> void:
	var t := TextureRect.new()
	t.texture = load("res://assets/ui/logo.png")
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.set_anchors_preset(Control.PRESET_FULL_RECT)
	t.anchor_bottom = 0.44
	t.offset_top = 6
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_menu.add_child(t)
