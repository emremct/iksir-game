class_name MayoGame
extends MiniGame
## Plenty of mayonnaise: squeeze it over the sausage with a finger.

const FULL := 240

var hot_dog: Node3D
var used := 0
var on := 0
var _bins: Array[int] = []
var _bottle: Node3D
var _mm: MultiMesh
var _last := Vector3.INF
var _wait := 0.0
var _done := false
var _sound := 0.0


func _ready() -> void:
	_bins.resize(16)
	_bins.fill(0)
	_bottle = Props.make("mayo_bottle")
	add_child(_bottle)
	_mm = MultiMesh.new()
	_mm.transform_format = MultiMesh.TRANSFORM_3D
	_mm.mesh = Props.mesh("mayo_drop")
	_mm.instance_count = FULL
	_mm.visible_instance_count = 0
	var n := MultiMeshInstance3D.new()
	n.multimesh = _mm
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := Look.material("actor")
	n.material_override = m
	add_child(n)
	Look.apply_light([m], Look.light_at(global_position))


func _button() -> Rect2:
	return Rect2(board.size.x - 214, board.size.y - 100, 180, 70)


func paint() -> void:
	text("Mayonez", Vector2(28, 44), 24)
	bar(Rect2(28, 56, 300, 20), 1.0 - used / float(FULL), Color("fff3c8"))
	var b := _button()
	board.draw_style_box(g.ui._box(UI.GREEN if used > 25 else Color(0.5, 0.55, 0.6), 24), b)
	text("Yeter", b.position + Vector2(0, 46), 31, UI.INK, b.size.x, 0)


func touched(p: Vector2) -> void:
	if used > 25 and _button().grow(8).has_point(p):
		_done = true


func _squeeze(p: Vector3) -> void:
	if used >= FULL:
		return
	var l := hot_dog.to_local(p)
	var y := 0.004 # on the tray
	if absf(l.x) < 0.10 and absf(l.z) < 0.036:
		y = 0.046 - 9.0 * l.z * l.z
		var b := clampi(int((l.x + 0.1) / 0.2 * _bins.size()), 0, _bins.size() - 1)
		y += minf(_bins[b] * 0.0009, 0.016)
		_bins[b] += 1
		on += 1
	var k := randf_range(0.85, 1.35)
	_mm.set_instance_transform(used, Transform3D(Basis().scaled(Vector3.ONE * k), hot_dog.to_global(Vector3(l.x, y, l.z)) - global_position))
	used += 1
	_mm.visible_instance_count = used


func covered() -> float:
	return _bins.filter(func(n: int) -> bool: return n > 1).size() / float(_bins.size())


## Returns 0 for stingy, 1 for good, 2 for "where is the sausage".
func play() -> int:
	open()
	var top := hot_dog.global_position + Vector3(0, 0.045, 0)
	g.glide(top + Vector3(-0.20, 0.36, 0), top + Vector3(-0.005, 0, 0), 40.0, 0.7)
	g.ui.hint("Parmağınla sosislinin üstüne mayonez sık!", 5.0, 0.03)
	var auto_x := -0.09
	while not _done and used < FULL:
		await frame()
		var d := dt()
		var p := g.touch_plane(at, top.y) if down else top + Vector3(-0.02, 0, 0.14)
		if auto:
			auto_x += 0.0013
			p = hot_dog.to_global(Vector3(auto_x, 0.045, 0.012 * sin(auto_x * 160.0)))
			_done = auto_x > 0.09
		var press := (down and not _button().has_point(at)) or auto
		_bottle.global_position = _bottle.global_position.lerp(p + Vector3(0, 0.185 if press else 0.21, 0.0), 0.5)
		_bottle.rotation = Vector3(PI - 0.15, 0, 0)
		Props.light(_bottle)
		_wait -= d
		if press:
			if _last == Vector3.INF:
				_last = p
			var steps := maxi(int(p.distance_to(_last) / 0.0045), 1 if _wait <= 0.0 else 0)
			for i in mini(steps, 12):
				_squeeze(_last.lerp(p, (i + 1) / float(steps)))
			if steps > 0:
				_last = p
				_wait = 0.05
			_sound -= d
			if _sound <= 0.0:
				_sound = 0.40
				Sound.fx("squirt", -6.0, randf_range(0.9, 1.15))
		else:
			_last = Vector3.INF
			_sound = 0.0
		board.queue_redraw()
	_bottle.visible = false
	Sound.fx("ding")
	close()
	if on > 165:
		return 2
	return 1 if on > 45 and covered() > 0.6 else 0
