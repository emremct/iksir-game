class_name MixGame
extends Node3D
## Making the potion: pour the cola to the line, shake in chalk, drop in the crumbs, stir.

const CUP := Vector3(2.85, 0.741, 5.6)
const HAND_Y := 0.98

var g: Game
var auto := false
var stars := 0.0
var pot: Potion
var _down := false
var _finger := -1
var _at := Vector2.ZERO ## finger on the screen
var _move := Vector2.ZERO ## finger movement since last asked
var _bottles: Array[Node3D] = []
var _box: Node3D
var _spoon: Node3D
var _crumbs: Array[Node3D] = []
var _line: MeshInstance3D
var _stream: MeshInstance3D
var _dust: CPUParticles3D
var _bar: Control
var _fill := 0.0
var _band := Vector2(0.7, 0.9)
var _running := false


func _ready() -> void:
	pot = Potion.new()
	add_child(pot)
	pot.global_position = CUP
	for i in 2:
		_bottles.append(_prop("cola+cap", CUP + Vector3(-0.02 - i * 0.05, 0, 0.17 + i * 0.09)))
	_box = _prop("chalkbox", CUP + Vector3(-0.06, 0, -0.20))
	_box.rotation.y = PI / 2 + 0.25
	for i in 5:
		var c := _prop("crumb", CUP + Vector3(0.10 + 0.03 * sin(i * 2.4), 0.008, -0.17 + 0.03 * cos(i * 2.4)))
		c.scale = Vector3.ONE * 1.5
		_crumbs.append(c)
	_spoon = _prop("spoon", CUP + Vector3(0.09, 0.012, 0.15))
	_spoon.rotation = Vector3(PI / 2, 0.5, 0)
	_line = MeshInstance3D.new()
	var t := TorusMesh.new()
	t.inner_radius = 0.0385
	t.outer_radius = 0.0410
	t.rings = 40
	t.ring_segments = 6
	_line.mesh = t
	_line.material_override = _flat(Color(1.0, 0.85, 0.2))
	add_child(_line)
	_line.visible = false
	_stream = MeshInstance3D.new()
	var s := CylinderMesh.new()
	s.top_radius = 0.0042
	s.bottom_radius = 0.0030
	s.height = 1.0
	s.radial_segments = 10
	_stream.mesh = s
	_stream.material_override = _flat(Color(0.16, 0.06, 0.03))
	add_child(_stream)
	_stream.visible = false
	_dust = Potion.dust(Color(0.95, 0.95, 0.92))
	add_child(_dust)
	_bar = Control.new()
	_bar.set_anchors_preset(Control.PRESET_FULL_RECT)
	_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bar.draw.connect(_draw_bar)
	_bar.visible = false


func _flat(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = c
	return m


func _prop(n: String, at: Vector3) -> Node3D:
	var p := Props.make(n)
	add_child(p)
	p.global_position = at
	Props.light(p)
	return p


func _exit_tree() -> void:
	if is_instance_valid(_bar):
		_bar.queue_free()


func _draw_bar() -> void:
	var s := _bar.size
	var r := Rect2(s.x / 2.0 - 210, s.y - 150, 420, 30)
	var u := g.ui
	_bar.draw_style_box(u._box(Color(UI.INK, 0.7), 17), r.grow(5))
	if _band.x < 1.0:
		_bar.draw_style_box(u._box(Color(UI.GREEN, 0.55), 8), Rect2(r.position.x + r.size.x * _band.x, r.position.y, r.size.x * (_band.y - _band.x), r.size.y))
	if _fill > 0.02:
		_bar.draw_style_box(u._box(UI.PAPER, 13), Rect2(r.position + Vector2(0, 5), Vector2(maxf(r.size.x * minf(_fill, 1.0), 20.0), 20)))


func _input(e: InputEvent) -> void:
	if not _running:
		return
	# iPhones number the fingers any way they like, so remember which one came first
	if e is InputEventScreenTouch:
		if e.pressed and not _down:
			_finger = e.index
			_down = true
			_at = e.position
		elif not e.pressed and e.index == _finger:
			_down = false
			_finger = -1
	elif e is InputEventScreenDrag and e.index == _finger:
		_at = e.position
		_move += e.relative


func _moved() -> Vector2:
	var m := _move
	_move = Vector2.ZERO
	return m


func _dt() -> float:
	return get_process_delta_time() * g.speed_up


## Runs all steps and returns the stars.
func play() -> int:
	g.ui._root.add_child(_bar)
	g.ui.pause_button(true)
	g.shot(CUP + Vector3(0.66, 0.34, 0.0), CUP + Vector3(-0.03, 0.125, 0.0), 40.0)
	await g.wait(0.5)
	_running = true
	await _pour(0, 0.37, "Birinci ölçü: basılı tut, çizgide bırak")
	await _pour(1, 0.74, "İkinci ölçü: çizgiye kadar")
	await _shake()
	await _drop()
	await _stir()
	_running = false
	_bar.visible = false
	g.ui.pause_button(false)
	return clampi(int(round(stars)), 1, 3)


func _pour(n: int, goal: float, text: String) -> void:
	var b := _bottles[n]
	b.get_child(1).visible = false
	Sound.fx("fizz")
	g.ui.hint(text, 5.0, 0.06)
	_line.visible = true
	_line.position = CUP + Vector3(0, Potion.BOTTOM + Potion.HIGH * goal, 0)
	var rest := b.global_position
	var up := CUP + Vector3(0.0, 0.10, 0.205)
	var t := create_tween()
	t.tween_property(b, "global_position", up, 0.4).set_trans(Tween.TRANS_SINE)
	await t.finished
	var tilt := 0.0
	var poured := false
	var snd: AudioStreamPlayer = null
	while true:
		await get_tree().process_frame
		var dt := _dt()
		var hold := _down or (auto and pot.level < goal - 0.012)
		tilt = move_toward(tilt, 1.0 if hold else 0.0, dt * 3.4)
		# the bottle turns about its neck, so the mouth stays over the cup
		b.rotation.x = -tilt * 1.95
		var mouth := Vector3(0, 0.232, 0)
		b.global_position = up - (b.basis * mouth - mouth) + Vector3(0, -0.172, -0.19) * tilt
		var flow := smoothstep(0.72, 1.0, tilt)
		_stream.visible = flow > 0.05
		if flow > 0.05:
			var top := b.global_transform * mouth
			var low := CUP.y + pot.surface()
			_stream.global_position = Vector3(CUP.x, (top.y + low) / 2.0, clampf(top.z, CUP.z - 0.02, CUP.z + 0.02))
			_stream.scale = Vector3(flow, maxf(top.y - low, 0.01), flow)
			pot.level += dt * 0.155 * flow
			pot.swirl = 0.5
			poured = true
			if snd == null or not snd.playing:
				snd = Sound.fx("pour", -3.0)
		elif snd:
			snd.stop()
			snd = null
		if poured and not hold and flow <= 0.0 and pot.level > goal - 0.10:
			break
		if pot.level > goal + 0.16:
			break
		if poured and not hold and flow <= 0.0:
			g.ui.hint("Biraz daha...", 1.2, 0.06)
	if snd:
		snd.stop()
	_stream.visible = false
	var miss := absf(pot.level - goal)
	if miss < 0.035:
		stars += 0.75
		Sound.fx("star")
		g.ui.hint("Tam ölçü!", 1.2, 0.06)
	elif miss < 0.08:
		stars += 0.45
		Sound.fx("ding")
		g.ui.hint("Fena değil", 1.2, 0.06)
	else:
		g.ui.hint("Fazla kaçtı!" if pot.level > goal else "Az oldu", 1.2, 0.06)
		Sound.fx("wah", -8.0)
	_line.visible = false
	var e := create_tween().set_parallel()
	e.tween_property(pot, "level", goal, 0.4)
	e.tween_property(b, "rotation:x", 0.0, 0.4)
	e.tween_property(b, "global_position", rest, 0.5)
	await e.finished


func _shake() -> void:
	g.ui.hint("Tebeşir tozu: kutuyu salla", 5.0, 0.06)
	_fill = 0.0
	_band = Vector2(1.0, 1.0)
	_bar.visible = true
	var rest := _box.global_position
	var up := CUP + Vector3(0, 0.235, 0)
	var t := create_tween().set_parallel()
	t.tween_property(_box, "global_position", up, 0.4)
	t.tween_property(_box, "rotation", Vector3(PI - 0.35, PI / 2, 0), 0.4)
	await t.finished
	_dust.global_position = CUP + Vector3(0, 0.19, 0)
	var y := 0.0
	var dir := 0.0
	var spent := 0.0
	_moved()
	while _fill < 1.0:
		await get_tree().process_frame
		var dt := _dt()
		var m := _moved()
		if auto:
			m = Vector2(0, 60.0 * sin(Time.get_ticks_msec() * 0.03))
		y = lerpf(y, clampf(-m.y * 0.004, -0.05, 0.05), 0.5)
		_box.global_position = up + Vector3(0, y, 0)
		if absf(m.y) > 6.0 and signf(m.y) != dir:
			dir = signf(m.y)
			_fill += 0.075
			_dust.emitting = true
			spent = 0.0
			Sound.fx("shake", 0.0, randf_range(0.9, 1.2))
		spent += dt
		if spent > 0.22:
			_dust.emitting = false
		pot.magic = _fill * 0.22
		_bar.queue_redraw()
	_dust.emitting = false
	stars += 0.5
	Sound.fx("ding")
	_bar.visible = false
	var e := create_tween().set_parallel()
	e.tween_property(_box, "global_position", rest, 0.4)
	e.tween_property(_box, "rotation", Vector3(0, PI / 2 + 0.25, 0), 0.4)
	await e.finished


func _drop() -> void:
	g.ui.hint("Silgi kırıntılarını bardağa sürükle", 5.0, 0.06)
	var held: Node3D = null
	var left := _crumbs.duplicate()
	var home := {}
	for c: Node3D in left:
		home[c] = c.global_position
	while not left.is_empty():
		await get_tree().process_frame
		if auto:
			left[0].global_position = CUP + Vector3(0, 0.15, 0)
			held = left[0]
			_down = false
		if _down and held == null:
			var near := 80.0
			for c: Node3D in left:
				var d := g.cam.unproject_position(c.global_position).distance_to(_at)
				if d < near:
					near = d
					held = c
			if held:
				Sound.fx("tab", -6.0)
		for c: Node3D in left:
			if c == held:
				if _down:
					var over := g.touch_plane(_at, CUP.y + 0.13)
					c.global_position = c.global_position.lerp(over, 0.45)
		if held and not _down:
			var f := held.global_position - CUP
			var on_screen := g.cam.unproject_position(CUP + Vector3(0, 0.07, 0)).distance_to(_at)
			if Vector2(f.x, f.z).length() < 0.05 or on_screen < 130.0:
				left.erase(held)
				var c := held
				var t := create_tween()
				t.tween_property(c, "global_position", CUP + Vector3(0, 0.12, 0), 0.10)
				t.tween_property(c, "global_position", CUP + Vector3(0, pot.surface(), 0), 0.16).set_ease(Tween.EASE_IN)
				t.tween_callback(func() -> void:
					c.visible = false
					pot.swirl = 0.6
					Sound.fx("pop", -2.0, randf_range(0.8, 1.3)))
				pot.magic += 0.045
				if auto:
					await get_tree().process_frame
			else: # missed the cup: back to its place
				create_tween().tween_property(held, "global_position", home[held], 0.25)
			held = null
	stars += 0.5
	await get_tree().create_timer(0.35).timeout
	Sound.fx("ding")


func _stir() -> void:
	g.ui.hint("Parmağını çevirerek karıştır. Çok hızlı değil!", 6.0, 0.06)
	_fill = 0.0
	_bar.visible = true
	var t := create_tween().set_parallel()
	t.tween_property(_spoon, "global_position", CUP + Vector3(0.02, 0.196, 0), 0.4)
	t.tween_property(_spoon, "rotation", Vector3(PI - 0.12, 0, 0.12), 0.4)
	await t.finished
	g.remark("onur3")
	var last := NAN
	var ang := 0.0
	var spills := 0
	var calm := 0.0
	var rate := 0.0 # radians a second, smoothed: touches do not arrive evenly
	var beat := 0.0
	while _fill < 1.0:
		await get_tree().process_frame
		var dt := _dt()
		var c := g.cam.unproject_position(CUP + Vector3(0, pot.surface(), 0))
		var turn := 0.0
		if _down:
			var a := (_at - c).angle()
			if not is_nan(last):
				turn = wrapf(a - last, -PI, PI)
			last = a
		else:
			last = NAN
		if auto:
			turn = 7.0 * dt
		ang += turn
		rate = lerpf(rate, absf(turn) / maxf(dt, 0.001), 1.0 - exp(-4.0 * dt))
		calm = maxf(calm - dt, 0.0)
		if rate > 22.0 and calm <= 0.0 and not auto:
			calm = 1.6
			spills += 1
			_fill = maxf(_fill - 0.08, 0.0)
			g.ui.hint("Yavaş, taşıyor!", 1.2, 0.06)
			Sound.fx("bubble")
		elif calm <= 0.0:
			_fill += minf(absf(turn), 1.2) * 0.017
		pot.swirl = clampf(pot.swirl + absf(turn) * 0.12, 0.0, 1.0)
		beat += absf(turn)
		if beat > PI:
			beat = 0.0
			Sound.fx("stir", -5.0, randf_range(0.9, 1.1))
		var o := Vector3(cos(ang), 0, sin(ang)) * 0.018
		_spoon.global_position = CUP + Vector3(0, 0.196, 0) + o * 1.6
		_spoon.rotation = Vector3(PI + o.z * 7.0, 0, -o.x * 7.0)
		pot.magic = maxf(pot.magic, lerpf(0.44, 1.0, _fill))
		if _fill > 0.45:
			pot.bubbling(true)
		_bar.queue_redraw()
	stars += 0.5 if spills == 0 else (0.25 if spills < 3 else 0.0)
	pot.magic = 1.0
	Sound.fx("sparkle")
	Sound.fx("bubble")
	_bar.visible = false
	g.ui.no_hint()
	var e := create_tween()
	e.tween_property(_spoon, "global_position", CUP + Vector3(0.02, 0.34, 0.1), 0.35)
	e.tween_property(_spoon, "scale", Vector3.ONE * 0.01, 0.15)
	await get_tree().create_timer(1.1).timeout
