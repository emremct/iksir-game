class_name Game
extends Node3D
## Sets the stage, moves the camera and hands the scenes in Story their tools (say, walk, shot, wait).

const SAVE := "user://iksir.cfg"
const W := -PI / 2 ## yaw that faces the blackboard

var world: World
var ui: UI
var cam: Camera3D
var cine: PhantomCamera3D
var player: Player
var people := {}
var story: Story
var skipping := false ## true while a cutscene is being skipped
var in_scene := false
var reached := 0
var finished := false
var hava := 0 ## how cool Onur was in front of the teachers
var saving := true ## tests leave the player's save alone
var speed_up := 1.0 ## tests run the story faster
var goal_at := Vector3.INF
var photos: Array = [] ## the pictures of the day: [texture, words]

var _cine_tween: Tween
var _fov_tween: Tween
var _slow := 1.0 / 60.0
var _judge := 0.0
var _sharp := 1.0
var _before := 0.0
var _may_soften := true


func _ready() -> void:
	randomize()
	world = World.new()
	world.name = "World"
	add_child(world)
	ui = UI.new()
	ui.name = "UI"
	add_child(ui)
	ui.fade(1.0, 0.0)
	cam = Camera3D.new()
	cam.name = "Camera"
	cam.near = 0.05
	cam.far = 400.0
	cam.fov = 60.0
	add_child(cam)
	cam.add_child(PhantomCameraHost.new())
	cam.make_current()
	cine = PhantomCamera3D.new()
	cine.name = "CineCamera"
	cine.tween_on_load = false
	cine.tween_duration = 0.0
	cine.priority = 20
	add_child(cine)
	player = Player.create(ui)
	add_child(player)
	for n in ["omer", "onur", "emre", "cafer", "guzin", "sedat", "kantinci", "hazal", "recep", "burak"]:
		people[n] = Actor.create(n)
		add_child(people[n])
	ui.chosen.connect(_chosen)
	var c := ConfigFile.new()
	if c.load(SAVE) == OK:
		reached = int(c.get_value("game", "reached", 0))
		hava = int(c.get_value("game", "hava", 0))
		if int(c.get_value("game", "version", 1)) < 2: # the first version had eight chapters
			reached = [0, 4, 5, 7, 8, 9, 10, 11, 12][clampi(reached, 0, 8)]
		finished = bool(c.get_value("game", "finished", false))
		Sound.music_on = bool(c.get_value("game", "music", true))
	story = Story.new()
	story.name = "Story"
	story.g = self
	add_child(story)
	get_window().size_changed.connect(_set_sharp)
	_set_sharp()
	await frames(3)
	story.title()


func save(chapter: int) -> void:
	reached = maxi(reached, chapter)
	if not saving:
		return
	var c := ConfigFile.new()
	c.set_value("game", "reached", reached)
	c.set_value("game", "version", 2)
	c.set_value("game", "hava", hava)
	c.set_value("game", "finished", finished)
	c.set_value("game", "music", Sound.music_on)
	c.save(SAVE)


func _chosen(id: String) -> void:
	match id:
		"skip":
			if in_scene:
				skipping = true
				ui.ask_stop = true
				Sound.hush()
		"pause":
			if not get_tree().paused:
				get_tree().paused = true
				_pause_menu()
		"resume":
			ui.close_menu()
			get_tree().paused = false
		"music":
			Sound.music_on = not Sound.music_on
			save(reached)
			_pause_menu()
		"home":
			get_tree().paused = false
			Sound.music("", 0.2)
			Sound.ambience("")
			Sound.hush()
			get_tree().reload_current_scene()


func _pause_menu() -> void:
	ui.menu("Mola", [["Devam et", "resume"], ["Müzik: " + ("açık" if Sound.music_on else "kapalı"), "music"], ["Ana menü", "home"]])


func _process(delta: float) -> void:
	_keep_smooth(delta)
	Actor.calm = not in_scene and player.enabled
	if goal_at != Vector3.INF and not in_scene:
		var p := goal_at
		if cam.is_position_behind(p):
			var l := cam.global_transform.affine_inverse() * p
			ui.marker = ui.size() / 2.0 + Vector2(l.x, absf(l.y) + 0.5).normalized() * 4000.0
		else:
			ui.marker = cam.unproject_position(p)
		ui.marker_far = player.global_position.distance_to(p)
	elif ui.marker != Vector2.INF:
		ui.marker = Vector2.INF
		ui._layer.queue_redraw()
	# nobody's head may fill the picture: whoever stands in the lens is left out
	for a: Actor in people.values():
		if a.visible:
			a.in_lens = a.vanish < 0.5 and cam.global_position.distance_to(a.head_position()) < (0.62 if in_scene else 0.75)


## Slow phones get a slightly coarser 3D picture, if that helps; menus and texts stay sharp.
func _keep_smooth(delta: float) -> void:
	if delta > 0.25: # the tab was asleep, or something was loading
		return
	_slow = lerpf(_slow, delta, 0.02)
	_judge += delta
	if _judge < 4.0 or not _may_soften:
		return
	_judge = 0.0
	if _before > 0.0 and _slow > _before * 0.9: # not the picture's fault: back to sharp and leave it
		_may_soften = false
		_sharp = 1.0
		_set_sharp()
	elif _slow > 1.0 / 42.0 and _sharp > 0.55:
		_before = _slow
		_sharp -= 0.22
		_set_sharp()
	else:
		_before = 0.0


## Draws the 3D picture at most 900 lines high on phones with very dense screens.
func _set_sharp() -> void:
	var h := float(get_window().size.y)
	get_viewport().scaling_3d_scale = clampf(minf(1.0, 900.0 / maxf(h, 1.0)) * _sharp, 0.35, 1.0)


# ------------------------------------------------------------------ tools for the scenes

func frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func wait(t: float) -> void:
	var e := 0.0
	while e < t and not skipping:
		await get_tree().process_frame
		e += get_process_delta_time() * speed_up


func begin_scene() -> void:
	in_scene = true
	skipping = false
	player.enabled = false
	ui.controls = false
	ui.action = ""
	ui.no_hint()
	ui.goal("")
	ui.bars(true)
	cine.priority = 20


func end_scene() -> void:
	in_scene = false
	skipping = false
	ui.no_subtitle()
	ui.bars(false)
	for p: Actor in people.values():
		p.hush()


## Gives the controls back to the player, behind `a`.
func play_as(a: Actor, shoes := false) -> void:
	player.take(a, shoes)
	player.pcam.tween_duration = 0.0 if ui.is_dark() else 0.8
	await get_tree().process_frame
	cine.priority = 0
	player.pcam.priority = 10
	_fov(62.0 if not shoes else 58.0, 0.0 if ui.is_dark() else 0.6)
	player.enabled = true
	ui.controls = true
	ui.pause_button(true)


func _fov(f: float, secs: float) -> void:
	if _fov_tween:
		_fov_tween.kill()
	if secs <= 0.0:
		cam.fov = f
	else:
		_fov_tween = create_tween()
		_fov_tween.tween_property(cam, "fov", f, secs).set_trans(Tween.TRANS_SINE)


static func view(from: Vector3, to: Vector3) -> Transform3D:
	return Transform3D(Basis.IDENTITY, from).looking_at(to)


## Points the film camera. With `drift` it keeps moving slowly towards that offset.
func shot(from: Vector3, to: Vector3, fov := 40.0, drift := Vector3.ZERO, secs := 7.0) -> void:
	if _cine_tween:
		_cine_tween.kill()
	# wide screens see more at the sides; keep the framing height the same
	cine.global_transform = view(from, to)
	_fov(fov, 0.0)
	if drift != Vector3.ZERO:
		_cine_tween = create_tween()
		_cine_tween.tween_method(func(k: float) -> void: cine.global_transform = view(from + drift * k, to), 0.0, 1.0, secs / speed_up).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)


## Moves the film camera from where it is.
## Puts the camera somewhere at once, for games that move it themselves.
func cam_to(from: Vector3, to: Vector3, fov: float) -> void:
	cine.global_transform = view(from, to)
	if absf(cam.fov - fov) > 0.05:
		_fov(fov, 0.0)


func glide(from: Vector3, to: Vector3, fov: float, secs: float) -> void:
	if skipping or secs <= 0.0:
		shot(from, to, fov)
		return
	if _cine_tween:
		_cine_tween.kill()
	var a := cam.global_transform
	var b := view(from, to)
	_cine_tween = create_tween()
	_cine_tween.tween_method(func(k: float) -> void: cine.global_transform = a.interpolate_with(b, k), 0.0, 1.0, secs / speed_up).set_trans(Tween.TRANS_SINE)
	_fov(fov, secs / speed_up)


## Speaks a recorded line with its subtitle; a tap moves on.
func say(id: String, hold := 0.3) -> void:
	if skipping:
		return
	var l: Dictionary = Sound.lines[id]
	var who: String = l.who
	ui.subtitle(who, l.text)
	var a: Actor = people.get("onur" if who == "ghost" else who)
	for p: Actor in people.values():
		p.hush()
	if a:
		a.say(l.env, l.text)
	var dur := Sound.say(id) + hold
	var state := [false]
	var hit := func() -> void: state[0] = true
	ui.tapped.connect(hit)
	var e := 0.0
	while e < dur and not skipping:
		await get_tree().process_frame
		e += get_process_delta_time() * speed_up
		if state[0] and in_scene and e > 0.25:
			break
		state[0] = false if not in_scene else state[0]
	ui.tapped.disconnect(hit)
	if a:
		a.hush()
	Sound.hush()
	ui.no_subtitle()


## Keeps what the camera sees for the album at the end.
func snap(words: String) -> void:
	if skipping or DisplayServer.get_name() == "headless":
		return
	for p: Array in photos:
		if p[1] == words:
			return
	ui.visible = false
	ui._root.visible = false
	await RenderingServer.frame_post_draw
	var i := get_viewport().get_texture().get_image()
	ui.visible = true
	ui._root.visible = true
	if i == null or i.is_empty():
		return
	var s := i.get_size()
	var w := mini(s.x, s.y * 4 / 3)
	i = i.get_region(Rect2i((s.x - w) / 2, (s.y - w * 3 / 4) / 2, w, w * 3 / 4))
	i.resize(576, 432, Image.INTERPOLATE_BILINEAR)
	photos.append([ImageTexture.create_from_image(i), words])


## The same without stopping the game: the caller does not have to await it.
func remark(id: String) -> void:
	var l: Dictionary = Sound.lines[id]
	ui.subtitle(l.who, l.text)
	var a: Actor = people.get("onur" if l.who == "ghost" else l.who)
	if a:
		a.say(l.env, l.text)
	var dur := Sound.say(id)
	var text: String = l.text
	await get_tree().create_timer(dur + 0.4).timeout
	if ui._sub_text.text == text and not in_scene:
		ui.no_subtitle()


## Walks an actor through points; returns when it arrives.
func walk(a: Actor, points: Array, speed := 1.5, end_yaw := INF) -> void:
	for p: Vector3 in points:
		while a.global_position.distance_to(p) > 0.03 and not skipping:
			var dt := get_process_delta_time() * speed_up
			var d := p - a.global_position
			a.speed = speed
			a.rotation.y = lerp_angle(a.rotation.y, atan2(d.x, d.z), 1.0 - exp(-10.0 * dt))
			a.global_position = a.global_position.move_toward(p, speed * dt)
			await get_tree().process_frame
		if skipping:
			a.global_position = points[-1]
	a.speed = 0.0
	if end_yaw != INF:
		await turn(a, end_yaw)


func turn(a: Actor, yaw: float, secs := 0.35) -> void:
	var from := a.rotation.y
	var e := 0.0
	while e < secs and not skipping:
		await get_tree().process_frame
		e += get_process_delta_time() * speed_up
		a.rotation.y = lerp_angle(from, yaw, smoothstep(0.0, 1.0, minf(e / secs, 1.0)))
	a.rotation.y = yaw


func place(who: String, at: Vector3, yaw: float, pose := "idle") -> Actor:
	var a: Actor = people[who]
	a.visible = true
	a.global_position = at
	a.rotation.y = yaw
	a.speed = 0.0
	a.gaze = null
	a.gaze_at = Vector3.INF
	a.steps_loud = 0.0
	a.groove = 0.0
	a.pose(pose, 100.0)
	a.settle()
	return a


func hide_all() -> void:
	for a: Actor in people.values():
		a.visible = false
		a.speed = 0.0
		a.gaze = null
		a.gaze_at = Vector3.INF
		a.vanish = 0.0
		a.smile = 0.2
		a.mood = 0.0
		a.steps_loud = 0.0
		a.groove = 0.0


## Where a screen point meets a flat plane at height y (or, with `x_plane`, the wall x = value).
func touch_plane(p: Vector2, value: float, x_plane := false) -> Vector3:
	var o := cam.project_ray_origin(p)
	var d := cam.project_ray_normal(p)
	var pl := Plane(Vector3.RIGHT, value) if x_plane else Plane(Vector3.UP, value)
	var hit: Variant = pl.intersects_ray(o, d)
	return hit if hit != null else o + d
