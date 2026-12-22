class_name Story
extends Node
## The film, chapter by chapter, with something to do in each.

const DESK := Vector3(-2.15, 0.74, 3.6)
const SEAT_X := -1.56
const BOARD := Vector3(-4.97, 1.72, 3.6)

var g: Game
var bag: Array[Node3D] = [] ## props of the running chapter
var spots: Array[Dictionary] = [] ## things the player can use: at, label, do, r
var have := {}
var _busy := false
static var _jumped := false
var _ball: RigidBody3D
var _walkers: Array = []
var _scolded := -99.0
var _talked := {}


func _p(n: String) -> Actor:
	return g.people[n]


func add_prop(names: String, at: Vector3, yaw := 0.0) -> Node3D:
	var n := Props.make(names)
	g.add_child(n)
	n.global_position = at
	n.rotation.y = yaw
	Props.light(n)
	bag.append(n)
	return n


func clear() -> void:
	var materials := []
	for n in bag:
		if is_instance_valid(n):
			for m: GeometryInstance3D in n.find_children("*", "GeometryInstance3D", true, false):
				materials.append(m.material_override)
				if m is MeshInstance3D:
					for i in m.get_surface_override_material_count():
						materials.append(m.get_surface_override_material(i))
			n.queue_free()
	# the renderer may still hold the freed meshes for a moment, so their materials go last
	get_tree().create_timer(0.5).timeout.connect(func() -> void: materials.clear())
	bag.clear()
	spots.clear()
	_walkers.clear()
	g.goal_at = Vector3.INF
	g.ui.action = ""
	g.ui.items([])


# ================================================================== title

func title() -> void:
	clear()
	g.hide_all()
	g.cine.priority = 20
	g.place("omer", Vector3(SEAT_X, 0, 4.4), Game.W, "sit")
	g.place("onur", Vector3(SEAT_X, 0, 3.6), Game.W, "sit_bored")
	g.place("emre", Vector3(SEAT_X, 0, 2.8), Game.W, "sit")
	_p("omer").pose_mix("think", "sit", 100.0)
	var pot := Potion.new()
	g.add_child(pot)
	bag.append(pot)
	pot.global_position = Vector3(-2.32, 0.741, 3.35)
	pot.level = 0.74
	pot.magic = 1.0
	pot.bubbling(true)
	g.shot(Vector3(-3.75, 1.22, 3.35), Vector3(-1.6, 1.34, 3.6), 44.0, Vector3(0.15, 0.03, 0.45), 26.0)
	Sound.music("title")
	Sound.ambience("murmur")
	var list := [["Oyna", "new"]]
	if g.finished:
		list.append(["Bölümler", "chapters"])
	elif g.reached > 0:
		list = [["Devam et", "continue"], ["Baştan başla", "new"], ["Bölümler", "chapters"]]
	list.append(["Müzik: " + ("açık" if Sound.music_on else "kapalı"), "music_t"])
	g.ui.menu("", list, 0.0, true)
	g.ui.logo()
	g.ui.move_turn_up()
	g.ui.fade(0.0, 0.8)
	# opening the page with ?bolum=4 starts at chapter 4
	if OS.has_feature("web") and not _jumped:
		_jumped = true
		var to := int(str(JavaScriptBridge.eval("new URLSearchParams(location.search).get('bolum')||0")))
		if to >= 1 and to <= 8:
			g.ui.chosen.emit.call_deferred("ch%d" % to)
	while true:
		var id: String = await g.ui.chosen
		match id:
			"new":
				await _leave_title()
				run(1)
				return
			"continue":
				await _leave_title()
				run(clampi(g.reached, 1, 8))
				return
			"music_t":
				Sound.music_on = not Sound.music_on
				g.save(g.reached)
				title_menu_again(list)
			"chapters":
				var names := ["Fikir", "Malzemeler", "Formül", "Karışım", "Kura", "İksir", "Görünmez", "Son"]
				var l := []
				for i in mini(g.reached, 8):
					l.append(["%d. %s" % [i + 1, names[i]], "ch%d" % (i + 1)])
				chapter_menu(l)
			"back":
				g.ui.menu("", list, 0.0, true)
				g.ui.logo()
				g.ui.move_turn_up()
			_:
				if id.begins_with("ch"):
					await _leave_title()
					run(int(id.substr(2)))
					return


func title_menu_again(list: Array) -> void:
	list[-1][0] = "Müzik: " + ("açık" if Sound.music_on else "kapalı")
	g.ui.menu("", list, 0.0, true)
	g.ui.logo()
	g.ui.move_turn_up()


func chapter_menu(l: Array) -> void:
	g.ui.close_menu()
	g.ui.menu("Bölümler", [], 0.72)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 16)
	grid.add_theme_constant_override("v_separation", 12)
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	for i: Array in l:
		grid.add_child(g.ui.button(i[0], g.ui.chosen.emit.bind(i[1]), 28, 330))
	var v: Control = g.ui._menu.get_child(0)
	v.add_child(grid)
	var b := g.ui.button("Geri", g.ui.chosen.emit.bind("back"), 28, 220, true)
	b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(b)


func _leave_title() -> void:
	await g.ui.fade(1.0, 0.5)
	g.ui.close_menu()
	clear()


func run(chapter: int) -> void:
	while chapter <= 8:
		g.save(chapter)
		if not g.saving:
			g.reached = chapter
		clear()
		g.hide_all()
		g.begin_scene()
		match chapter:
			1: await idea()
			2: await ingredients()
			3: await formula()
			4: await mixing()
			5: await lots()
			6: await drink()
			7: await invisible()
			8: await ending()
		chapter += 1
	await g.ui.fade(1.0, 0.8)
	g.finished = true
	g.save(8)
	g.end_scene()
	title()


## The three at the front desk.
func seat_boys() -> void:
	g.place("omer", Vector3(SEAT_X, 0, 4.4), Game.W, "sit")
	g.place("onur", Vector3(SEAT_X, 0, 3.6), Game.W, "sit")
	g.place("emre", Vector3(SEAT_X, 0, 2.8), Game.W, "sit")


func single(who: String, side := 0.0, fov := 34.0) -> void:
	var a := _p(who)
	var h := a.head_position() - Vector3(0, 0.06, 0)
	var f := Vector3(sin(a.rotation.y + side), 0, cos(a.rotation.y + side))
	g.shot(h + f * 1.45 + Vector3(0, 0.08, 0), h - Vector3(0, 0.05, 0), fov, f * -0.12, 5.0)


# ================================================================== 1 the idea

func idea() -> void:
	var u := g.ui
	Sound.music("idle")
	Sound.ambience("murmur")
	seat_boys()
	var omer := _p("omer")
	var onur := _p("onur")
	var emre := _p("emre")
	emre.pose("sit_bored", 100.0)
	onur.pose("sit_bored", 100.0)
	for a: Actor in [omer, onur, emre]:
		a.smile = -0.2
	g.shot(Vector3(-13.5, 2.6, 22), Vector3(2, 2.4, 6), 50.0, Vector3(1.6, 0.2, -1.2), 9.0)
	u.fade(0.0, 1.0)
	await g.wait(0.8)
	await g.say("n1", 1.2)
	g.shot(Vector3(3.6, 1.9, 1.2), Vector3(-3.2, 1.0, 4.0), 58.0, Vector3(-0.9, -0.15, 0.3), 8.0)
	await g.say("n2", 0.6)
	single("emre", 0.25)
	emre.gaze = onur
	await g.say("emre1")
	single("onur", -0.2)
	onur.pose("sit")
	onur.gaze = emre
	await g.say("onur1")
	single("omer", -0.2)
	omer.pose_mix("think", "sit")
	omer.gaze_at = Vector3(-4, 3.0, 4.6)
	await g.say("omer1", 0.7)
	await g.say("n3", 0.2)
	Sound.fx("ding")
	omer.mood = 1.0
	omer.smile = 0.9
	omer.gaze = null
	omer.gaze_at = Vector3.INF
	omer.pose_mix("point_up", "sit", 14.0)
	g.shot(Vector3(-3.1, 1.25, 4.15), Vector3(-1.5, 1.2, 4.35), 40.0, Vector3(0.35, 0, 0.05), 3.0)
	await g.say("omer2")
	g.shot(Vector3(-3.9, 1.45, 3.5), Vector3(-1.5, 1.0, 3.55), 46.0, Vector3(0.2, 0, 0), 6.0)
	omer.pose("sit")
	omer.gaze = emre
	onur.gaze = omer
	emre.gaze = omer
	emre.pose("sit")
	emre.mood = 0.8
	await g.say("emre2")
	single("omer", 0.3)
	omer.pose_mix("offer_both", "sit")
	await g.say("omer3")
	single("onur", 0.0, 30.0)
	onur.mood = 1.0
	onur.smile = 0.9
	await g.say("onur2")
	single("emre", 0.2)
	emre.pose_mix("shrug", "sit")
	emre.smile = 0.4
	emre.mood = 0.0
	await g.say("emre3")
	g.shot(Vector3(-3.9, 1.45, 3.5), Vector3(-1.5, 1.0, 3.55), 46.0, Vector3(-0.3, 0.1, 0), 6.0)
	for a: Actor in [omer, onur, emre]:
		a.pose_mix("cheer", "sit", 12.0)
		a.smile = 1.0
		a.gaze = null
	await g.say("n4", 0.8)
	omer.pose("sit")
	emre.pose("sit")
	onur.pose("sit")
	emre.gaze = omer
	onur.gaze = omer
	single("omer", 0.25)
	await g.say("m1")
	single("emre", 0.2)
	await g.say("m2")
	single("onur", -0.2)
	await g.say("m3")
	await u.fade(1.0, 0.4)
	g.end_scene()


# ================================================================== 2 the ingredients

func ingredients() -> void:
	var u := g.ui
	Sound.music("idle")
	Sound.ambience("murmur")
	have = {"chalk": false, "crumbs": false, "cup": false, "cola": false, "cola2": false}
	_talked = {}
	g.place("omer", Vector3(-3.05, 0, 5.2), PI)
	g.place("onur", Vector3(SEAT_X, 0, 3.6), Game.W, "sit")
	g.place("emre", Vector3(-4.35, 0.12, 2.35), Game.W, "write")
	var k := g.place("kantinci", Vector3(23.2, 0, -0.2), Game.W, "idle")
	g.place("elif", Vector3(5.5, 0, -0.50), PI, "sit_bench")
	_p("elif").seat = 0.46
	g.place("mert", Vector3(6, 0, 17), 0.0)
	g.place("hoca", Vector3(-6, 0, -2.2), PI / 2, "back")
	for a: Actor in [_p("onur"), _p("emre"), k, _p("elif")]:
		a.gaze = _p("omer")
	_walkers = [
		{"a": _p("hoca"), "pts": [Vector3(12.5, 0, -2.2), Vector3(-11, 0, -2.2)], "i": 0, "v": 1.05, "wait": 0.0},
	]
	_spawn_ball(Vector3(4.5, 0.12, 18))
	var chalk := add_prop("chalkbox", Vector3(-4.925, 0.99, 3.05), PI / 2)
	spots.append({"id": "chalk", "at": Vector3(-4.7, 1.05, 3.05), "label": "Al", "node": chalk, "r": 1.35, "do": func() -> void: await take("chalk", chalk, "m4")})
	var crumbs := add_prop("crumbs+eraser", Vector3(1.45, 0.737, 5.55), 0.5)
	crumbs.get_child(1).position = Vector3(0.07, 0, 0.03)
	spots.append({"id": "crumbs", "at": Vector3(1.45, 0.82, 5.55), "label": "Topla", "node": crumbs, "r": 1.3, "do": func() -> void: await take("crumbs", crumbs, "m5")})
	spots.append({"id": "kantin", "at": Vector3(22.7, 1.5, -0.2), "label": "İste", "r": 2.0, "do": _canteen})
	var cola := add_prop("cola+cap", Vector3(1.55, 0.467, 10.62))
	spots.append({"id": "cola2", "at": Vector3(1.55, 0.72, 10.62), "label": "Al", "node": cola, "r": 1.5, "do": func() -> void: await take("cola2", cola, "m10")})
	spots.append({"id": "elif", "at": Vector3(5.5, 1.35, -0.62), "label": "Konuş", "r": 1.3, "free": true, "do": func() -> void: await _chat("elif", "m11")})
	player_items()
	g.end_scene()
	await g.play_as(_p("omer"))
	u.goal("Malzemeleri topla")
	player_items()
	u.fade(0.0, 0.6)
	u.hint("Sol parmağınla yürü, sağ parmağınla etrafa bak", 6.0)
	await _free_roam(func() -> bool: return have.values().all(func(v: bool) -> bool: return v))
	Sound.fx("fanfare", -6.0)
	u.goal("Sınıfa dön")
	player_items()
	g.remark("m14")
	spots.clear()
	var back := Vector3(-3.0, 1.4, 2.3)
	spots.append({"id": "back", "at": back, "label": "Göster", "r": 1.7, "do": func() -> void: have.back = true})
	have.back = false
	await _free_roam(func() -> bool: return have.back)
	g.player.enabled = false
	u.controls = false
	await u.fade(1.0, 0.4)


func player_items() -> void:
	g.ui.items([["chalk", have.chalk], ["crumbs", have.crumbs], ["cup", have.cup], ["cola", have.cola], ["cola", have.cola2]])


func _spawn_ball(at: Vector3) -> void:
	_ball = RigidBody3D.new()
	_ball.collision_layer = 4
	_ball.collision_mask = 1
	_ball.mass = 0.4
	_ball.linear_damp = 0.55
	_ball.angular_damp = 0.8
	_ball.continuous_cd = true
	var m := PhysicsMaterial.new()
	m.bounce = 0.6
	_ball.physics_material_override = m
	var s := CollisionShape3D.new()
	var q := SphereShape3D.new()
	q.radius = 0.11
	s.shape = q
	_ball.add_child(s)
	var v := Props.make("ball")
	v.position.y = -0.11
	_ball.add_child(v)
	g.add_child(_ball)
	_ball.global_position = at
	Props.light(v)
	bag.append(_ball)


## Lets the player walk about until `done` says so. Finds what can be used nearby and points at the nearest goal.
func _free_roam(done: Callable) -> void:
	var goals := 0
	while not done.call():
		await get_tree().process_frame
		if _busy:
			continue
		var p := g.player.global_position
		var best := {}
		var near := INF
		var goal := {}
		var gd := INF
		for s in spots:
			var d: float = Vector2(s.at.x - p.x, s.at.z - p.z).length()
			if d < s.r and d < near:
				near = d
				best = s
			if not s.has("free") and d < gd:
				gd = d
				goal = s
			if s.has("node") and is_instance_valid(s.node):
				Props.glint(s.node, Vector3(0.3, 0.9, 0.55) * (0.10 + 0.10 * sin(Time.get_ticks_msec() * 0.005)))
		g.ui.action = best.get("label", "")
		g.goal_at = goal.at + Vector3(0, 0.25, 0) if not goal.is_empty() else Vector3.INF
		if not best.is_empty() and _acted_now():
			_busy = true
			g.ui.action = ""
			var f: Callable = best.do
			await f.call()
			_busy = false
		_roam_extras()
		goals += 1
	g.ui.action = ""
	g.goal_at = Vector3.INF


var _acted := false
func _acted_now() -> bool:
	if not g.ui.acted.is_connected(_on_act):
		g.ui.acted.connect(_on_act)
	var a := _acted
	_acted = false
	return a


func _on_act() -> void:
	_acted = true


func _roam_extras() -> void:
	var dt := get_process_delta_time()
	var pl := g.player
	var p := pl.global_position
	Sound.ambience("birds" if Look.zone_at(p) == "outside" else "murmur")
	for w: Dictionary in _walkers:
		var a: Actor = w.a
		if w.wait > 0.0:
			w.wait -= dt
			a.speed = 0.0
			continue
		var t: Vector3 = w.pts[w.i]
		var d := t - a.global_position
		if a.global_position.distance_to(p) < 0.9 and (p - a.global_position).dot(d) > 0.0:
			a.speed = 0.0
			a.gaze = pl.actor
			continue
		a.speed = w.v
		a.rotation.y = lerp_angle(a.rotation.y, atan2(d.x, d.z), 1.0 - exp(-5.0 * dt))
		a.global_position = a.global_position.move_toward(t, w.v * dt)
		if d.length() < 0.05:
			w.i = (w.i + 1) % w.pts.size()
			w.wait = 1.2
	# the teacher minds running in the corridor
	var hoca := _p("hoca")
	var now := Time.get_ticks_msec() / 1000.0
	if hoca.visible and pl.actor.speed > 3.0 and hoca.global_position.distance_to(p) < 3.6 and Look.zone_at(p) == "hall" and now - _scolded > 25.0:
		_scolded = now
		hoca.gaze = pl.actor
		g.remark("m13")
	if _ball and is_instance_valid(_ball):
		var b := _ball.global_position - p
		b.y = 0
		if b.length() < 0.42 and pl.actor.speed > 0.4:
			_ball.apply_central_impulse((b.normalized() * (1.0 + pl.actor.speed * 0.55) + Vector3(0, 0.45, 0)) * 0.4 * 0.9)
			Sound.fx("step1", 0.0, 1.5)
		var mert := _p("mert")
		if mert.visible:
			_mert_plays(mert, dt)
		var q := _ball.global_position
		if q.z > 18.95 and q.z < 21.95 and q.y < 2.1 and ((q.x < -10.0 and q.x > -10.9) or (q.x > 16.0 and q.x < 16.9)):
			Sound.fx("fanfare", -3.0)
			g.ui.card("GOOOL!", 0.9)
			_ball.linear_velocity = Vector3.ZERO
			_ball.angular_velocity = Vector3.ZERO
			_ball.global_position = Vector3(3, 0.4, 20.5)


## Mert chases the ball on the pitch and kicks it about.
func _mert_plays(m: Actor, dt: float) -> void:
	var b := _ball.global_position
	var d := b - m.global_position
	d.y = 0
	if absf(b.x - 3) > 13.0 or absf(b.z - 20.5) > 8.0 or d.length() > 25.0:
		m.speed = 0.0
		m.gaze_at = b
		return
	m.gaze_at = b
	if d.length() > 0.45:
		m.speed = 2.6
		m.rotation.y = lerp_angle(m.rotation.y, atan2(d.x, d.z), 1.0 - exp(-7.0 * dt))
		m.global_position += d.normalized() * 2.6 * dt
	elif _ball.linear_velocity.length() < 2.0:
		var to := (Vector3(3 + randf_range(-7, 7), 0, 20.5 + randf_range(-5, 5)) - b).normalized()
		_ball.apply_central_impulse((to * randf_range(3.0, 5.0) + Vector3(0, 1.0, 0)) * 0.4)


func take(id: String, node: Node3D, line: String) -> void:
	have[id] = true
	Sound.fx("ding", -2.0)
	g.player.actor.pose("offer", 14.0)
	var t := g.create_tween().set_parallel()
	t.tween_property(node, "global_position", g.player.actor.head_position() + Vector3(0, 0.1, 0), 0.4).set_trans(Tween.TRANS_BACK)
	t.tween_property(node, "scale", Vector3.ONE * 0.05, 0.25).set_delay(0.3)
	spots = spots.filter(func(s: Dictionary) -> bool: return s.id != id)
	player_items()
	g.remark(line)
	await get_tree().create_timer(0.55).timeout
	node.visible = false
	g.player.actor.pose("idle")


func _chat(who: String, line: String) -> void:
	spots = spots.filter(func(s: Dictionary) -> bool: return s.id != who)
	_p(who).gaze = g.player.actor
	g.remark(line)
	await get_tree().create_timer(0.3).timeout


func _canteen() -> void:
	var o := g.player.actor
	var k := _p("kantinci")
	g.begin_scene()
	o.global_position = Vector3(21.55, 0, -0.2)
	o.rotation.y = PI / 2
	o.gaze = k
	g.player.global_position = o.global_position
	g.shot(Vector3(21.0, 1.62, 0.95), Vector3(22.75, 1.28, -0.25), 48.0, Vector3(0.2, 0, -0.1), 8.0)
	await g.wait(0.4)
	k.pose("offer")
	var cup := add_prop("cup", Vector3(22.42, 1.052, -0.05))
	Sound.fx("tab")
	await g.say("m6")
	have.cup = true
	k.pose("folded")
	k.mood = -0.6
	g.shot(Vector3(21.75, 1.55, -0.75), Vector3(23.2, 1.42, -0.1), 40.0, Vector3(0.1, 0, 0.1), 6.0)
	await g.say("m7")
	g.shot(Vector3(22.75, 1.5, 0.5), Vector3(21.5, 1.38, -0.2), 38.0, Vector3(-0.1, 0, 0), 5.0)
	o.pose("cower")
	o.mood = 0.9
	await g.say("m8", 0.5)
	g.shot(Vector3(21.0, 1.62, 0.95), Vector3(22.75, 1.28, -0.25), 46.0, Vector3(0.2, 0, -0.1), 8.0)
	k.mood = 0.2
	k.pose("offer")
	var cola := add_prop("cola+cap", Vector3(22.42, 1.052, -0.32))
	Sound.fx("tab")
	o.pose("idle")
	o.smile = 0.9
	await g.say("m9")
	have.cola = true
	k.pose("idle")
	cup.visible = false
	cola.visible = false
	o.mood = 0.0
	spots = spots.filter(func(s: Dictionary) -> bool: return s.id != "kantin")
	g.end_scene()
	await g.play_as(o)
	g.ui.goal("Malzemeleri topla")
	player_items()
	Sound.fx("ding", -2.0)


# ================================================================== 3 the formula

func formula() -> void:
	var u := g.ui
	Sound.music("work")
	Sound.ambience("")
	g.place("omer", Vector3(-2.75, 0, 5.3), Game.W, "folded")
	g.place("onur", Vector3(-2.8, 0, 4.6), Game.W, "idle")
	var emre := g.place("emre", Vector3(-4.45, 0.12, 1.42), Game.W + 0.5, "write")
	g.shot(Vector3(-1.6, 1.75, 5.4), Vector3(-5, 1.45, 2.6), 52.0, Vector3(-0.2, 0, -0.3), 6.0)
	u.fade(0.0, 0.5)
	await g.say("n5", 0.2)
	emre.gaze_at = Vector3(-3, 1.5, 4)
	await g.say("f1")
	g.end_scene()
	emre.gaze = null
	var m := FormulaGame.new()
	m.g = g
	m.story = self
	g.add_child(m)
	bag.append(m)
	var n: int = await m.play()
	g.begin_scene()
	emre.pose("point_up")
	emre.smile = 1.0
	g.shot(Vector3(-2.35, 1.72, 3.6), Vector3(-5, 1.62, 3.4), 52.0, Vector3(0.2, 0, 0), 6.0)
	await g.say("emre4", 0.4)
	Sound.fx("fanfare")
	emre.pose("cheer")
	emre.gaze_at = Vector3(-2.4, 1.5, 4)
	g.say("f3")
	await u.stars(n, "Formül tamam!")
	await g.wait(0.6)
	await u.fade(1.0, 0.4)
	g.end_scene()


# ================================================================== 4 mixing

func mixing() -> void:
	var u := g.ui
	Sound.music("work")
	g.place("omer", Vector3(SEAT_X, 0, 4.5), Game.W, "sit")
	g.place("onur", Vector3(SEAT_X, 0, 3.6), Game.W, "sit")
	g.place("emre", Vector3(SEAT_X, 0, 2.7), Game.W, "sit")
	for w in ["omer", "onur", "emre"]:
		_p(w).gaze_at = DESK + Vector3(0, 0.05, 0)
	g.shot(Vector3(-3.7, 1.5, 3.3), Vector3(-1.7, 0.95, 3.6), 44.0, Vector3(0.2, -0.05, 0.1), 6.0)
	var m := MixGame.new()
	m.g = g
	g.add_child(m)
	bag.append(m)
	u.fade(0.0, 0.5)
	await g.say("n6", 0.1)
	await g.say("omer4", 0.2)
	for w in ["omer", "onur", "emre"]:
		_p(w).visible = false
	g.end_scene()
	var n: int = await m.play()
	g.begin_scene()
	for w in ["omer", "onur", "emre"]:
		_p(w).visible = true
	g.shot(Vector3(-3.55, 1.35, 3.6), Vector3(-1.7, 0.98, 3.6), 46.0, Vector3(0.25, 0, 0), 7.0)
	_p("onur").mood = 1.0
	await g.say("x1")
	await g.say("n8", 0.2)
	Sound.fx("fanfare")
	_p("omer").pose_mix("cheer", "sit", 12.0)
	_p("omer").smile = 1.0
	await g.say("omer5")
	_p("emre").pose_mix("cheer", "sit", 12.0)
	_p("emre").smile = 1.0
	await g.say("emre5")
	await u.stars(n, "İksir hazır!")
	await u.fade(1.0, 0.4)
	g.end_scene()


# ================================================================== 5 drawing lots

func lots() -> void:
	var u := g.ui
	Sound.music("tense")
	var omer := g.place("omer", Vector3(-3.05, 0, 2.55), 0.0, "folded")
	var onur := g.place("onur", Vector3(-3.36, 0, 3.75), PI - 0.2)
	var emre := g.place("emre", Vector3(-2.72, 0, 3.72), PI + 0.2)
	onur.gaze = omer
	emre.gaze = omer
	omer.gaze = onur
	var pot := Potion.new()
	g.add_child(pot)
	bag.append(pot)
	pot.global_position = Vector3(-2.2, 0.741, 3.0)
	pot.level = 0.74
	pot.magic = 1.0
	pot.bubbling(true)
	g.shot(Vector3(-4.6, 1.62, 5.2), Vector3(-2.8, 1.25, 3.1), 46.0, Vector3(0.2, 0, -0.2), 7.0)
	u.fade(0.0, 0.5)
	onur.pose("shrug")
	await g.say("onur4")
	single("emre", 0.3)
	emre.pose("cower")
	await g.say("emre6")
	single("omer", -0.25)
	omer.pose("shrug")
	await g.say("omer6")
	g.shot(Vector3(-4.6, 1.62, 5.2), Vector3(-2.8, 1.25, 3.1), 46.0, Vector3(0.3, 0, -0.3), 7.0)
	omer.pose("offer")
	await g.say("n9", 0.2)
	single("omer", 0.2)
	await g.say("omer7")
	g.end_scene()
	var m := DrawGame.new()
	m.g = g
	m.story = self
	g.add_child(m)
	bag.append(m)
	await m.play()
	g.begin_scene()
	single("onur", 0.2)
	onur.smile = -0.8
	onur.mood = -0.4
	Sound.fx("wah")
	await g.say("onur5", 0.6)
	await g.say("n10", 0.2)
	onur.pose("shrug")
	await g.say("onur6")
	g.shot(Vector3(-3.5, 1.6, 4.9), Vector3(-2.85, 1.38, 3.1), 44.0, Vector3(0, 0, -0.2), 5.0)
	emre.pose("offer")
	emre.smile = 0.9
	await g.say("emre8")
	omer.smile = 0.9
	single("omer", -0.2)
	await g.say("omer9")
	await u.fade(1.0, 0.4)
	g.end_scene()


# ================================================================== 6 the potion works

func drink() -> void:
	var u := g.ui
	Sound.music("tense")
	var onur := g.place("onur", Vector3(-3.1, 0, 3.5), 0.0, "hold")
	var omer := g.place("omer", Vector3(-3.4, 0, 5.4), PI)
	var emre := g.place("emre", Vector3(-2.75, 0, 5.45), PI)
	omer.gaze = onur
	emre.gaze = onur
	onur.gaze_at = Vector3.INF
	var pot := Potion.new()
	g.add_child(pot)
	bag.append(pot)
	pot.level = 0.74
	pot.magic = 1.0
	pot.bubbling(true)
	pot.follow = onur
	await g.frames(4)
	single("onur", 0.1, 38.0)
	u.fade(0.0, 0.5)
	onur.smile = -0.4
	await g.say("onur7", 0.2)
	await g.say("n11", 0.1)
	onur.pose("drink", 6.0)
	g.shot(Vector3(-3.75, 1.5, 4.7), Vector3(-3.08, 1.42, 3.55), 36.0, Vector3(0.1, 0, -0.15), 4.0)
	await g.wait(0.7)
	Sound.fx("glug")
	var t := g.create_tween()
	t.tween_property(pot, "level", 0.02, 1.6)
	await g.wait(1.9)
	pot.bubbling(false)
	onur.pose("hold")
	onur.smile = -0.6
	single("onur", -0.15, 34.0)
	await g.say("onur8", 0.6)
	await u.fade(1.0, 0.3)
	Sound.music("", 0.6)
	pot.visible = false
	g.say("n12")
	if not g.skipping:
		await u.card("Birkaç dakika sonra...", 1.5)
	onur.pose("idle", 100.0)
	onur.smile = 0.2
	g.shot(Vector3(-3.06, 1.72, 6.75), Vector3(-3.1, 0.95, 3.5), 44.0, Vector3(0.05, 0, -0.1), 6.0)
	u.fade(0.0, 0.3)
	onur.pose("offer_both")
	g.say("onur9")
	await g.wait(2.6)
	# gone
	Sound.fx("poof")
	Sound.fx("sparkle")
	Sound.hush()
	u.no_subtitle()
	onur.hush()
	var puff := Potion.puff()
	g.add_child(puff)
	bag.append(puff)
	puff.global_position = onur.global_position + Vector3(0, 0.9, 0)
	puff.emitting = true
	omer.pose("shock", 16.0)
	emre.pose("shock", 16.0)
	omer.mood = 1.0
	emre.mood = 1.0
	omer.smile = -0.7
	emre.smile = -0.7
	var v := g.create_tween()
	v.tween_property(onur, "vanish", 1.0, 1.3)
	await g.wait(1.5)
	if g.skipping:
		v.kill()
	onur.vanish = 1.0
	onur.pose("idle", 100.0)
	Sound.music("sneak")
	await g.say("n13", 0.4)
	var two := func() -> void: g.shot(Vector3(-3.0, 1.35, 3.0), Vector3(-3.08, 1.28, 5.4), 42.0, Vector3(0, 0, 0.15), 6.0)
	two.call()
	await g.say("emre9", 0.4)
	g.shot(Vector3(-3.55, 0.42, 4.6), Vector3(-3.1, 0.05, 3.5), 36.0, Vector3(0.12, -0.05, -0.25), 4.0)
	await g.say("omer10", 0.5)
	two.call()
	await g.say("n14", 0.2)
	emre.pose("offer_both")
	emre.gaze = omer
	await g.say("emre10")
	emre.gaze = onur
	g.shot(Vector3(-3.06, 1.72, 6.75), Vector3(-3.1, 0.6, 3.5), 44.0, Vector3(0.05, 0, -0.1), 6.0)
	omer.pose("idle")
	await g.say("ghost1")
	two.call()
	await g.say("omer11")
	g.shot(Vector3(-3.55, 0.42, 4.6), Vector3(-3.1, 0.1, 3.5), 36.0, Vector3(0.12, 0, -0.2), 4.0)
	_hop(onur)
	await g.say("ghost2")
	two.call()
	await g.say("n15", 0.1)
	emre.pose("shrug")
	await g.say("emre11")
	Sound.fx("bell", -6.0)
	await g.wait(1.6)
	omer.gaze_at = Vector3(-4, 2, -1)
	await g.say("omer13")
	emre.pose("idle")
	emre.gaze = omer
	await g.say("emre12")
	omer.gaze = emre
	await g.say("omer14")
	g.shot(Vector3(-2.95, 1.45, 6.9), Vector3(-3.6, 0.85, 1.0), 48.0, Vector3(0, 0.1, -0.2), 6.0)
	omer.gaze = null
	emre.gaze = null
	g.walk(emre, [Vector3(-3.25, 0, 2.5), Vector3(-3.9, 0, 0.8), Vector3(-3.9, 0, -1.6)], 1.7)
	g.walk(omer, [Vector3(-3.55, 0, 2.9), Vector3(-3.9, 0, 1.0), Vector3(-3.9, 0, -1.4)], 1.5)
	await g.say("n16", 0.3)
	_hop(onur)
	await g.say("ghost3", 0.5)
	await u.fade(1.0, 0.4)
	g.end_scene()


func _hop(a: Actor) -> void:
	for i in 2:
		if g.skipping:
			break
		Sound.fx("squeak%d" % i)
		var y := a.global_position.y
		var t := g.create_tween()
		t.tween_property(a, "global_position:y", y + 0.13, 0.12).set_ease(Tween.EASE_OUT)
		t.tween_property(a, "global_position:y", y, 0.12).set_ease(Tween.EASE_IN)
		await t.finished
		await get_tree().create_timer(0.12).timeout


# ================================================================== 7 invisible

func invisible() -> void:
	Sound.music("sneak")
	Sound.ambience("")
	var onur := g.place("onur", Vector3(-3.1, 0, 3.5), PI)
	onur.vanish = 1.0
	g.shot(Vector3(-3.9, 0.7, 5.0), Vector3(-3.1, 0.15, 3.4), 44.0, Vector3(0.1, -0.1, -0.3), 8.0)
	g.ui.fade(0.0, 0.5)
	await g.say("g1", 0.2)
	await g.say("g2", 0.2)
	await g.say("g3", 0.2)
	g.end_scene()
	var m := StealthGame.new()
	m.g = g
	m.story = self
	g.add_child(m)
	bag.append(m)
	await m.play()


# ================================================================== 8 the end

func ending() -> void:
	var u := g.ui
	Sound.music("idle")
	Sound.ambience("birds")
	var omer := g.place("omer", Vector3(0.78, 0, 10.62), 0.0, "sit_bench")
	var emre := g.place("emre", Vector3(1.62, 0, 10.62), 0.0, "sit_bench")
	omer.seat = 0.465
	emre.seat = 0.465
	omer.pose_mix("eat", "sit_bench", 100.0)
	emre.pose_mix("eat", "sit_bench", 100.0)
	for a: Actor in [omer, emre]:
		var t := Props.make("tost")
		a.hand_r.add_child(t)
		t.position = t.get_parent_node_3d().global_transform.affine_inverse() * a.grip()
		t.rotation = Vector3(0.4, 0.3, 1.2)
		Look.apply_light(Props.materials(t), Look.light_at(a.global_position))
		bag.append(t)
	var onur := g.place("onur", Vector3(6.6, 0, 13.4), -PI / 2 - 0.3)
	onur.vanish = 1.0
	onur.steps_loud = 0.7
	var toast := add_prop("tost", Vector3(6.6, 0.95, 13.4))
	g.shot(Vector3(5.6, 1.9, 17.6), Vector3(1.6, 1.5, 9.6), 48.0, Vector3(-0.6, -0.2, -0.6), 8.0)
	u.fade(0.0, 0.8)
	await g.say("e1", 0.6)
	g.shot(Vector3(0.6, 1.25, 13.2), Vector3(1.25, 0.95, 10.6), 40.0, Vector3(0.1, 0, -0.3), 9.0)
	var carry := g.create_tween().set_loops()
	carry.tween_callback(func() -> void:
		if is_instance_valid(toast):
			toast.global_position = onur.global_position + Vector3(0, 1.0 + 0.04 * sin(Time.get_ticks_msec() * 0.004), 0)
			toast.rotation = Vector3(0.3 * sin(Time.get_ticks_msec() * 0.003), Time.get_ticks_msec() * 0.0006, 0.2)).set_delay(0.001)
	g.walk(onur, [Vector3(3.4, 0, 12.3), Vector3(2.75, 0, 11.6)], 1.3, -2.2)
	emre.gaze = toast
	await g.wait(1.0)
	emre.mood = 1.0
	await g.say("e2", 0.3)
	omer.gaze = toast
	await g.wait(0.8)
	omer.gaze = emre
	omer.smile = 0.7
	await g.say("e3", 0.5)
	emre.gaze = null
	emre.mood = 0.0
	g.shot(Vector3(1.9, 1.0, 14.1), Vector3(2.65, 0.46, 11.5), 42.0, Vector3(0.1, 0, -0.35), 6.0)
	Sound.fx("bite")
	await g.wait(0.4)
	Sound.fx("bite", 0.0, 1.1)
	await g.say("ghost4", 0.8)
	g.glide(Vector3(9.5, 3.8, 24.5), Vector3(1.6, 3.4, 8.0), 50.0, 5.0)
	Sound.music("", 1.0)
	Sound.fx("end")
	await u.card("SON", 2.6)
	await g.wait(0.5)
	Sound.music("title")
	await u.card("Ömer · Onur · Emre", 2.0)
	await u.card("2008'de bir teneffüste çekilen\n\"İksir\" videosundan", 2.6)
	carry.kill()
