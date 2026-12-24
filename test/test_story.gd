extends GutTest
## Walking, stealth and the first four small games, played with fingers. The story itself: test_play_a.gd and test_play_b.gd.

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


func _start(chapter: int) -> void:
	g.ui.chosen.emit("ch%d" % chapter)
	var skip := func() -> bool:
		g.skipping = g.in_scene
		return g.player.enabled
	assert_true(await _until(skip, 20.0, false), "controls given to the player")


func test_walls_hold_the_player() -> void:
	await _start(5)
	g.player.put(Vector3(-3.05, 0, 5.2), 0.0)
	g.ui.auto_stick = Vector2(0, -1)
	await wait_seconds(2.0)
	assert_lt(g.player.global_position.z, 7.0, "stays inside the classroom")
	g.player.put(Vector3(-3.9, 0, 0.9), PI)
	await wait_seconds(1.2)
	assert_lt(g.player.global_position.z, -0.6, "walks through the open door")
	assert_gt(g.player.global_position.z, -3.3, "corridor wall holds")


func test_shoes_are_only_noticed_when_they_walk() -> void:
	await _start(11)
	var s: StealthGame = g.find_children("*", "StealthGame", true, false)[0] if not g.find_children("*", "StealthGame", true, false).is_empty() else null
	if s == null:
		for n in g.get_children():
			if n is StealthGame:
				s = n
	assert_not_null(s)
	g.player.put(Vector3(1.0, 0, -1.6), PI / 2)
	await wait_seconds(1.2)
	assert_true(s.watchers[0].sees, "the teacher looks at the shoes")
	assert_eq(s.suspicion, 0.0, "shoes that stand still are fine")
	g.ui.auto_stick = Vector2(0, -1)
	await wait_seconds(1.6)
	assert_eq(s.caught_times, 1, "walking shoes are caught")


func test_mistakes_in_the_formula_cost_a_star_not_the_game() -> void:
	await _start_formula()


func _start_formula() -> void:
	g.ui.chosen.emit("ch7")
	var f := [null]
	var ready := func() -> bool:
		g.skipping = g.in_scene
		for n in g.get_children():
			if n is FormulaGame:
				f[0] = n
		return f[0] != null and (f[0] as FormulaGame)._listening
	assert_true(await _until(ready, 25.0, false), "the player's turn comes")
	var m: FormulaGame = f[0]
	m.press((m.order[0] + 1) % 4)
	await wait_seconds(0.3)
	assert_eq(m._misses, 1)
	var again := func() -> bool: return m._listening
	assert_true(await _until(again, 12.0, false), "the round is played again")


func _finger(index: int, at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = index
	e.position = at
	e.pressed = down
	g.get_viewport().push_input(e, true)


func test_pouring_works_with_any_finger_number() -> void:
	g.ui.chosen.emit("ch8")
	var f := [null]
	var ready := func() -> bool:
		g.skipping = g.in_scene
		for n in g.get_children():
			if n is MixGame:
				f[0] = n
		return f[0] != null and (f[0] as MixGame)._line.visible
	assert_true(await _until(ready, 25.0, false), "the first bottle is up")
	await wait_seconds(0.6)
	_finger(1834, Vector2(600, 300), true)
	await wait_seconds(1.4)
	var m: MixGame = f[0]
	assert_gt(m.pot.level, 0.05, "cola flows while the finger is down")
	_finger(1834, Vector2(600, 300), false)
	await wait_seconds(0.6)
	assert_false(m._down)


func test_stirring_with_uneven_touches() -> void:
	var m := MixGame.new()
	m.g = g
	g.add_child(m)
	g.shot(MixGame.CUP + Vector3(0.66, 0.34, 0.0), MixGame.CUP + Vector3(-0.03, 0.125, 0.0), 40.0)
	g.ui._root.add_child(m._bar)
	m._running = true
	m.pot.level = 0.74
	m._stir()
	await wait_seconds(0.8)
	_finger(77, Vector2(700, 300), true)
	var c := g.cam.unproject_position(MixGame.CUP + Vector3(0, m.pot.surface(), 0))
	for i in 24: # ten jumps a second, one and a half turns a second
		var e := InputEventScreenDrag.new()
		e.index = 77
		e.position = c + Vector2.from_angle(i * 0.94) * 160.0
		g.get_viewport().push_input(e, true)
		await wait_seconds(0.1)
	assert_between(m._fill, 0.2, 0.6, "three and a half turns fill about a third")
	_finger(77, Vector2(700, 300), false)


func test_nobody_stands_in_a_wall_while_collecting() -> void:
	await _nobody_in_a_wall(5)


func test_nobody_stands_in_a_wall_while_asking_for_coins() -> void:
	await _nobody_in_a_wall(6)


func test_nobody_stands_in_a_wall_while_onur_is_invisible() -> void:
	await _nobody_in_a_wall(11)


func _nobody_in_a_wall(chapter: int) -> void:
	await _start(chapter)
	var walls: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/light/school.json")).colliders
	var seen := 0
	for a: Actor in g.people.values():
		if not a.visible or a._target.has("_hip"):
			continue
		seen += 1
		var p := a.global_position
		for c: Array in walls:
			if c[5] > 0.3 and c[2] < 1.0:
				var near := Vector2(clampf(p.x, c[0], c[3]), clampf(p.z, -c[4], -c[1]))
				if near.distance_to(Vector2(p.x, p.z)) < 0.15:
					fail_test("chapter %d: %s stands in %s" % [chapter, a.who, c])
	assert_gt(seen, 2, "people were there to look at")


func test_people_and_the_front_of_the_school_are_solid() -> void:
	await _start(5)
	g.player.put(Vector3(7.7, 0, -2.4), PI)
	g.ui.auto_stick = Vector2(0, -1)
	g.player.look_along(0.0)
	await wait_seconds(1.6)
	var r: Vector3 = g.people.recep.global_position
	assert_gt(Vector2(g.player.global_position.x - r.x, g.player.global_position.z - r.z).length(), 0.4, "does not walk through Recep")
	g.player.put(Vector3(11.4, 0, 9.0), PI)
	await wait_seconds(1.4)
	assert_gt(g.player.global_position.z, 7.2, "does not walk through the outside wall")
