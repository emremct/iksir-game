extends GutTest
## The games of the second version, played with real touches.

var g: Game


func before_each() -> void:
	g = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	g.saving = false
	add_child(g)
	await wait_seconds(0.5)


func after_each() -> void:
	Engine.time_scale = 1.0
	g.queue_free()
	await wait_frames(2)


func _until(what: Callable, limit: float, bot := true) -> bool:
	var t0 := Time.get_ticks_msec()
	while not what.call():
		if Time.get_ticks_msec() - t0 > limit * 1000.0:
			return false
		if bot:
			Bot.tick(g)
		await get_tree().process_frame
	return true


## Goes to a chapter and waits for one of its small games.
func _open(chapter: int, type: Variant, ready := Callable()) -> MiniGame:
	g.ui.chosen.emit("ch%d" % chapter)
	var f := [null]
	var there := func() -> bool:
		g.skipping = g.in_scene
		for n in g.get_children():
			if is_instance_of(n, type) and n.board.is_inside_tree():
				f[0] = n
		return f[0] != null and (not ready.is_valid() or ready.call(f[0]))
	assert_true(await _until(there, 30.0, false), "the game opens")
	g.skipping = false
	return f[0]


func _finger(at: Vector2, down: bool, index := 1834) -> void:
	var e := InputEventScreenTouch.new()
	e.index = index
	e.position = at
	e.pressed = down
	g.get_viewport().push_input(e, true)


func _drag(at: Vector2, by: Vector2, index := 1834) -> void:
	var e := InputEventScreenDrag.new()
	e.index = index
	e.position = at
	e.relative = by
	g.get_viewport().push_input(e, true)


func test_oath_counts_the_held_finger() -> void:
	g.ui.chosen.emit("ch1")
	var walk := func() -> bool:
		g.skipping = g.in_scene
		return g.player.enabled
	assert_true(await _until(walk, 20.0, false))
	var f := [null]
	var ours := func() -> bool:
		g.skipping = g.in_scene
		for n in g.get_children():
			if n is OathGame:
				f[0] = n
		return f[0] != null and f[0]._ours
	assert_true(await _until(ours, 40.0), "our turn to speak")
	var m: OathGame = f[0]
	m.auto = false
	var was := m.good
	_finger(Vector2(1150, 590), true)
	await wait_seconds(0.8)
	assert_gt(m.good, was + 0.4)
	_finger(Vector2(1150, 590), false)
	await wait_seconds(0.1)
	assert_false(m.down)


func test_corner_things_open_by_touch() -> void:
	var m := await _open(2, HubGame) as HubGame
	await wait_seconds(1.0)
	var got := [""]
	var p := g.cam.unproject_position(m.things[1].at)
	_finger(p, true)
	_finger(p, false)
	await wait_seconds(0.3)
	assert_false(m.board.visible if is_instance_valid(m) else false, "the drawing was chosen")
	var s := [null]
	var there := func() -> bool:
		for n in g.get_children():
			if n is SketchGame and n._open: # the paper lies still
				s[0] = n
		return s[0] != null
	assert_true(await _until(there, 15.0, false), "paper is on the table")
	var k: SketchGame = s[0]
	var r := k._paper()
	for l in k._guide:
		_finger(r.position + l[0] * r.size.x / SketchGame.W, true)
		for i in range(1, l.size()):
			await wait_frames(2)
			_drag(r.position + l[i] * r.size.x / SketchGame.W, Vector2.ONE)
		await wait_frames(2)
		_finger(r.position, false)
		await wait_frames(2)
	assert_gt(k.covered(), 0.85, "following the dots draws Cafer")
	_finger(k._done_at().get_center(), true)
	_finger(k._done_at().get_center(), false)
	await wait_seconds(0.2)
	assert_true(k._done)


func test_radio_turns_with_the_finger() -> void:
	var h := await _open(2, HubGame) as HubGame
	await wait_seconds(0.5)
	var p := g.cam.unproject_position(h.things[2].at)
	_finger(p, true)
	_finger(p, false)
	var s := [null]
	var there := func() -> bool:
		for n in g.get_children():
			if n is RadioGame and n.board.is_inside_tree():
				s[0] = n
		return s[0] != null
	assert_true(await _until(there, 15.0, false), "radio is on")
	var m: RadioGame = s[0]
	_finger(Vector2(500, 600), true)
	for i in 20:
		_drag(Vector2(500 + i * 10, 600), Vector2((m.bands[0] - 88.6) / 0.014 / 20.0, 0))
		await get_tree().process_frame
	assert_almost_eq(m.freq, m.bands[0], 0.3)
	await wait_seconds(1.7)
	assert_true(m.found[0], "the first band was found")


func test_dance_hits_on_the_beat() -> void:
	var m := await _open(3, DanceGame) as DanceGame
	var n: Dictionary = m.notes[0]
	var due := func() -> bool: return m.clock >= n.t - 0.03
	assert_true(await _until(due, 15.0, false))
	_finger(m._spot(n.who), true)
	_finger(m._spot(n.who), false)
	assert_eq(m.hits, 1)


func test_answers_are_buttons() -> void:
	g.ui.chosen.emit("ch3")
	g.skipping = false
	var got := [-5]
	(func() -> void: got[0] = await g.ui.ask(["bir", "iki", "uc"], 5.0)).call()
	await wait_seconds(0.6)
	assert_eq(g.ui.asking, 3)
	g.ui.answer(1)
	await wait_seconds(0.2)
	assert_eq(got[0], 1)
	assert_eq(g.ui.asking, 0)


func test_mayonnaise_lands_on_the_sausage() -> void:
	g.ui.close_menu()
	g.end_scene()
	var dog := Props.make("sosisli+tray")
	g.add_child(dog)
	dog.global_position = Vector3(22.40, 1.053, 0.10)
	dog.rotation.y = PI / 2
	var m := MayoGame.new()
	m.hot_dog = dog
	m.g = g
	m.position = dog.global_position
	g.add_child(m)
	m.play()
	await wait_seconds(1.0)
	var from := g.cam.unproject_position(dog.to_global(Vector3(-0.085, 0.045, 0)))
	var to := g.cam.unproject_position(dog.to_global(Vector3(0.085, 0.045, 0)))
	_finger(from, true)
	for i in 60:
		_drag(from.lerp(to, i / 59.0), Vector2.ONE)
		await get_tree().process_frame
	_finger(to, false)
	assert_gt(m.covered(), 0.7, "one stroke covers it")
	assert_gt(m.on, m.used * 0.7, "most of it is on the sausage")
	_finger(m._button().get_center(), true)
	await wait_seconds(0.3)
	assert_true(m._done)


func test_the_cigarette_goes_to_the_friend_who_is_touched() -> void:
	var asked := func(m: SmokeGame) -> bool: return m._asking
	Engine.time_scale = 5.0 # up the steps first
	var m := await _open(13, SmokeGame, asked) as SmokeGame
	Engine.time_scale = 1.0
	assert_lt(Vector2(m.boys[1].global_position.x - Look.STREET.x, m.boys[1].global_position.z).distance_to(Vector2(SmokeGame.TOWER.x, SmokeGame.TOWER.z)), 7.5, "they stand at the foot of the Galata tower")
	await wait_seconds(0.3)
	assert_eq(m.holder, 1)
	assert_true(m.boys[0].visible and m.boys[1].visible and m.boys[2].visible, "all three are there")
	var p := g.cam.unproject_position(m.boys[2].head_position())
	_finger(p, true)
	_finger(p, false)
	await wait_seconds(0.8)
	assert_eq(m.holder, 2)
	assert_eq(m.passes, 1)


func test_the_mark_that_is_touched_counts() -> void:
	g.ui.chosen.emit("ch13")
	var f := [null]
	Engine.time_scale = 6.0
	var there := func() -> bool:
		for n in g.get_children():
			if n is RateGame:
				n.auto = false
				f[0] = n
		return f[0] != null and f[0].asking
	assert_true(await _until(there, 40.0), "they sit down after the cigarette")
	Engine.time_scale = 1.0
	var m := f[0] as RateGame
	m.auto = false
	m.picked = 0
	await wait_seconds(0.4)
	assert_true(m.her.visible, "she is walking by")
	for i in range(1, 11):
		assert_true(Rect2(Vector2.ZERO, m.board.size).grow(-40).has_point(m._button(i)), "button %d is on the screen" % i)
	_finger(m._button(8), true)
	_finger(m._button(8), false)
	assert_eq(m.picked, 8)
	_finger(m._button(2), true)
	_finger(m._button(2), false)
	assert_eq(m.picked, 8, "the first mark stays")
	assert_true(await _until(func() -> bool: return m.given.size() == 1, 12.0, false), "the cards come up")
	assert_eq(m.given[0], 8)
	assert_eq(m.points, 2)
