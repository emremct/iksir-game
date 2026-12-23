class_name StealthGame
extends Node3D
## Invisible Onur: only his shoes can be seen, and only a pair of shoes that walks is suspicious.

const EXAM := Vector3(-9.05, 0.768, 2.62)
const TOAST := Vector3(22.36, 1.055, 1.35)
const EXIT := Vector3(17.9, 0.4, 8.2)

var g: Game
var story: Story
var suspicion := 0.0
var step := 0 ## 0 exam, 1 toast, 2 yard
var watchers: Array[Dictionary] = []
var caught_times := 0
var carried: Node3D
var _exam: Node3D
var _toast: Node3D
var _check := Vector3(-3.1, 0, 3.5)
var _check_yaw := PI
var _busy := false
var _acted := false
var _lie := 0.0
var _joke := false
var _hall_told := false


func play() -> void:
	var onur: Actor = g.people.onur
	_exam = Props.make("exam")
	add_child(_exam)
	_exam.global_position = EXAM
	_exam.rotation.y = 0.5
	Props.light(_exam)
	_toast = Props.make("sosisli+mayo+tray")
	add_child(_toast)
	_toast.global_position = TOAST
	_toast.get_child(0).position.y = 0.004
	_toast.get_child(1).position.y = 0.004
	Props.light(_toast)
	var cafer := g.place("cafer", Vector3(6, 0, -1.7), -PI / 2, "back")
	var kan := g.place("kantinci", Vector3(23.2, 0, 0.6), -PI / 2, "idle")
	var hazal := g.place("hazal", Vector3(-1.2, 0, -2.6), PI / 2, "folded")
	watchers = [
		{"a": cafer, "pts": [Vector3(-12.0, 0, -1.7), Vector3(13.5, 0, -1.7)], "i": 0, "v": 1.25, "wait": 0.0, "far": 6.2, "half": 27.0, "look": 0.0},
		{"a": hazal, "turn": [PI / 2, PI, -PI / 2, PI], "i": 0, "t": 0.0, "each": 2.8, "far": 4.2, "half": 25.0},
		{"a": kan, "turn": [-PI / 2 - 0.75, PI, -PI / 2 + 0.75, PI / 2 + 0.4], "i": 0, "t": 0.0, "each": 2.6, "far": 5.4, "half": 25.0},
	]
	for w in watchers:
		w.cone = _cone()
		w.sees = false
	g.ui.acted.connect(_on_act)
	g.player.put(_check, _check_yaw)
	await g.play_as(onur, true)
	g.ui.goal("Öğretmenler odasından sınav sorularını al")
	g.ui.hint("Biri bakarken dur! Duran ayakkabıdan kimse şüphelenmez.", 6.0)
	while step < 3:
		await get_tree().process_frame
		if not _busy:
			_tick(get_process_delta_time())
	g.ui.acted.disconnect(_on_act)
	g.ui.danger = 0.0
	g.ui.action = ""
	g.goal_at = Vector3.INF
	g.player.enabled = false
	g.ui.controls = false
	Sound.fx("fanfare", -4.0)
	await g.ui.fade(1.0, 0.6)
	for w in watchers:
		w.a.gaze = null
		w.a.gaze_at = Vector3.INF
	g.ui.goal("")


func _on_act() -> void:
	_acted = true


func _cone() -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = ArrayMesh.new()
	m.material_override = Look.material("cone")
	add_child(m)
	return m


func _tick(dt: float) -> void:
	var p := g.player.global_position
	var walking: bool = g.player.moving > 0.12
	var worst := 0.0
	for w in watchers:
		_move_watcher(w, dt)
		var k := _sees(w, p)
		w.sees = k > 0.0
		if k > 0.0 and walking:
			worst = maxf(worst, k)
		_draw_cone(w)
	if worst > 0.0:
		if suspicion < 0.02:
			Sound.fx("alert", -4.0)
		suspicion += dt * lerpf(0.75, 2.3, worst)
	else:
		suspicion = maxf(suspicion - dt * 0.7, 0.0)
	g.ui.danger = suspicion
	g.ui._layer.queue_redraw()
	for w in watchers:
		(w.cone.material_override as ShaderMaterial).set_shader_parameter("alarm", suspicion if w.sees else 0.0)
	if suspicion >= 1.0:
		_caught()
		return
	# the stolen thing floats along, and lies on the floor when he stands still
	if carried:
		_lie = move_toward(_lie, 0.0 if walking else 1.0, dt * 4.0)
		var f := g.player.actor.global_transform.basis.z
		carried.global_position = p + f * 0.24 + Vector3(0, lerpf(0.82 + 0.03 * sin(Time.get_ticks_msec() * 0.008), 0.012, smoothstep(0.0, 1.0, _lie)), 0)
		carried.rotation = Vector3(lerpf(0.9, 0.0, _lie), g.player.actor.rotation.y, 0)
		Props.light(carried)
	var cafer: Dictionary = watchers[0]
	if cafer.sees and not walking and not _joke and cafer.a.global_position.distance_to(p) < 2.6:
		_joke = true
		g.remark("h3")
	var goal: Vector3 = [EXAM, TOAST, EXIT][step]
	g.goal_at = goal + Vector3(0, 0.3, 0)
	var near := Vector2(goal.x - p.x, goal.z - p.z).length()
	if step < 2:
		g.ui.action = "Al" if near < (1.35 if step == 0 else 1.5) else ""
		Props.glint(_exam if step == 0 else _toast, Vector3(0.3, 0.9, 0.55) * (0.12 + 0.10 * sin(Time.get_ticks_msec() * 0.005)))
		if g.ui.action != "" and _acted:
			_grab()
	elif near < 1.1:
		step = 3
	_acted = false


func _grab() -> void:
	var it := _exam if step == 0 else _toast
	Props.glint(it, Vector3.ZERO)
	Sound.fx("paper" if step == 0 else "ding")
	if step == 0:
		g.remark("g4")
		_check = Vector3(-9.1, 0, 0.9)
		_check_yaw = PI
		get_tree().create_timer(4.0).timeout.connect(func() -> void:
			if step == 1 and not _busy:
				g.remark("g5"))
		watchers[0].v = 1.45
		g.ui.goal("Kantinden sosislini al")
	else:
		carried.visible = false
		var k: Actor = watchers[2].a
		k.gaze_at = TOAST
		g.remark("k1")
		get_tree().create_timer(2.6).timeout.connect(func() -> void:
			if step == 2 and not _busy:
				g.remark("g6"))
		_check = Vector3(21.4, 0, 1.4)
		_check_yaw = -PI / 2
		g.ui.goal("Bahçeye kaç!")
	carried = it
	step += 1


func _move_watcher(w: Dictionary, dt: float) -> void:
	var a: Actor = w.a
	if w.has("pts"):
		if w.wait > 0.0:
			w.wait -= dt
			a.speed = 0.0
			w.look += dt
			a.gaze_at = a.global_position + a.global_transform.basis.z * 3.0 + a.global_transform.basis.x * sin(w.look * 2.2) * 2.4 + Vector3(0, 1.0, 0)
			return
		a.gaze_at = Vector3.INF
		var t: Vector3 = w.pts[w.i]
		var d := t - a.global_position
		if d.length() < 0.06:
			w.i = (w.i + 1) % w.pts.size()
			w.wait = 1.8
			w.look = 0.0
			return
		var to := atan2(d.x, d.z)
		a.rotation.y = rotate_toward(a.rotation.y, to, dt * 2.6)
		if absf(angle_difference(a.rotation.y, to)) < 0.5:
			a.speed = w.v
			a.global_position = a.global_position.move_toward(t, w.v * dt)
		else:
			a.speed = 0.0
	else:
		w.t += dt
		if w.t > w.each:
			w.t = 0.0
			w.i = (w.i + 1) % w.turn.size()
		a.rotation.y = rotate_toward(a.rotation.y, w.turn[w.i], dt * 2.4)


## 0 = cannot see the shoes, otherwise how close they are (0..1].
func _sees(w: Dictionary, p: Vector3) -> float:
	var a: Actor = w.a
	var d := p - a.global_position
	d.y = 0.0
	if d.length() > w.far or d.length() < 0.05:
		return 0.0
	if d.length() > 0.7 and rad_to_deg(absf(angle_difference(a.rotation.y, atan2(d.x, d.z)))) > w.half:
		return 0.0
	if _blocked(a.global_position + Vector3(0, 1.5, 0), p + Vector3(0, 0.12, 0)):
		return 0.0
	return clampf(1.0 - d.length() / float(w.far), 0.08, 1.0)


func _blocked(from: Vector3, to: Vector3) -> bool:
	return not get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, 1)).is_empty()


func _draw_cone(w: Dictionary) -> void:
	var a: Actor = w.a
	var c: MeshInstance3D = w.cone
	var near := a.global_position.distance_to(g.player.global_position) < 17.0
	c.visible = near
	if not near:
		return
	c.global_position = Vector3(a.global_position.x, 0.022, a.global_position.z)
	var n := 18
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var space := get_world_3d().direct_space_state
	var tip := Vector3.ZERO
	var last := Vector3.ZERO
	for i in n + 1:
		var k := float(i) / n
		var ang := a.rotation.y + deg_to_rad(lerpf(-w.half, w.half, k))
		var dir := Vector3(sin(ang), 0, cos(ang))
		var from := c.global_position + Vector3(0, 0.5 if w != watchers[2] else 1.2, 0)
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + dir * float(w.far), 1))
		var r: float = w.far if hit.is_empty() else from.distance_to(hit.position)
		var e := dir * r
		if i > 0:
			v.append_array([tip, e, last])
			uv.append_array([Vector2(0.5, 0), Vector2(k, r / w.far), Vector2(k - 1.0 / n, last.length() / w.far)])
		last = e
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_TEX_UV] = uv
	var m: ArrayMesh = c.mesh
	m.clear_surfaces()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)


func _caught() -> void:
	_busy = true
	caught_times += 1
	g.player.enabled = false
	g.ui.controls = false
	g.ui.action = ""
	g.ui.no_hint()
	g.goal_at = Vector3.INF
	var by: Actor = watchers[0].a
	for w in watchers:
		if w.sees:
			by = w.a
	by.speed = 0.0
	var p := g.player.global_position
	by.face(p)
	by.gaze_at = p
	by.mood = 1.0
	by.pose("shock", 14.0)
	Sound.fx("wah", -4.0)
	var d := (p - by.global_position)
	d.y = 0
	var side := d.normalized().rotated(Vector3.UP, 0.5)
	g.in_scene = true
	g.cine.priority = 20
	g.shot(by.global_position + side * 1.7 + Vector3(0, 1.3, 0), by.global_position + Vector3(0, 1.42, 0), 46.0)
	await g.say("h1" if caught_times % 2 == 1 else "h2", 0.2) if by.who == "cafer" else await _gasp()
	await g.ui.fade(1.0, 0.35)
	by.pose("back" if by.who == "cafer" else ("folded" if by.who == "hazal" else "idle"))
	by.mood = 0.0
	by.gaze_at = Vector3.INF
	suspicion = 0.0
	g.ui.danger = 0.0
	# start again from the last safe place, with the teacher far away
	watchers[0].a.global_position = Vector3(6.0 if _check.x < 0.0 else -4.0, 0, -1.7)
	watchers[0].i = 0
	g.player.put(_check, _check_yaw)
	g.in_scene = false
	await g.play_as(g.people.onur, true)
	g.player.look_along(_check_yaw)
	g.ui.fade(0.0, 0.4)
	g.ui.hint("Yakalandın! Bakışlar sana dönünce hemen dur.", 4.0)
	_busy = false


func _gasp() -> void:
	Sound.fx("alert")
	g.ui.subtitle("n", "Bu ayakkabılar yürüyor!")
	await g.wait(1.5)
	g.ui.no_subtitle()
