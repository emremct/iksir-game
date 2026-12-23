class_name SmokeGame
extends MiniGame
## Up the hill from Karaköy. Under the Galata tower they share one cigarette: tap the friend who gets it next. Then on to Taksim.

const START := -3.0 ## metres along the way
const END := 100.0
const TALK := [["yol5", "yol6", "yol7"], ["yol8"], ["yol14", "yol15"]] ## between the passes, under the tower
const TOWER := Vector3(-5.6, 10.0, -47.6)
const STAND := [Vector3(0.28, 10.0, -51.0), Vector3(0.20, 10.0, -50.0), Vector3(0.96, 10.0, -49.4)]
const CENTRE := Vector3(1.35, 10.0, -50.55)
const BIN := Vector3(-0.75, 10.0, -51.75)

var boys: Array[Actor] = []
var holder := 1
var way := START
var passes := 0
var turns := [0, 0, 0]
var rest: Callable ## what they do on a bench after the cigarette; starts and ends in the dark
var _cig: Node3D
var _paper: Node3D
var _tip: Node3D
var _smoke: CPUParticles3D
var _breath: CPUParticles3D
var _asking := false
var _pick := -1
var _t := 0.0
var _side := [-0.78, 0.05, 0.86] ## places across the street
var _ahead := [0.10, 0.42, 0.0]
var _shot := 0
var _shot_t := 0.0
var _going := false
var _standing := false
var _lit := false


static func ground(m: float) -> float:
	if m < 8.0:
		return 0.0
	if m < 40.0:
		return (m - 8.0) * 0.3125 + 0.10
	if m < 54.0:
		return 10.0
	return minf(10.0 + (m - 54.0) * 0.125, 11.0)


## Sets the three on the street without starting.
func setup() -> void:
	_cig = Node3D.new()
	add_child(_cig)
	var filter := Props.make("cig")
	_cig.add_child(filter)
	_paper = Props.make("cig_paper")
	_cig.add_child(_paper)
	_tip = MeshInstance3D.new()
	(_tip as MeshInstance3D).mesh = Props.mesh("cig_tip")
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(1.0, 0.38, 0.08)
	(_tip as MeshInstance3D).material_override = m
	_cig.add_child(_tip)
	_smoke = _puffs(14, 1.6, 0.035, 0.20)
	_breath = _puffs(26, 1.5, 0.05, 0.30)
	_breath.one_shot = true
	_breath.explosiveness = 0.7
	for i in 3:
		boys[i].pose("slouch", 100.0)
		boys[i].steps_loud = 0.35 if i == 0 else 0.0
	_light(false)
	_place(0.0)


func _light(on: bool) -> void:
	_lit = on
	_cig.visible = on
	_smoke.emitting = on


func _puffs(n: int, life: float, small: float, big: float) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.amount = n
	p.lifetime = life
	p.local_coords = false
	p.emitting = false
	p.direction = Vector3(0, 1, 0)
	p.spread = 14.0
	p.initial_velocity_min = 0.10
	p.initial_velocity_max = 0.24
	p.gravity = Vector3(0.05, 0.10, 0)
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.billboard_keep_scale = true
	m.vertex_color_use_as_albedo = true
	m.albedo_color = Color(0.90, 0.84, 0.88, 0.34)
	var gt := GradientTexture2D.new()
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5)
	gt.fill_to = Vector2(0.5, 0.02)
	var gr := Gradient.new()
	gr.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0)])
	gt.gradient = gr
	m.albedo_texture = gt
	q.material = m
	p.mesh = q
	p.scale_amount_min = small
	p.scale_amount_max = small * 1.4
	var c := Curve.new()
	c.max_value = big / small
	c.add_point(Vector2(0, 1))
	c.add_point(Vector2(1, big / small))
	p.scale_amount_curve = c
	var r := Gradient.new()
	r.colors = PackedColorArray([Color(1, 1, 1, 0.9), Color(1, 1, 1, 0)])
	p.color_ramp = r
	add_child(p)
	return p


## On the avenue they keep off the rails.
func _aside() -> float:
	return 2.35 if way > 50.0 else 0.0


func _place(d: float) -> void:
	if _standing:
		for i in 3:
			boys[i].speed = 0.0
			boys[i].global_position = Look.STREET + STAND[i]
			var to: Vector3 = CENTRE - STAND[i]
			boys[i].rotation.y = atan2(to.x, to.z)
		_hold()
		return
	for i in 3:
		var m: float = way + _ahead[i]
		var a := boys[i]
		a.global_position = Look.STREET + Vector3(_side[i] + _aside(), ground(m), -m)
		a.rotation.y = lerp_angle(a.rotation.y, PI, 1.0 if d == 0.0 else 1.0 - exp(-6.0 * d))
		a.speed = 1.5 if _going else 0.0
	_hold()


func _hold() -> void:
	var a := boys[holder]
	var f := a.global_transform.basis.z
	var p := a.grip(0.02)
	_cig.global_position = p
	# in the mouth the lit end points away from the face, in the hand it points forward
	_cig.look_at(p - (f + Vector3(0, 0.25, 0)), Vector3.UP)
	var left := lerpf(1.0, 0.22, clampf(passes / 4.0, 0.0, 1.0))
	_paper.position = Vector3(0, 0, 0.006)
	_paper.scale = Vector3(1, 1, left)
	_tip.position = Vector3(0, 0, 0.006 + 0.055 * left)
	_smoke.global_position = _cig.global_transform * _tip.position
	Look.apply_light(Props.materials(_cig), Look.light_at(a.global_position))


func paint() -> void:
	if not _asking:
		return
	for i in 3:
		if i == holder:
			continue
		var p := g.cam.unproject_position(boys[i].head_position() + Vector3(0, 0.30, 0))
		var bob := sin(_t * 4.0 + i) * 6.0
		var c := p + Vector2(0, bob - 26)
		board.draw_circle(c, 46, Color(UI.INK, 0.6), true, -1, true)
		board.draw_circle(c, 40, UI.GREEN, true, -1, true)
		text(UI.NAMES[boys[i].who][0], c + Vector2(-60, 9), 25, UI.INK, 120, 0)


func touched(p: Vector2) -> void:
	if not _asking:
		return
	var near := 190.0
	for i in 3:
		if i == holder:
			continue
		var h := g.cam.unproject_position(boys[i].head_position())
		var b := g.cam.unproject_position(boys[i].global_position + Vector3(0, 0.9, 0))
		var d := minf(h.distance_to(p), b.distance_to(p))
		if d < near:
			near = d
			_pick = i


func _process(d: float) -> void:
	if boys.is_empty() or _cig == null:
		return
	_t += d
	if _going:
		way = minf(way + d * 1.55, END)
	_place(d)
	_camera(d)
	board.queue_redraw()


func _camera(d: float) -> void:
	_shot_t += d
	if _standing:
		_tower_camera()
		return
	if not _asking and _shot_t > 9.0:
		_cut()
	var m := way + 0.2
	var c := Look.STREET + Vector3(0.04 + _aside(), ground(m), -m)
	var k := _shot_t * 0.03
	var up := 0.3125 if way > 8.0 and way < 40.0 else 0.0
	var from: Vector3
	var to := c + Vector3(0, 1.32, 0)
	match _shot % 4:
		0:
			from = c + Vector3(0.5 - k, 1.45 + up * 2.6, -2.9 - k)
		1: # from behind, up the street
			from = c + Vector3(-0.5 + k, 1.75 - up * 2.2, 3.3)
			to = c + Vector3(-1.2 if way < 46.0 else 0.0, 1.75 + up * 7.0, -6)
		2:
			from = c + Vector3(-0.9 + k, 1.62 + up * 2.0, -2.5)
		3:
			from = c + Vector3(1.0, 2.2 - up * 3.2, 4.6 - k * 3.0)
			to = c + Vector3(-0.6, 2.3 + up * 9.0, -8)
	g.cine.global_transform = Game.view(from, to)


## Under the tower: the friends in front, the lit windows above them.
func _tower_camera() -> void:
	var o := Look.STREET
	var k := minf(_shot_t * 0.03, 0.5)
	match 0 if _asking else _shot % 3:
		0:
			g.cam_to(o + Vector3(2.95 - k * 0.4, 11.42, -51.55), o + Vector3(-1.2, 11.95, -49.2), 50.0)
		1: # from the ground up
			g.cam_to(o + Vector3(2.75, 10.6, -51.9 + k), o + Vector3(-2.2, 13.7 + k * 1.5, -48.8), 68.0)
		2: # the whole square
			g.cam_to(o + Vector3(3.7 - k, 11.3, -58.2), o + Vector3(-3.0, 17.2, -48.0), 74.0)


func _cut(to := -1) -> void:
	_shot = _shot + 1 if to < 0 else to
	_shot_t = 0.0
	if g._cine_tween:
		g._cine_tween.kill()
	g._fov([42.0, 54.0, 40.0, 58.0][_shot % 4], 0.0)


## The whole way. Returns when they stand in front of the monument.
func play() -> void:
	open()
	# up the steps
	_going = true
	_cut(0)
	await pause(2.2)
	await g.ui.fade(1.0, 0.3)
	way = 21.0
	_cut(1)
	g.ui.fade(0.0, 0.3)
	await g.say("yol21", 0.3)
	await g.say("yol22", 0.3)
	_cut(0)
	while way < 38.0:
		if auto:
			way = maxf(way, 36.0)
		await frame()
	await tower()
	if rest.is_valid():
		set_process(false)
		await rest.call()
		for b in boys:
			b.pose("slouch", 100.0)
		set_process(true)
		g.ui.pause_button(true)
	# along the avenue
	Sound.ambience("street")
	way = 57.0
	_going = true
	_cut(0)
	g.ui.fade(0.0, 0.4)
	for id: String in ["yol9", "yol10", "yol11", "yol12", "yol13"]:
		await g.say(id, 0.25)
		if id == "yol10":
			g.remark("yol16")
			await pause(1.6)
	while way < END - 0.1:
		if auto:
			way = maxf(way, END - 1.0)
		await frame()
	_going = false
	close()


## One cigarette at the foot of the Galata tower.
func tower() -> void:
	_going = false
	set_process(false)
	var o := Look.STREET
	await g.ui.fade(1.0, 0.35)
	_standing = true
	_place(0.0)
	for b in boys:
		b.settle()
	var bin := Props.make("bin")
	add_child(bin)
	bin.global_position = o + BIN
	Props.light(bin)
	# the tower over the roofs, with the evening behind it
	g.shot(o + Vector3(15.0, 34.5, -84.0), o + Vector3(-3.4, 34.2, -46.0), 40.0, Vector3(-2.2, -1.0, 1.6), 6.5)
	g.ui.fade(0.0, 0.4)
	await pause(1.2)
	await g.say("yol23", 1.6)
	set_process(true)
	_shot = 1
	_cut(1)
	await g.say("yol2", 0.25)
	_cut(0)
	await g.say("yol3", 0.25)
	await g.say("yol4", 0.2)
	_light(true)
	boys[holder].pose("smoke", 6.0)
	Sound.fx("lighter")
	await _puff()
	for i in TALK.size():
		await _pass()
		_cut([1, 2, 0][i])
		await _puff()
		for id: String in TALK[i]:
			await g.say(id, 0.25)
		if i == 2:
			await g.snap("kulenin dibi")
	await _pass()
	await _puff()
	# out, and into the bin
	_cut(0)
	boys[holder].pose("pass", 7.0)
	await pause(0.6)
	_light(false)
	Sound.fx("tab")
	g.ui.hint("Söndürüldü, çöpe atıldı.", 1.8, 0.12)
	boys[holder].pose("slouch", 6.0)
	await pause(1.6)
	await g.ui.fade(1.0, 0.4)
	_standing = false
	bin.queue_free()


func _pass() -> void:
	_pick = -1
	_asking = true
	boys[holder].pose("pass", 8.0)
	if passes < 2:
		g.ui.hint("Sigarayı kime uzatsın? Arkadaşına dokun.", 5.0, 0.12)
	var waited := 0.0
	while _pick < 0:
		await frame()
		waited += get_process_delta_time()
		var other := (holder + 1 + randi() % 2) % 3
		if auto or waited > 14.0:
			_pick = other
	_asking = false
	g.ui.no_hint()
	var from := holder
	var to := _pick
	boys[from].gaze = boys[to]
	boys[to].gaze = boys[from]
	boys[to].pose("pass", 9.0)
	await pause(0.45)
	Sound.fx("tab", -10.0)
	holder = to
	passes += 1
	turns[to] += 1
	boys[from].pose("slouch", 6.0)
	await pause(0.3)
	boys[from].gaze = null
	boys[to].gaze = null


func _puff() -> void:
	var a := boys[holder]
	a.pose("smoke", 6.0)
	await pause(0.9)
	(_tip as MeshInstance3D).scale = Vector3.ONE * 1.5
	await pause(0.55)
	(_tip as MeshInstance3D).scale = Vector3.ONE
	a.pose("cig", 6.0)
	await pause(0.35)
	var f := a.global_transform.basis.z
	_breath.global_position = a.head_position() + f * 0.15 - Vector3(0, 0.10, 0)
	_breath.direction = f + Vector3(0, 0.25, 0)
	_breath.initial_velocity_min = 0.7
	_breath.initial_velocity_max = 1.7
	_breath.restart()
	_breath.emitting = true
	Sound.fx("exhale", -6.0)
	await pause(0.6)
