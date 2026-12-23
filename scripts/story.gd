class_name Story
extends Node
## The film, chapter by chapter, with something to do in each.

const DESK := Vector3(2.9, 0.74, 5.6) ## back row, by the window
const SEAT_X := 3.49
const CHAPTERS := ["Andımız", "Arka Köşe", "Dans", "Fikir", "Malzemeler", "25 Kuruş", "Formül", "Karışım", "Kura", "İksir", "Görünmez", "Uçan Sosisli", "Taksim"]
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
var _scored := 0
var _wall: MeshInstance3D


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
	g.world.show_street(false)
	g.place("omer", Vector3(SEAT_X, 0, 6.4), Game.W, "sit")
	g.place("onur", Vector3(SEAT_X, 0, 5.6), Game.W, "sit_bored")
	g.place("emre", Vector3(SEAT_X, 0, 4.8), Game.W, "sit")
	_p("omer").pose_mix("think", "sit", 100.0)
	var pot := Potion.new()
	g.add_child(pot)
	bag.append(pot)
	pot.global_position = Vector3(2.73, 0.741, 5.30)
	pot.level = 0.74
	pot.magic = 1.0
	pot.bubbling(true)
	g.shot(Vector3(1.12, 1.28, 5.25), Vector3(3.45, 1.36, 5.62), 46.0, Vector3(0.15, 0.03, 0.45), 26.0)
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
		if to >= 1 and to <= CHAPTERS.size():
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
				run(clampi(g.reached, 1, CHAPTERS.size()))
				return
			"music_t":
				Sound.music_on = not Sound.music_on
				g.save(g.reached)
				title_menu_again(list)
			"chapters":
				var l := []
				for i in mini(g.reached, CHAPTERS.size()):
					l.append(["%d. %s" % [i + 1, CHAPTERS[i]], "ch%d" % (i + 1)])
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
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 16)
	grid.add_theme_constant_override("v_separation", 12)
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	for i: Array in l:
		grid.add_child(g.ui.button(i[0], g.ui.chosen.emit.bind(i[1]), 26, 300))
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
	while chapter <= CHAPTERS.size():
		g.save(chapter)
		if not g.saving:
			g.reached = chapter
		clear()
		g.hide_all()
		g.world.show_street(chapter == CHAPTERS.size())
		_hang_picture()
		g.begin_scene()
		match chapter:
			1: await oath()
			2: await corner()
			3: await dance()
			4: await idea()
			5: await ingredients()
			6: await coins()
			7: await formula()
			8: await mixing()
			9: await lots()
			10: await drink()
			11: await invisible()
			12: await flying()
			13: await taksim()
		chapter += 1
	await g.ui.fade(1.0, 0.8)
	g.finished = true
	g.save(CHAPTERS.size())
	g.end_scene()
	title()


## The three in their corner at the back.
func seat_boys() -> void:
	g.place("omer", Vector3(SEAT_X, 0, 6.4), Game.W, "sit")
	g.place("onur", Vector3(SEAT_X, 0, 5.6), Game.W, "sit")
	g.place("emre", Vector3(SEAT_X, 0, 4.8), Game.W, "sit")


func single(who: String, side := 0.0, fov := 34.0) -> void:
	var a := _p(who)
	var h := a.head_position() - Vector3(0, 0.06, 0)
	var f := Vector3(sin(a.rotation.y + side), 0, cos(a.rotation.y + side))
	g.shot(h + f * 1.45 + Vector3(0, 0.08, 0), h - Vector3(0, 0.05, 0), fov, f * -0.12, 5.0)


# ================================================================== arguing

## Onur against a teacher. Both must already stand where they talk.
func argue(topic: String, teacher: Actor, onur: Actor) -> int:
	if g.skipping:
		return 0
	var m := ArgueGame.new()
	m.g = g
	m.story = self
	m.topic = topic
	m.teacher = teacher
	m.onur = onur
	g.add_child(m)
	bag.append(m)
	var n: int = await m.play()
	g.save(g.reached)
	return n


func _game(m: MiniGame) -> MiniGame:
	m.g = g
	m.story = self
	g.add_child(m)
	bag.append(m)
	return m


## The player's drawing of Cafer hangs in the corner from the moment it is finished.
func _hang_picture(tex: Texture2D = null) -> void:
	if tex == null and _wall == null and g.saving and FileAccess.file_exists(SketchGame.FILE):
		var i := Image.load_from_file(SketchGame.FILE)
		if i:
			tex = ImageTexture.create_from_image(i)
	if tex:
		if _wall == null:
			_wall = MeshInstance3D.new()
			var q := QuadMesh.new()
			q.size = Vector2(0.52, 0.39)
			_wall.mesh = q
			_wall.position = Vector3(4.978, 1.36, 4.62)
			_wall.rotation = Vector3(0, -PI / 2, 0.05)
			g.add_child(_wall)
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_texture = tex
		m.albedo_color = Color(0.62, 0.60, 0.58)
		_wall.material_override = m


# ================================================================== the oath in the yard

func _rows() -> void:
	var kinds := ["crowd_hazal", "crowd_recep", "crowd_kiz", "crowd_oglan", "crowd_burak"]
	var at: Array[Array] = [[], [], [], [], []]
	var n := 0
	for row in 4:
		for i in 7:
			var p := Vector3(-8.2 + row * 1.35 + randf_range(-0.05, 0.05), 0, 10.1 + i * 0.98 + randf_range(-0.05, 0.05))
			at[(n * 3 + row) % 5].append(Transform3D(Basis(Vector3.UP, Game.W + randf_range(-0.09, 0.09)).scaled(Vector3.ONE * randf_range(0.95, 1.04)), p))
			n += 1
	var light := Look.light_at(Vector3(-6, 0, 13))
	for k in 5:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = Props.mesh(kinds[k])
		mm.instance_count = at[k].size()
		for i in at[k].size():
			mm.set_instance_transform(i, at[k][i])
		var node := MultiMeshInstance3D.new()
		node.multimesh = mm
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in mm.mesh.get_surface_count():
			var name_ := mm.mesh.surface_get_material(i).resource_name
			var m := Look.material("actor" if name_.begins_with("body") or name_.is_empty() else ("eye" if name_.begins_with("eye") else "mouth"))
			Look.apply_light([m], light)
			mm.mesh.surface_set_material(i, m)
			m.resource_name = name_
		g.add_child(node)
		bag.append(node)


func oath() -> void:
	var u := g.ui
	Sound.music("")
	Sound.ambience("birds")
	_rows()
	add_prop("podium", Vector3(-11.45, 0, 13.0), PI / 2)
	var cafer := g.place("cafer", Vector3(-12.15, 0, 11.7), PI / 2, "back")
	var hazal := g.place("hazal", Vector3(-12.05, 0, 13.0), PI / 2, "attention")
	var omer := g.place("omer", Vector3(6.6, 0, 16.6), Game.W)
	var onur := g.place("onur", Vector3(8.0, 0, 15.6), Game.W, "slouch")
	var emre := g.place("emre", Vector3(6.2, 0, 15.2), Game.W)
	# the name over the windows first, then the yard
	g.shot(Vector3(7.9, 1.3, 10.7), Vector3(5.0, 3.05, 7.24), 50.0, Vector3(-0.5, 0.05, -0.35), 4.0)
	u.fade(0.0, 1.0)
	await g.wait(2.8)
	g.shot(Vector3(3.5, 3.4, 21.5), Vector3(-8.0, 1.6, 11.0), 52.0, Vector3(-1.6, -0.4, -1.0), 9.0)
	await g.say("y1", 0.5)
	cafer.pose("scold")
	g.shot(Vector3(2.3, 1.6, 14.9), Vector3(7.0, 1.2, 15.8), 44.0, Vector3(0.5, 0, 0), 7.0)
	g.walk(omer, [Vector3(4.6, 0, 16.2)], 1.6)
	g.walk(emre, [Vector3(4.3, 0, 15.1)], 1.7)
	g.walk(onur, [Vector3(5.6, 0, 15.5)], 1.2)
	await g.say("y2", 0.2)
	onur.mood = -0.5
	await g.say("y3", 0.2)
	omer.gaze = onur
	await g.say("y4", 0.2)
	emre.gaze = null
	omer.gaze = null
	g.end_scene()
	# find the place in the last row
	g.walk(emre, [Vector3(2.0, 0, 14.6), Vector3(-0.6, 0, 14.2)], 2.6, Game.W)
	g.walk(onur, [Vector3(2.5, 0, 14.6), Vector3(-0.6, 0, 13.2)], 2.1, Game.W)
	have = {"line": false}
	spots.append({"id": "line", "at": Vector3(-0.6, 1.0, 12.2), "label": "Sıraya gir", "r": 1.2, "do": func() -> void: have.line = true})
	await g.play_as(omer)
	u.goal("Arka sıraya gir")
	u.hint("Sol parmağınla yürü, sağ parmağınla etrafa bak", 6.0)
	await _free_roam(func() -> bool: return have.line)
	g.player.enabled = false
	u.controls = false
	g.begin_scene()
	var k := 12.2
	for a: Actor in [omer, onur, emre]:
		g.place(a.who, Vector3(-0.6, 0, k), Game.W, "attention" if a != onur else "slouch")
		k += 1.0
	g.shot(Vector3(-8.9, 1.7, 11.4), Vector3(-12.1, 1.5, 12.0), 42.0, Vector3(-0.3, 0, 0.1), 6.0)
	cafer.pose("idle")
	await g.say("cafer1", 0.0)
	g.shot(Vector3(2.6, 2.35, 14.9), Vector3(-11.0, 1.7, 13.9), 46.0, Vector3(-0.4, 0, 0), 6.0)
	await g.say("crowd1", 0.2)
	g.shot(Vector3(-8.9, 1.7, 11.4), Vector3(-12.1, 1.5, 12.0), 42.0, Vector3(-0.3, 0, 0.1), 6.0)
	cafer.pose("offer")
	await g.say("cafer2", 0.2)
	cafer.pose("attention")
	onur.pose("attention")
	g.end_scene()
	var n: int = await (_game(OathGame.new()) as OathGame).play()
	g.begin_scene()
	await u.stars(n, "Andımız")
	g.shot(Vector3(-8.9, 1.7, 11.4), Vector3(-12.1, 1.5, 12.0), 42.0, Vector3(-0.3, 0, 0.1), 6.0)
	cafer.pose("idle")
	await g.say("cafer3", 0.1)
	cafer.pose("scold")
	cafer.mood = -1.0
	await g.say("cafer4", 0.1)
	# the red shoes
	for b in bag:
		if b is MultiMeshInstance3D:
			b.visible = false
	hazal.visible = false
	g.place("omer", Vector3(3.2, 0, 12.4), PI / 2 - 0.4, "folded")
	g.place("emre", Vector3(3.5, 0, 13.6), PI / 2 + 0.3, "shrug")
	g.place("onur", Vector3(-2.2, 0, 13.2), Game.W, "slouch")
	g.place("cafer", Vector3(-3.9, 0, 13.0), PI / 2, "hips")
	omer.gaze = onur
	emre.gaze = onur
	g.shot(Vector3(-2.75, 0.34, 14.3), Vector3(-2.2, 0.12, 13.2), 38.0, Vector3(0.10, 0.02, -0.1), 4.0)
	await g.wait(1.2)
	await argue("ay", cafer, onur)
	Sound.fx("bell", -6.0)
	await g.wait(0.5)
	await u.fade(1.0, 0.5)
	g.end_scene()


# ================================================================== the back corner

func corner() -> void:
	var u := g.ui
	Sound.music("idle")
	Sound.ambience("murmur")
	seat_boys()
	var omer := _p("omer")
	var onur := _p("onur")
	var emre := _p("emre")
	g.shot(Vector3(0.7, 1.9, 4.0), Vector3(4.5, 1.35, 5.7), 56.0, Vector3(0.5, -0.1, 0.4), 9.0)
	u.fade(0.0, 0.7)
	await g.wait(0.6)
	emre.smile = 0.8
	await g.say("kose1", 0.3)
	omer.pose_mix("offer_both", "sit")
	await g.say("kose2", 0.2)
	omer.pose("sit")
	onur.pose_mix("cheer", "sit", 12.0)
	onur.smile = 1.0
	await g.say("kose3", 0.2)
	onur.pose("sit")
	g.end_scene()
	var mag := add_prop("mag", Vector3(2.76, 0.746, 6.12), -PI / 2 + 0.25)
	add_prop("sketch", Vector3(2.76, 0.746, 5.02), -PI / 2 - 0.2)
	var left := ["mag", "sketch", "radio"]
	var what := {
		"mag": {"id": "mag", "at": Vector3(2.76, 0.80, 6.12), "label": "Dergi oku"},
		"sketch": {"id": "sketch", "at": Vector3(2.76, 0.80, 5.02), "label": "Resim çiz"},
		"radio": {"id": "radio", "at": Vector3(4.55, 0.80, 5.5), "label": "Müzik dinle"},
	}
	while not left.is_empty():
		g.shot(Vector3(1.05, 1.95, 4.35), Vector3(3.75, 0.98, 5.72), 56.0, Vector3(0.1, 0, 0.1), 9.0)
		for a: Actor in [omer, onur, emre]:
			a.gaze = null
			a.pose("sit")
			a.visible = true
		u.goal("Teneffüs keyfi: %d / 3" % (3 - left.size()))
		var hub := _game(HubGame.new()) as HubGame
		for id: String in left:
			hub.things.append(what[id])
		var pick: String = await hub.play()
		hub.queue_free()
		bag.erase(hub)
		left.erase(pick)
		u.goal("")
		match pick:
			"mag":
				for a: Actor in [omer, onur, emre]:
					a.gaze = mag
				await g.say("dergi1", 0.1)
				var n: int = await (_game(ComicGame.new()) as ComicGame).play()
				await u.stars(n, "Sivri Dil")
			"sketch":
				await g.say("resim1", 0.1)
				var sk := _game(SketchGame.new()) as SketchGame
				var c: float = await sk.play()
				emre.gaze = onur
				single("emre", 0.2)
				await g.say("resim2" if c > 0.6 else "dergi3", 0.2)
				_hang_picture(ImageTexture.create_from_image(sk.image))
				Sound.fx("tab")
				g.shot(Vector3(3.55, 1.45, 4.75), Vector3(5.0, 1.37, 4.62), 40.0, Vector3(0.25, 0, 0), 5.0)
				await g.say("resim3", 1.2)
			"radio":
				await _listen()
	await u.fade(1.0, 0.5)


func _listen() -> void:
	Sound.music("", 0.6)
	Sound.ambience("")
	g.shot(Vector3(4.12, 1.52, 3.85), Vector3(4.55, 0.72, 5.75), 54.0, Vector3(0.05, 0, 0.1), 8.0)
	for w in ["omer", "onur", "emre"]:
		_p(w).gaze_at = Vector3(4.6, 0.7, 5.5)
	await g.say("muzik1", 0.1)
	g.ui.sub_lift = 170.0
	await (_game(RadioGame.new()) as RadioGame).play()
	g.ui.sub_lift = 0.0
	Sound.music("idle")
	Sound.ambience("murmur")
	for w in ["omer", "onur", "emre"]:
		_p(w).gaze_at = Vector3.INF
		_p(w).pose("sit")


## The radio found band number i: somebody is happy.
func heard(i: int) -> void:
	var a: Actor = [_p("onur"), _p("omer"), _p("emre")][i]
	a.pose_mix(["cheer", "heart", "air_guitar"][i], "sit", 12.0)
	a.smile = 1.0
	a.gaze_at = Vector3.INF
	single(a.who, 0.25)
	await g.say(["muzik2", "muzik3", "muzik4"][i], 1.6)
	a.pose("sit")
	g.shot(Vector3(4.12, 1.52, 3.85), Vector3(4.55, 0.72, 5.75), 54.0, Vector3(0.05, 0, 0.1), 8.0)


# ================================================================== the dance

func dance() -> void:
	var u := g.ui
	Sound.music("")
	Sound.ambience("murmur")
	seat_boys()
	var omer := _p("omer")
	var onur := _p("onur")
	var emre := _p("emre")
	g.shot(Vector3(1.15, 1.45, 5.5), Vector3(3.55, 1.0, 5.55), 46.0, Vector3(0.2, 0, 0), 6.0)
	u.fade(0.0, 0.6)
	emre.pose_mix("offer", "sit")
	onur.gaze = emre
	omer.gaze = emre
	await g.say("dans1", 0.2)
	single("onur", 0.1)
	onur.gaze = null
	onur.pose_mix("point_up", "sit", 14.0)
	onur.smile = 1.0
	await g.say("dans2", 0.2)
	await u.fade(1.0, 0.25)
	g.end_scene()
	Sound.ambience("")
	var boys: Array[Actor] = [emre, onur, omer]
	for i in 3:
		g.place(boys[i].who, Vector3(1.55, 0, 4.55 + i * 0.98), Game.W, "d0")
		boys[i].smile = 0.8
	for q: Array in [["hazal", Vector3(-1.55, 0, 1.45)], ["burak", Vector3(0.25, 0, 1.45)]]:
		var a := g.place(q[0], q[1], Game.W + 2.2, "sit")
		a.gaze = onur
		a.smile = 0.9
	g.shot(Vector3(-2.3, 1.75, 5.5), Vector3(1.55, 0.98, 5.55), 50.0)
	await g.frames(2)
	u.fade(0.0, 0.3)
	var n: int = await (_game(DanceGame.new()) as DanceGame).play(boys)
	g.begin_scene()
	for b: Actor in boys:
		b.groove = 0.0
		b.pose("d5", 14.0)
	Sound.fx("cheer")
	await u.stars(n, "Pist sizin!")
	# somebody has been watching from the door
	for b: Actor in boys:
		b.pose("shock", 16.0)
		b.mood = 1.0
		b.smile = -0.4
	Sound.fx("wah", -4.0)
	var guzin := g.place("guzin", Vector3(-3.9, 0, 0.4), 0.0, "hips")
	guzin.mood = -1.0
	for b: Actor in boys:
		b.gaze = guzin
	g.shot(Vector3(-2.3, 1.6, 2.6), Vector3(-3.9, 1.35, 0.4), 42.0, Vector3(-0.2, 0, -0.2), 5.0)
	Sound.music("tense")
	await g.wait(1.3)
	g.place("hazal", Vector3(-1.55, 0, 1.45), Game.W, "sit")
	g.place("burak", Vector3(0.25, 0, 1.45), Game.W, "sit")
	g.place("guzin", Vector3(0.05, 0, 4.66), PI / 2, "scold")
	g.place("onur", Vector3(1.62, 0, 4.95), Game.W, "folded")
	g.place("emre", Vector3(2.15, 0, 4.15), Game.W, "cower")
	g.place("omer", Vector3(1.75, 0, 6.25), Game.W, "cower")
	omer.gaze = guzin
	emre.gaze = guzin
	await argue("gz", guzin, onur)
	g.shot(Vector3(-1.2, 1.7, 5.9), Vector3(0.9, 1.3, 4.8), 50.0, Vector3(0, 0, -0.3), 5.0)
	guzin.pose("scold")
	await g.say("dans4", 0.2)
	single("onur", -0.3)
	onur.gaze = null
	onur.pose("eyeroll")
	await g.say("dans3", 0.4)
	await u.fade(1.0, 0.5)
	g.end_scene()


# ================================================================== twenty-five kurus at a time

const PRICE := 6 ## coins of 25 for one hot dog of 1.50

func coins() -> void:
	var u := g.ui
	Sound.music("idle")
	Sound.ambience("murmur")
	seat_boys()
	var onur := _p("onur")
	have = {"money": 0}
	_scored = 0
	single("onur", 0.15)
	onur.pose_mix("cower", "sit")
	u.fade(0.0, 0.6)
	await g.say("para1", 0.2)
	single("omer", -0.2)
	_p("omer").gaze = onur
	await g.say("para2", 0.2)
	g.shot(Vector3(1.15, 1.45, 5.5), Vector3(3.55, 1.0, 5.55), 46.0, Vector3(0.2, 0, 0), 6.0)
	onur.pose_mix("point_up", "sit", 12.0)
	onur.smile = 0.9
	await g.say("para3", 0.2)
	await u.fade(1.0, 0.3)
	g.place("onur", Vector3(1.55, 0, 5.2), Game.W)
	g.place("burak", Vector3(0.25, 0, 3.6), Game.W, "sit_bored")
	g.place("hazal", Vector3(-1.2, 0, -2.75), 0.0, "hips")
	g.place("sedat", Vector3(-7.4, 0, -2.6), 0.4, "back")
	g.place("guzin", Vector3(13.2, 0, -2.6), -0.4, "folded")
	g.place("recep", Vector3(6, 0, 17), 0.0)
	g.place("kantinci", Vector3(23.2, 0, -0.2), Game.W)
	_spawn_ball(Vector3(4.5, 0.12, 18))
	for w in ["burak", "hazal", "sedat", "guzin", "recep"]:
		var a := _p(w)
		if w != "recep":
			a.gaze = onur
		spots.append({"id": w, "at": a.global_position + Vector3(0, 1.45, 0), "label": "İste", "r": 1.6, "do": _beg.bind(w)})
	var coin := add_prop("coin", Vector3(18.6, 0.006, 3.1))
	coin.scale = Vector3.ONE * 2.2
	spots.append({"id": "coin", "at": Vector3(18.6, 0.3, 3.1), "label": "Al", "node": coin, "r": 1.5, "do": func() -> void:
		coin.visible = false
		_earn("coin")
		await g.remark("para4")})
	var coin2 := add_prop("coin", Vector3(9.4, 0.006, -1.1))
	coin2.scale = Vector3.ONE * 2.2
	spots.append({"id": "coin2", "at": Vector3(9.4, 0.3, -1.1), "label": "Al", "node": coin2, "r": 1.5, "do": func() -> void:
		coin2.visible = false
		_earn("coin2")
		await g.remark("para4")})
	g.end_scene()
	await g.play_as(onur)
	_money()
	u.hint("Herkesten 25 kuruş iste. Altı tane 1,5 lira eder!", 6.0)
	u.fade(0.0, 0.5)
	await _free_roam(func() -> bool: return have.money >= PRICE)
	spots.clear()
	g.remark("para5")
	Sound.fx("fanfare", -6.0)
	u.goal("Kantinden sosisli al")
	_money(false)
	have.bought = false
	spots.append({"id": "kantin", "at": Vector3(22.7, 1.5, -0.2), "label": "Sosisli al", "r": 2.0, "do": func() -> void: have.bought = true})
	await _free_roam(func() -> bool: return have.bought)
	await _buy()


func _money(say_goal := true) -> void:
	if say_goal:
		g.ui.goal("Sosisli parası: %s / 1,50 lira" % ("%.2f" % (have.money * 0.25)).replace(".", ","))
	var l := []
	for i in PRICE:
		l.append(["coin", i < have.money])
	g.ui.items(l)


func _earn(id: String) -> void:
	have.money += 1
	Sound.fx("coin")
	spots = spots.filter(func(s: Dictionary) -> bool: return s.id != id)
	_money()


## Onur asks somebody for twenty-five kurus; a few want something in return.
func _beg(who: String) -> void:
	var u := g.ui
	var a := _p(who)
	var o := _p("onur")
	if who == "recep" and _scored > 0:
		g.remark("recep2")
		_earn("recep")
		return
	g.begin_scene()
	var d := (g.player.global_position - a.global_position)
	d.y = 0
	d = d.normalized() if d.length() > 0.2 else Vector3(0, 0, -1)
	if who == "burak":
		d = Vector3(-0.25, 0, 0.97)
	elif who in ["hazal", "sedat", "guzin"]:
		d = Vector3(clampf(d.x, -0.5, 0.5), 0, 0.9).normalized()
	o.global_position = a.global_position + d * 1.05
	g.player.global_position = o.global_position
	o.face(a.global_position)
	if who != "burak":
		a.face(o.global_position)
	o.gaze = a
	a.gaze = o
	o.pose("offer")
	o.smile = 0.8
	var teacher := who in ["sedat", "guzin"]
	var side := d.cross(Vector3.UP).normalized()
	if who == "burak":
		side = -side
	if who == "hazal": # room for the dance, and nothing between it and the camera
		side = Vector3(-1, 0, 0)
	var mid := (a.head_position() + o.head_position()) / 2.0
	g.shot(_in_the_hall(mid + side * 2.0 + Vector3(0, 0.12, 0) + d * 0.2, who), mid - Vector3(0, 0.22, 0), 44.0, side * -0.2, 6.0)
	await g.say("iste4" if teacher else ["iste1", "iste2", "iste3"][have.money % 3], 0.1)
	o.pose("slouch")
	var h := a.head_position()
	var f := (o.head_position() - h).normalized()
	g.shot(_in_the_hall(h + f * 1.15 + side * 0.40 + Vector3(0, 0.05, 0), who), h - Vector3(0, 0.08, 0), 36.0, -f * 0.08, 6.0)
	var paid := true
	match who:
		"burak", "sedat", "guzin":
			if who == "guzin":
				a.pose("folded")
			await g.say(who + "1", 0.1)
			var list: Array = {"burak": ["54", "56", "Hangi yedi?"], "sedat": ["20", "Hesap makinem yok hocam", "25"], "guzin": ["Herkez", "Herkes", "İkisi de olur ya"]}[who]
			if not g.skipping:
				u.subtitle(who, Sound.lines[who + "1"].text)
				var n: int = await u.ask(list, 12.0)
				u.no_subtitle()
				var right := n == (2 if who == "sedat" else 1)
				Sound.fx("ding" if right else "wah", -4.0)
				a.smile = 0.8 if right else -0.3
				if right:
					g.hava += 10
				elif teacher:
					a.pose("facepalm")
				await g.say(who + ("2" if right else "3"), 0.2)
		"recep":
			await g.say("recep1", 0.2)
			paid = false
		"hazal":
			await g.say("hazal1", 0.1)
			o.rotation.y = -PI / 2 - 0.5 # turned towards the camera, she watches from the side
			g.shot(o.global_position + Vector3(-2.75, 1.25, -0.35), o.global_position + Vector3(0, 0.98, -0.30), 50.0, Vector3(0.25, 0, 0), 6.0)
			o.groove = 1.0
			Sound.music("dance", 0.05, 32.0 * DanceGame.BEAT, true)
			var e := 0.0
			while e < 16.0 * DanceGame.BEAT and not g.skipping:
				o.beat = e / DanceGame.BEAT
				if int(o.beat) != int(o.beat - get_process_delta_time() / DanceGame.BEAT) or e == 0.0:
					Sound.fx("clap", -8.0)
					o.pose("d%d" % (1 + int(o.beat) % 5), 16.0)
				await get_tree().process_frame
				e += get_process_delta_time() * g.speed_up
			o.groove = 0.0
			o.pose("d5")
			await g.wait(0.5)
			o.face(a.global_position)
			Sound.music("idle", 0.6)
			a.smile = 0.9
			g.shot(h + f * 1.15 + side * 0.40 + Vector3(0, 0.05, 0), h - Vector3(0, 0.08, 0), 36.0, -f * 0.08, 6.0)
			a.pose("facepalm")
			await g.say("hazal2", 0.2)
		_:
			await g.say(who + "1", 0.2)
	if paid:
		a.pose_mix("offer", "sit" if who == "burak" else "idle")
		await g.wait(0.45)
	o.pose("idle")
	o.gaze = null
	g.end_scene()
	if paid:
		a.pose("sit" if who == "burak" else "idle")
	await g.play_as(o)
	if paid:
		_earn(who)
	else:
		_money()
		for s in spots:
			if s.id == "recep":
				s.at = Vector3(3, 1.2, 16.0)
				s.label = "Para iste"
				s.r = 0.0
		u.hint("Topu kaleye sok, 25 kuruşu kap!", 4.0)


## The corridor is narrow: keeps a camera between its walls.
func _in_the_hall(p: Vector3, who: String) -> Vector3:
	return Vector3(p.x, p.y, clampf(p.z, -2.85, -0.55)) if who in ["hazal", "sedat", "guzin"] else p


func _buy() -> void:
	var u := g.ui
	var o := _p("onur")
	var k := _p("kantinci")
	g.begin_scene()
	g.place("onur", Vector3(21.55, 0, -0.2), PI / 2)
	o.gaze = k
	k.gaze = o
	g.player.global_position = o.global_position
	g.shot(Vector3(21.0, 1.62, 0.95), Vector3(22.75, 1.28, -0.25), 48.0, Vector3(0.2, 0, -0.1), 8.0)
	o.pose("point_up")
	o.smile = 1.0
	await g.say("sos1", 0.1)
	o.pose("offer")
	for i in PRICE:
		var c := add_prop("coin", Vector3(22.30 + (i % 3) * 0.05, 1.052, -0.34 + (i / 3) * 0.05))
		c.scale = Vector3.ONE * 1.3
		if not g.skipping:
			Sound.fx("coin", -8.0, 0.95 + i * 0.03)
			await g.wait(0.09)
	g.shot(Vector3(21.75, 1.55, -0.75), Vector3(23.2, 1.42, -0.1), 40.0, Vector3(0.1, 0, 0.1), 6.0)
	k.mood = 0.6
	await g.say("sos2", 0.2)
	k.pose("offer")
	var dog := add_prop("sosisli+tray", Vector3(22.40, 1.053, 0.10), PI / 2)
	dog.get_child(0).position.y = 0.004
	Sound.fx("tab")
	await g.say("sos3", 0.1)
	k.pose("idle")
	g.end_scene()
	o.visible = false
	k.visible = false
	var m := MayoGame.new()
	m.hot_dog = dog
	m.position = dog.global_position
	var n: int = await (_game(m) as MayoGame).play()
	o.visible = true
	k.visible = true
	g.begin_scene()
	g.shot(Vector3(21.75, 1.55, -0.75), Vector3(23.2, 1.42, -0.1), 40.0, Vector3(0.1, 0, 0.1), 6.0)
	k.mood = [-0.5, 0.2, 1.0][n]
	k.smile = [-0.3, 0.7, 0.3][n]
	k.gaze = dog if n == 2 else o
	await g.say(["sos6", "sos5", "sos4"][n], 0.3)
	await u.stars([1, 3, 2][n], "Sosisli hazır!")
	# one bite away from happiness
	Sound.fx("bell", -5.0)
	var cafer := g.place("cafer", Vector3(19.6, 0, 0.9), PI / 2, "scold")
	cafer.mood = -1.0
	g.shot(Vector3(21.3, 1.55, -0.9), Vector3(19.6, 1.35, 0.9), 44.0, Vector3(-0.2, 0, 0.1), 5.0)
	o.pose("shock", 14.0)
	await g.wait(0.9)
	g.place("onur", Vector3(21.3, 0, 0.35), -PI / 2, "folded")
	await argue("kt", cafer, o)
	g.shot(Vector3(20.9, 1.6, 1.2), Vector3(22.4, 1.15, -0.05), 46.0, Vector3(-0.2, 0, 0.1), 6.0)
	o.face(dog.global_position)
	o.gaze = dog
	o.pose("offer_both")
	o.smile = -0.8
	o.mood = 0.8
	await g.say("sos7", 0.2)
	k.pose("offer")
	k.gaze = o
	await g.say("sos8", 0.6)
	await u.fade(1.0, 0.5)
	g.end_scene()


# ================================================================== the idea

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
	g.shot(Vector3(-3.4, 1.95, 2.2), Vector3(3.2, 0.95, 5.6), 50.0, Vector3(1.0, -0.15, 0.6), 8.0)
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
	omer.gaze_at = Vector3(1.05, 3.0, 6.6)
	await g.say("omer1", 0.7)
	await g.say("n3", 0.2)
	Sound.fx("ding")
	omer.mood = 1.0
	omer.smile = 0.9
	omer.gaze = null
	omer.gaze_at = Vector3.INF
	omer.pose_mix("point_up", "sit", 14.0)
	g.shot(Vector3(1.95, 1.25, 6.15), Vector3(3.55, 1.2, 6.35), 40.0, Vector3(0.35, 0, 0.05), 3.0)
	await g.say("omer2")
	g.shot(Vector3(1.15, 1.45, 5.50), Vector3(3.55, 1.0, 5.55), 46.0, Vector3(0.2, 0, 0), 6.0)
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
	g.shot(Vector3(1.15, 1.45, 5.50), Vector3(3.55, 1.0, 5.55), 46.0, Vector3(-0.3, 0.1, 0), 6.0)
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


# ================================================================== the ingredients

func ingredients() -> void:
	var u := g.ui
	Sound.music("idle")
	Sound.ambience("murmur")
	have = {"chalk": false, "crumbs": false, "cup": false, "cola": false, "cola2": false}
	_talked = {}
	g.place("omer", Vector3(-3.05, 0, 5.2), PI)
	g.place("onur", Vector3(SEAT_X, 0, 5.6), Game.W, "sit")
	g.place("emre", Vector3(-4.35, 0.12, 2.35), Game.W, "write")
	var k := g.place("kantinci", Vector3(23.2, 0, -0.2), Game.W, "idle")
	g.place("hazal", Vector3(5.5, 0, -0.50), PI, "sit_bench")
	_p("hazal").seat = 0.46
	g.place("recep", Vector3(6, 0, 17), 0.0)
	g.place("cafer", Vector3(-6, 0, -2.2), PI / 2, "back")
	for a: Actor in [_p("onur"), _p("emre"), k, _p("hazal")]:
		a.gaze = _p("omer")
	_walkers = [
		{"a": _p("cafer"), "pts": [Vector3(12.5, 0, -2.2), Vector3(-11, 0, -2.2)], "i": 0, "v": 1.05, "wait": 0.0},
	]
	_spawn_ball(Vector3(4.5, 0.12, 18))
	var chalk := add_prop("chalkbox", Vector3(-4.925, 0.99, 3.05), PI / 2)
	spots.append({"id": "chalk", "at": Vector3(-4.7, 1.05, 3.05), "label": "Al", "node": chalk, "r": 1.35, "do": func() -> void: await take("chalk", chalk, "m4")})
	var crumbs := add_prop("crumbs+eraser", Vector3(1.45, 0.747, 3.45), 0.5)
	crumbs.get_child(1).position = Vector3(0.07, 0, 0.03)
	spots.append({"id": "crumbs", "at": Vector3(1.45, 0.83, 3.45), "label": "Topla", "node": crumbs, "r": 1.3, "do": func() -> void: await take("crumbs", crumbs, "m5")})
	spots.append({"id": "kantin", "at": Vector3(22.7, 1.5, -0.2), "label": "İste", "r": 2.0, "do": _canteen})
	var cola := add_prop("cola+cap", Vector3(1.55, 0.467, 10.62))
	spots.append({"id": "cola2", "at": Vector3(1.55, 0.72, 10.62), "label": "Al", "node": cola, "r": 1.5, "do": func() -> void: await take("cola2", cola, "m10")})
	spots.append({"id": "hazal", "at": Vector3(5.5, 1.35, -0.62), "label": "Konuş", "r": 1.3, "free": true, "do": func() -> void: await _chat("hazal", "m11")})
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
	var cafer := _p("cafer")
	var now := Time.get_ticks_msec() / 1000.0
	if cafer.visible and pl.actor.speed > 3.0 and cafer.global_position.distance_to(p) < 3.6 and Look.zone_at(p) == "hall" and now - _scolded > 25.0:
		_scolded = now
		cafer.gaze = pl.actor
		g.remark("m13")
	if _ball and is_instance_valid(_ball):
		var b := _ball.global_position - p
		b.y = 0
		if b.length() < 0.42 and pl.actor.speed > 0.4:
			_ball.apply_central_impulse((b.normalized() * (1.0 + pl.actor.speed * 0.55) + Vector3(0, 0.45, 0)) * 0.4 * 0.9)
			Sound.fx("step1", 0.0, 1.5)
		var recep := _p("recep")
		if recep.visible:
			_recep_plays(recep, dt)
		var q := _ball.global_position
		if q.z > 18.95 and q.z < 21.95 and q.y < 2.1 and ((q.x < -10.0 and q.x > -10.9) or (q.x > 16.0 and q.x < 16.9)):
			Sound.fx("cheer", 0.0)
			g.ui.card("GOOOL!", 0.9)
			_scored += 1
			_ball.linear_velocity = Vector3.ZERO
			_ball.angular_velocity = Vector3.ZERO
			_ball.global_position = Vector3(3, 0.4, 20.5)


## Recep chases the ball on the pitch and kicks it about.
func _recep_plays(m: Actor, dt: float) -> void:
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


# ================================================================== the formula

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
	emre.pose("idle")
	emre.mood = 0.9
	g.shot(Vector3(-1.5, 1.7, 5.5), Vector3(-4.1, 1.3, 1.2), 52.0, Vector3(-0.2, 0, -0.2), 6.0)
	var onur := _p("onur")
	var sedat := g.place("sedat", Vector3(-3.95, 0, -0.9), 0.0, "back")
	g.walk(sedat, [Vector3(-3.75, 0, 0.7), Vector3(-3.05, 0, 2.7)], 1.7, 0.15)
	emre.gaze = sedat
	await g.say("tahta2", 0.3)
	onur.gaze = sedat
	_p("omer").gaze = sedat
	await g.wait(0.9)
	await g.say("tahta1", 0.2)
	await argue("sd", sedat, onur)
	await u.fade(1.0, 0.4)
	g.end_scene()


# ================================================================== mixing

func mixing() -> void:
	var u := g.ui
	Sound.music("work")
	g.place("omer", Vector3(SEAT_X, 0, 6.4), Game.W, "sit")
	g.place("onur", Vector3(SEAT_X, 0, 5.6), Game.W, "sit")
	g.place("emre", Vector3(SEAT_X, 0, 4.8), Game.W, "sit")
	for w in ["omer", "onur", "emre"]:
		_p(w).gaze_at = DESK + Vector3(0, 0.05, 0)
	g.shot(Vector3(1.35, 1.5, 5.30), Vector3(3.35, 0.95, 5.60), 44.0, Vector3(0.2, -0.05, 0.1), 6.0)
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
	g.shot(Vector3(1.50, 1.35, 5.60), Vector3(3.35, 0.98, 5.60), 46.0, Vector3(0.25, 0, 0), 7.0)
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


# ================================================================== drawing lots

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
	pot.global_position = Vector3(-2.2, 0.748, 3.3)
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


# ================================================================== the potion works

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


# ================================================================== invisible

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


# ================================================================== the end

## A hot dog for a hand that is at the mouth: it points at the face with the mayonnaise on top.
func _in_hand(a: Actor, t: Node3D) -> void:
	a.hand_r.add_child(t)
	var f := a.global_transform.basis.z.normalized()
	var side := Vector3.UP.cross(f).normalized()
	var x := (side * -0.85 + f * 0.45 + Vector3(0, 0.05, 0)).normalized()
	var z := x.cross(Vector3.UP).normalized()
	a.settle()
	var hand: Transform3D = a.skel.global_transform * a.skel.get_bone_global_pose(a._bone.handR)
	var grip: Vector3 = hand * (a._rest.handR.origin.normalized() * 0.095)
	t.transform = hand.affine_inverse() * Transform3D(Basis(x, z.cross(x), z), grip + f * 0.03 + Vector3(0, 0.01, 0))


func flying() -> void:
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
		var t := Props.make("sosisli+mayo")
		_in_hand(a, t)
		Look.apply_light(Props.materials(t), Look.light_at(a.global_position))
		bag.append(t)
	var onur := g.place("onur", Vector3(6.6, 0, 13.4), -PI / 2 - 0.3)
	onur.vanish = 1.0
	onur.steps_loud = 0.7
	var toast := add_prop("sosisli+mayo", Vector3(6.6, 0.95, 13.4))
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
	carry.kill()
	# the potion wears off
	g.shot(Vector3(0.2, 1.65, 14.2), Vector3(2.4, 1.0, 11.4), 44.0, Vector3(0.2, 0, -0.3), 7.0)
	Sound.fx("bubble")
	await g.wait(0.5)
	Sound.fx("poof")
	var puff := Potion.puff()
	g.add_child(puff)
	bag.append(puff)
	puff.global_position = onur.global_position + Vector3(0, 0.9, 0)
	puff.emitting = true
	toast.visible = false
	onur.pose_mix("eat", "idle", 100.0)
	var mine := Props.make("sosisli+mayo")
	bag.append(mine)
	await g.frames(2)
	_in_hand(onur, mine)
	Look.apply_light(Props.materials(mine), Look.light_at(onur.global_position))
	var v := g.create_tween()
	v.tween_property(onur, "vanish", 0.0, 1.2)
	await g.wait(1.3)
	if g.skipping:
		v.kill()
	onur.vanish = 0.0
	omer.pose_mix("cheer", "sit_bench", 12.0)
	omer.smile = 1.0
	emre.smile = 1.0
	omer.gaze = onur
	emre.gaze = onur
	onur.gaze = omer
	await g.say("geri1", 0.3)
	single("onur", 0.35)
	onur.pose("slouch")
	onur.smile = -0.5
	await g.say("geri2", 0.3)
	g.shot(Vector3(0.6, 1.25, 13.2), Vector3(1.25, 0.95, 10.6), 40.0, Vector3(0.1, 0, -0.3), 9.0)
	omer.pose("sit_bench")
	await g.say("geri3", 0.3)
	omer.pose_mix("point_up", "sit_bench")
	await g.say("geri4", 0.4)
	await u.fade(1.0, 0.7)
	g.end_scene()


# ================================================================== from Karaköy up to Taksim

func taksim() -> void:
	var u := g.ui
	Sound.music("evening")
	Sound.ambience("sea")
	var o := Look.STREET
	var boys: Array[Actor] = [_p("omer"), _p("onur"), _p("emre")]
	var ferry := Props.make("ferry")
	_dusk(ferry)
	g.add_child(ferry)
	bag.append(ferry)
	ferry.global_position = o + Vector3(-34, -1.45, 46)
	g.create_tween().tween_property(ferry, "global_position:x", o.x + 50.0, 70.0)
	var gulls: Array[Node3D] = []
	for i in 6:
		var b := Node3D.new()
		for n in ["gull", "gull_l", "gull_r"]:
			b.add_child(Props.make(n).get_child(0).duplicate())
		_dusk(b)
		g.add_child(b)
		bag.append(b)
		gulls.append(b)
	var cart := Props.make("cart")
	g.add_child(cart)
	bag.append(cart)
	cart.global_position = o + Vector3(-2.6, SmokeGame.ground(68), -68)
	cart.rotation.y = PI / 2 - 0.2
	Props.light(cart)
	var seller := g.place("kantinci", o + Vector3(-3.5, SmokeGame.ground(68), -68.2), PI / 2, "point_up")
	var tram := Props.make("tram")
	g.add_child(tram)
	bag.append(tram)
	tram.global_position = o + Vector3(0, 10.9, -96)
	Props.light(tram)
	var walkers: Array[Actor] = [g.place("hazal", o + Vector3(2.1, SmokeGame.ground(36), -36), 0.0), g.place("burak", o + Vector3(-2.2, 11.0, -84), 0.0)]
	var m := _game(SmokeGame.new()) as SmokeGame
	m.boys = boys
	m.rest = func() -> void:
		walkers[1].visible = false
		await (_game(RateGame.new()) as RateGame).play()
		walkers[1].visible = true
	var run := [true]
	var live := func() -> void:
		var t := 0.0
		var rang := false
		while run[0] and is_instance_valid(tram):
			var dt := get_process_delta_time()
			t += dt
			for i in gulls.size():
				var a := t * (0.22 + i * 0.03) + i * 1.3
				var r := 9.0 + i * 2.2
				gulls[i].global_position = o + Vector3(cos(a) * r - 2.0, 6.5 + i * 0.9 + sin(t + i), 17.0 + sin(a) * r * 0.7)
				gulls[i].rotation = Vector3(0, -a, 0.35)
				var flap := sin(t * (5.0 + i * 0.4) + i) * 0.5 * (0.5 + 0.5 * sin(t * 0.6 + i))
				gulls[i].get_child(1).rotation.z = -flap
				gulls[i].get_child(2).rotation.z = flap
			# the tram meets them on the avenue and rolls by on its rails
			if m.way > 58.0 and tram.global_position.z < o.z - 40.0:
				if not rang:
					rang = true
					Sound.fx("trambell")
				tram.global_position.z += dt * 2.6
				tram.global_position.y = SmokeGame.ground(-(tram.global_position.z - o.z)) + 0.0
				tram.visible = tram.global_position.z < o.z - 55.0
				Props.light(tram)
			for i in 2:
				var w := walkers[i]
				var from := [36.0, 84.0][i] as float
				if absf(m.way - from) < 26.0:
					var z := -(w.global_position.z - o.z) - dt * 1.1
					if z > from - 30.0:
						w.speed = 1.1
						w.global_position = Vector3(w.global_position.x, SmokeGame.ground(z), o.z - z)
			seller.gaze = boys[0]
			await get_tree().process_frame
	for b in boys:
		g.place(b.who, o, PI)
	m.way = SmokeGame.START
	m.setup()
	m.set_process(false)
	live.call()
	g.shot(o + Vector3(11.0, 2.4, 1.5), o + Vector3(-9.0, 3.6, 40.0), 52.0, Vector3(-2.0, 0.2, -0.4), 8.0)
	u.fade(0.0, 1.2)
	await g.say("yol1", 1.4)
	g.shot(o + Vector3(1.3, 1.5, -1.0), o + Vector3(-0.1, 1.25, 2.8), 44.0, Vector3(-0.3, 0, 0.3), 7.0)
	await g.wait(1.6)
	g.end_scene()
	m.set_process(true)
	await m.play()
	Sound.ambience("")
	g.begin_scene()
	m.set_process(false)
	# Taksim
	for i in 3:
		g.place(boys[i].who, o + Vector3(-0.85 + i * 0.85, 11.0, -103.4), PI, "idle")
		boys[i].smile = 0.6
	g.shot(o + Vector3(1.9, 12.6, -98.9), o + Vector3(-0.5, 13.1, -112.0), 50.0, Vector3(-0.6, 0, -0.3), 9.0)
	boys[2].pose("point_up")
	await g.say("yol17", 0.4)
	boys[2].pose("idle")
	g.shot(o + Vector3(0.9, 12.55, -106.0), o + Vector3(-0.05, 12.35, -103.4), 40.0, Vector3(-0.3, 0, 0), 9.0)
	boys[1].gaze = boys[0]
	await g.say("yol18", 0.3)
	boys[0].gaze = boys[1]
	boys[2].gaze = boys[1]
	await g.say("yol19", 0.6)
	g.glide(o + Vector3(0.6, 14.6, -93.0), o + Vector3(0, 13.4, -117.0), 48.0, 6.0)
	for b in boys:
		b.gaze = null
	await g.say("yol20", 0.8)
	Sound.fx("end")
	await u.card("SON", 2.4)
	Sound.music("title")
	await u.card("Ömer · Onur · Emre", 1.8)
	await u.card("Müdür Cafer · Güzin Hoca · Sedat Hoca", 1.8)
	if g.hava > 0:
		await u.card("Onur'un hava puanı: %d" % g.hava, 2.0)
	await u.card("2008'de bir teneffüste çekilen\n\"İksir\" videosundan", 2.6)
	run[0] = false


## Evening light for things that are too far out for the street's own light.
func _dusk(n: Node3D) -> void:
	Look.apply_light(Props.materials(n), [Vector3(1.0, 0.62, 0.40), Vector3(0.50, 0.44, 0.62), Look.DUSK.normalized(), Look.EXPO.street])
