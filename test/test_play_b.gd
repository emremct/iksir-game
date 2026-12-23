extends GutTest
## The bot plays chapters 7 to 13, six times faster than a person. The two halves meet in chapter 7, so they can run side by side.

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


func test_story_7_to_13() -> void:
	g.reached = 0
	g.finished = false
	Engine.time_scale = 6.0
	g.ui.chosen.emit("ch7")
	var seen := {}
	var done := func() -> bool:
		if g.reached > 0:
			seen[g.reached] = true
		return g.finished
	assert_true(await _until(done, 170.0), "got through, stopped in chapter %d" % g.reached)
	for c in range(7, 14):
		assert_true(seen.has(c), "chapter %d was played" % c)
	assert_gt(g.hava, 0, "Onur has argued")
