class_name MiniGame
extends Node3D
## What the small games have in common: one finger, and a board to draw on.

var g: Game
var story: Story
var auto := false ## tests let it play itself
var down := false
var at := Vector2.ZERO ## finger on the screen
var board: Control
var trail: PackedVector2Array = [] ## every place the finger passed since the last look; a slow frame can hold several
var _finger := -1
var _move := Vector2.ZERO
var _tapped := false


func _init() -> void:
	board = Control.new()
	board.set_anchors_preset(Control.PRESET_FULL_RECT)
	board.mouse_filter = Control.MOUSE_FILTER_IGNORE
	board.draw.connect(paint)


## Call at the start of play().
func open(pause := true) -> void:
	g.ui._root.add_child(board)
	g.ui._root.move_child(board, g.ui._layer.get_index() + 1)
	g.ui.pause_button(pause)


func close() -> void:
	board.visible = false
	g.ui.pause_button(false)


func _exit_tree() -> void:
	if is_instance_valid(board):
		board.queue_free()


## Draws on `board`.
func paint() -> void:
	pass


func touched(_p: Vector2) -> void:
	pass


func _input(e: InputEvent) -> void:
	if not board.is_inside_tree() or not board.visible or g.ui.in_menu():
		return
	# iPhones number the fingers any way they like, so remember which one came first
	if e is InputEventScreenTouch:
		if e.pressed:
			if g.ui._pause.visible and g.ui._pause.get_global_rect().grow(10).has_point(e.position):
				return
			touched(e.position)
			if not down:
				_finger = e.index
				down = true
				at = e.position
				trail.append(at)
				_tapped = true
				_move = Vector2.ZERO
		elif e.index == _finger:
			down = false
			_finger = -1
	elif e is InputEventScreenDrag and e.index == _finger:
		at = e.position
		trail.append(at)
		_move += e.relative


func moved() -> Vector2:
	var m := _move
	_move = Vector2.ZERO
	return m


## True once after the finger came down.
func tapped() -> bool:
	var t := _tapped
	_tapped = false
	return t


func dt() -> float:
	return get_process_delta_time() * g.speed_up


func frame() -> void:
	await get_tree().process_frame


func pause(t: float) -> void:
	await get_tree().create_timer(t / g.speed_up, false).timeout


func text(t: String, p: Vector2, px: int, c := UI.PAPER, width := -1.0, outline := 10) -> void:
	var a := HORIZONTAL_ALIGNMENT_LEFT if width < 0.0 else HORIZONTAL_ALIGNMENT_CENTER
	if outline > 0:
		board.draw_string_outline(g.ui._bold, p, t, a, width, px, outline, UI.INK)
	board.draw_string(g.ui._bold, p, t, a, width, px, c)


func bar(r: Rect2, k: float, c: Color) -> void:
	board.draw_style_box(g.ui._box(Color(UI.INK, 0.75), int(r.size.y * 0.6)), r.grow(4))
	if k > 0.02:
		board.draw_style_box(g.ui._box(c, int(r.size.y * 0.5)), Rect2(r.position, Vector2(maxf(r.size.x * minf(k, 1.0), r.size.y), r.size.y)))
