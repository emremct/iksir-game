extends GutTest
## Quick checks of rules and data. The whole story is played by test_story.gd.


func test_every_spoken_line_has_a_recording() -> void:
	var src := ""
	for f in DirAccess.get_files_at("res://scripts"):
		if f.ends_with(".gd"):
			src += FileAccess.get_file_as_string("res://scripts/" + f)
	var re := RegEx.create_from_string("(?:say|remark)\\(\"([a-z]+[0-9]+)\"")
	var n := 0
	for id: String in Sound.lines: # those that are put together from parts, too
		assert_true(ResourceLoader.exists("res://assets/voice/%s.ogg" % id), "voice of " + id)
	for m in re.search_all(src):
		var id := m.get_string(1)
		assert_true(Sound.lines.has(id), "text of " + id)
		assert_true(ResourceLoader.exists("res://assets/voice/%s.ogg" % id), "voice of " + id)
		n += 1
	assert_gt(n, 50)


func test_every_sound_effect_exists() -> void:
	var re := RegEx.create_from_string("Sound\\.fx\\(\"([a-z0-9]+)\"")
	for f in DirAccess.get_files_at("res://scripts"):
		if f.ends_with(".gd"):
			for m in re.search_all(FileAccess.get_file_as_string("res://scripts/" + f)):
				assert_true(ResourceLoader.exists("res://assets/audio/%s.ogg" % m.get_string(1)), f + " " + m.get_string(1))


func test_zones() -> void:
	assert_eq(Look.zone_at(Vector3(0, 0, 3)), "class")
	assert_eq(Look.zone_at(Vector3(5, 0, -1.6)), "hall")
	assert_eq(Look.zone_at(Vector3(-9, 0, 3)), "hall")
	assert_eq(Look.zone_at(Vector3(20, 0, 2)), "kantin")
	assert_eq(Look.zone_at(Vector3(3, 0, 20)), "outside")
	assert_eq(Look.zone_at(Look.STREET + Vector3(0, 0, -20)), "street")


func test_light_is_never_black_where_people_stand() -> void:
	for p in [Vector3(-3, 0, 4), Vector3(5, 0, -1.6), Vector3(-9, 0, 1), Vector3(21, 0, 1), Vector3(23.2, 0, 0), Vector3(3, 0, 20), Vector3(1.2, 0, 10.6), Vector3(3.49, 0, 5.6), Look.STREET + Vector3(0, 0, -2), Look.STREET + Vector3(0, 5, -25), Look.STREET + Vector3(0, 11, -100)]:
		var l := Look.light_at(p)
		assert_gt((l[0] as Vector3).y * 0.5 + (l[1] as Vector3).y, 0.05, str(p))


func test_potion_level_is_clamped() -> void:
	var p := Potion.new()
	add_child_autofree(p)
	p.level = 5.0
	assert_almost_eq(p.surface(), Potion.BOTTOM + Potion.HIGH, 0.0001)
	p.level = 0.0
	assert_almost_eq(p.surface(), Potion.BOTTOM, 0.0001)


func test_a_mark_close_to_the_friends_is_worth_more() -> void:
	assert_eq(RateGame.fit(9, 3, 2), 2)
	assert_eq(RateGame.fit(7, 3, 2), 1)
	assert_eq(RateGame.fit(3, 3, 2), 0)
	assert_eq(RateGame.fit(0, 3, 2), 0, "no mark, no points")


func test_every_chapter_has_a_name() -> void:
	assert_eq(Story.CHAPTERS.size(), 13)


func test_the_street_has_no_holes() -> void:
	for i in 1000:
		var m := i * 0.1
		assert_lt(absf(SmokeGame.ground(m + 0.1) - SmokeGame.ground(m)), 0.2, "at %.1f m" % m)


func test_the_dance_is_heard_even_with_the_music_switched_off() -> void:
	var was := Sound.music_on
	for on: bool in [true, false]:
		Sound.music_on = on
		Sound.music("idle", 0.05) # from the corner, through the short talk, into the dance
		Sound.music("")
		Sound.music("dance", 0.05, 0.0, true)
		await wait_seconds(0.4)
		var p := Sound._music[Sound._now]
		assert_true(p.playing and p.stream.resource_path.contains("dance"), "the song plays")
		assert_gt(p.volume_db + AudioServer.get_bus_volume_db(AudioServer.get_bus_index(p.bus)), -20.0, "loud enough, music " + str(on))
		assert_gt(Sound.song_time(), 0.05, "the song moves on")
		Sound.music("", 0.05)
		await wait_seconds(0.2)
	Sound.music_on = was


func test_the_other_students_are_hazal_burak_and_recep() -> void:
	for id: String in ["hazal", "burak", "recep"]:
		assert_eq(UI.NAMES[id][0], id.capitalize())
	for id: String in ["elif", "zeynep", "mert", "can"]:
		assert_false(UI.NAMES.has(id), id)
	for id: String in Sound.lines:
		assert_true(UI.NAMES.has(Sound.lines[id].who), "speaker of " + id)


func test_the_school_window_stays_away_from_the_evening_street() -> void:
	var w := World.new()
	add_child_autofree(w)
	var c := Camera3D.new()
	add_child_autofree(c)
	c.position = Vector3(0, 1.5, 3)
	c.make_current()
	await wait_physics_frames(4)
	assert_true(w.view.visible, "the yard is behind the windows of the classroom")
	w.show_street(true)
	await wait_physics_frames(4)
	assert_false(w.view.visible, "but not in the evening, even if the camera is still in the classroom")
