class_name Actor
extends Node3D
## A person: poses, walking, talking and blinking are all computed here, there are no animation files.
## The model faces +Z. Every bone's rest rotation is zero, so a pose is a list of Euler angles in degrees.

const POSES := {
	"idle": {"uarmL": [4, 0, -30], "uarmR": [4, 0, 30], "farmL": [-14, 0, 0], "farmR": [-14, 0, 0], "fingL": [-18, 0, 0], "fingR": [-18, 0, 0]},
	"sit": {"_hip": 1.0, "spine": [6, 0, 0], "thighL": [-74, 6, 0], "thighR": [-74, -6, 0], "shinL": [72, 0, 0], "shinR": [72, 0, 0], "uarmL": [-34, 0, -26], "uarmR": [-34, 0, 26], "farmL": [-62, 0, -28], "farmR": [-62, 0, 28], "fingL": [-10, 0, 0], "fingR": [-10, 0, 0]},
	"sit_bored": {"_hip": 1.0, "spine": [16, 0, 0], "chest": [8, 0, 0], "neck": [4, 0, 4], "head": [2, 0, 5], "thighL": [-74, 6, 0], "thighR": [-74, -6, 0], "shinL": [72, 0, 0], "shinR": [72, 0, 0], "uarmL": [-46, 0, -28], "farmL": [-60, 0, -34], "uarmR": [-56, 0, 22], "farmR": [-126, 0, 16], "fingR": [-60, 0, 0]},
	"sit_bench": {"_hip": 1.0, "spine": [-6, 0, 0], "neck": [4, 0, 0], "thighL": [-78, 8, 0], "thighR": [-78, -8, 0], "shinL": [70, 0, 0], "shinR": [70, 0, 0], "uarmL": [-22, 0, -24], "uarmR": [-22, 0, 24], "farmL": [-66, 0, -22], "farmR": [-66, 0, 22]},
	"think": {"uarmR": [-52, 0, 12], "farmR": [-112, 0, 26], "fingR": [-50, 0, 0], "uarmL": [-18, 0, -28], "farmL": [-86, 0, -48], "head": [-6, 0, -8]},
	"point_up": {"uarmR": [-120, 0, 22], "farmR": [-42, 0, 0], "fingR": [-20, 0, 0], "head": [-6, 0, 0]},
	"write": {"uarmR": [-104, 0, 8], "farmR": [-34, 0, 0], "fingR": [-62, 0, 0], "uarmL": [6, 0, -30], "farmL": [-20, 0, 0]},
	"offer": {"uarmR": [-52, 0, 8], "farmR": [-52, 0, 0], "fingR": [-66, 0, 0]},
	"offer_both": {"uarmR": [-48, 0, 10], "farmR": [-58, 0, 16], "uarmL": [-48, 0, -10], "farmL": [-58, 0, -16]},
	"hold": {"uarmR": [-28, 0, 24], "farmR": [-88, 0, 14], "fingR": [-60, 0, 0]},
	"drink": {"uarmR": [-74, 0, 20], "farmR": [-124, 0, 20], "fingR": [-60, 0, 0], "head": [-24, 0, 0], "neck": [-8, 0, 0], "chest": [-6, 0, 0]},
	"cheer": {"uarmL": [-158, 0, -16], "uarmR": [-158, 0, 16], "farmL": [-26, 0, 0], "farmR": [-26, 0, 0], "fingL": [-70, 0, 0], "fingR": [-70, 0, 0], "head": [-12, 0, 0]},
	"shock": {"uarmL": [-46, 0, -8], "uarmR": [-46, 0, 8], "farmL": [-116, 0, -20], "farmR": [-116, 0, 20], "chest": [-8, 0, 0], "head": [-4, 0, 0], "fingL": [-6, 0, 0], "fingR": [-6, 0, 0]},
	"cower": {"uarmL": [-30, 0, -6], "uarmR": [-30, 0, 6], "farmL": [-100, 0, -40], "farmR": [-100, 0, 40], "spine": [8, 0, 0], "head": [8, 0, 0]},
	"shrug": {"uarmL": [-10, 0, -4], "uarmR": [-10, 0, 4], "farmL": [-70, -50, 0], "farmR": [-70, 50, 0], "head": [0, 0, 9]},
	"folded": {"uarmL": [-34, 0, -26], "uarmR": [-34, 0, 26], "farmL": [-82, 0, -72], "farmR": [-76, 0, 70]},
	"back": {"uarmL": [22, 0, -26], "uarmR": [22, 0, 26], "farmL": [-30, 0, -50], "farmR": [-30, 0, 50], "chest": [-4, 0, 0]},
	"attention": {"uarmL": [2, 0, -36], "uarmR": [2, 0, 36], "farmL": [-8, 0, 0], "farmR": [-8, 0, 0], "chest": [-5, 0, 0]},
	"slouch": {"spine": [7, 0, 3], "chest": [6, 0, 0], "neck": [6, 0, 0], "head": [-4, 0, 9], "uarmL": [16, 0, -24], "uarmR": [16, 0, 24], "farmL": [-46, 0, -18], "farmR": [-46, 0, 18], "fingL": [-40, 0, 0], "fingR": [-40, 0, 0]},
	"eyeroll": {"uarmL": [-34, 0, -26], "uarmR": [-34, 0, 26], "farmL": [-82, 0, -72], "farmR": [-76, 0, 70], "head": [-17, 16, 13], "chest": [-5, -8, 0]},
	"waveoff": {"uarmR": [-66, 0, 34], "farmR": [-62, -34, 0], "fingR": [-8, 0, 0], "uarmL": [16, 0, -24], "farmL": [-46, 0, -18], "head": [0, -26, 8], "chest": [0, -14, 0]},
	"facepalm": {"uarmR": [-72, 0, 40], "farmR": [-134, 0, 50], "fingR": [-14, 0, 0], "head": [18, 0, 0], "neck": [6, 0, 0]},
	"scold": {"uarmR": [-68, 0, 32], "farmR": [-52, 0, 8], "fingR": [-46, 0, 0], "uarmL": [24, 0, -2], "farmL": [-34, 0, -78], "spine": [6, 0, 0], "head": [4, 0, 0]},
	"hips": {"uarmL": [24, 0, -2], "uarmR": [24, 0, 2], "farmL": [-34, 0, -78], "farmR": [-34, 0, 78], "chest": [-4, 0, 0]},
	"heart": {"uarmR": [-24, 0, 36], "farmR": [-96, 0, 64], "uarmL": [16, 0, -24], "farmL": [-30, 0, -10], "chest": [-9, 0, 0], "head": [-9, 0, 0]},
	"air_guitar": {"uarmL": [-46, 0, 26], "farmL": [-74, 0, -8], "fingL": [-66, 0, 0], "uarmR": [-10, 0, 14], "farmR": [-88, 0, 52], "fingR": [-50, 0, 0], "spine": [-7, 0, -6], "head": [10, 0, -8]},
	"d0": {"uarmL": [-30, 0, -14], "uarmR": [-30, 0, 14], "farmL": [-96, 0, -14], "farmR": [-96, 0, 14], "fingL": [-66, 0, 0], "fingR": [-66, 0, 0]},
	"d1": {"uarmL": [-152, 0, -12], "uarmR": [-24, 0, 14], "farmL": [-14, 0, 0], "farmR": [-100, 0, 20], "fingL": [-40, 0, 0], "fingR": [-66, 0, 0], "hips": [0, 14, 5], "chest": [0, -10, -8]},
	"d2": {"uarmL": [-24, 0, -14], "uarmR": [-152, 0, 12], "farmL": [-100, 0, -20], "farmR": [-14, 0, 0], "fingL": [-66, 0, 0], "fingR": [-40, 0, 0], "hips": [0, -14, -5], "chest": [0, 10, 8]},
	"d3": {"uarmL": [-6, 0, 38], "uarmR": [-6, 0, -38], "farmL": [-94, 0, 0], "farmR": [-94, 0, 0], "fingL": [-10, 0, 0], "fingR": [-10, 0, 0], "head": [0, 0, 12]},
	"d4": {"uarmL": [-6, 0, 38], "uarmR": [-6, 0, -38], "farmL": [86, 0, 0], "farmR": [-94, 0, 0], "fingL": [-10, 0, 0], "fingR": [-10, 0, 0], "head": [0, 24, -8], "chest": [0, 8, 0]},
	"d5": {"uarmL": [-158, 0, -16], "uarmR": [-158, 0, 16], "farmL": [-26, 0, 0], "farmR": [-26, 0, 0], "fingL": [-70, 0, 0], "fingR": [-70, 0, 0], "head": [-14, 0, 0]},
	"trip": {"uarmL": [-60, 0, 34], "uarmR": [-20, 0, -30], "farmL": [-20, 0, 0], "farmR": [-40, 0, 0], "spine": [18, 0, 12], "head": [10, 0, 10]},
	"smoke": {"uarmR": [-39, 0, 44], "farmR": [-108, 22, 58], "fingR": [-20, 0, 0], "head": [-3, 0, 0], "uarmL": [14, 0, -24], "farmL": [-44, 0, -18]},
	"cig": {"uarmR": [-10, 0, 27], "farmR": [-58, 0, 8], "fingR": [-26, 0, 0], "uarmL": [14, 0, -24], "farmL": [-44, 0, -18]},
	"pass": {"uarmR": [-62, 0, 4], "farmR": [-30, 0, 0], "fingR": [-26, 0, 0]},
	"eat": {"uarmR": [-45, 0, 40], "farmR": [-88, 12, 62], "fingR": [-50, 0, 0], "head": [6, 0, 0]},
}
const HEAD_TURN := 62.0
const IRIS := {"elif": Color(0.30, 0.36, 0.20), "mert": Color(0.33, 0.22, 0.12), "guzin": Color(0.24, 0.34, 0.22), "zeynep": Color(0.20, 0.32, 0.44), "sedat": Color(0.26, 0.30, 0.36), "w2": Color(0.24, 0.36, 0.20), "w5": Color(0.24, 0.38, 0.52)}

const LIPS := {"w1": Color(0.74, 0.20, 0.20), "w2": Color(0.76, 0.34, 0.30), "w3": Color(0.74, 0.30, 0.32), "w4": Color(0.66, 0.08, 0.14), "w5": Color(0.82, 0.30, 0.36), "w6": Color(0.72, 0.10, 0.14)}

var who := ""
var skel: Skeleton3D
var mats: Array[ShaderMaterial] = []
var eye: ShaderMaterial
var mouth: ShaderMaterial
var shadow: MeshInstance3D
var speed := 0.0 ## metres per second, drives the walk cycle
var vanish := 0.0: ## 0 = there, 1 = only the shoes are left
	set(v):
		vanish = v
		for m in mats:
			m.set_shader_parameter("vanish", v)
		if shadow:
			shadow.scale = Vector3.ONE * lerpf(1.0, 0.5, v)
var gaze: Node3D ## looks at this node
var gaze_at := Vector3.INF ## ... or at this point
var smile := 0.2
var mood := 0.0 ## eyebrows: -1 angry, +1 surprised
var seat := 0.46 ## height of the seat when sitting
var talk: Array = [] ## loudness of the line being spoken, 20 values a second
var talk_time := 0.0
var steps_loud := 0.0
var hand_r: BoneAttachment3D
var groove := 0.0 ## how much the body bounces to the music
var beat := 0.0 ## the music in beats, set by the dance
static var calm := false ## while somebody plays, the others may move a little less smoothly
var led := false ## the one the player walks
var _seen: VisibleOnScreenNotifier3D
var _wait := 0.0
var _frame := randi() % 6
var _lit_at := Vector3.INF
var _lit_vanish := 0.0
var _lit_yaw := 0.0
var _settle := 24
var in_lens := false: ## too close to the camera to be drawn
	set(v):
		if v != in_lens:
			in_lens = v
			for c: Node3D in get_children():
				c.visible = not v

var _bone := {}
var _rest := {}
var _pose := "idle"
var _cur := {}
var _target := {}
var _hip := 0.0
var _blend := 7.0
var _phase := 0.0
var _walk := 0.0
var _blink := 2.0
var _time := randf() * 10.0
var _light: Array = []
var _look := Vector2.ZERO
var _smile := 0.2
var _open := 0.0
var _mood := 0.0
var _leg := 0.8
var _thigh := 0.36
var _foot_l := false


static func create(name_: String) -> Actor:
	var a := Actor.new()
	a.who = name_
	a.name = name_
	return a


func _ready() -> void:
	var root: Node3D = (load("res://assets/models/%s.glb" % who) as PackedScene).instantiate()
	add_child(root)
	skel = root.find_children("*", "Skeleton3D", true, false)[0]
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.custom_aabb = AABB(Vector3(-1.2, -0.3, -1.2), Vector3(2.4, 2.9, 2.4))
		for i in m.mesh.get_surface_count():
			var kind := m.mesh.surface_get_material(i).resource_name
			var s := Look.material("actor" if kind == "body" or kind == "lens" else ("eye" if kind.begins_with("eye") else "mouth"))
			if kind == "lens":
				var g := StandardMaterial3D.new()
				g.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				g.albedo_color = Color(0.8, 0.92, 1.0, 0.10)
				m.set_surface_override_material(i, g)
				continue
			if kind.begins_with("eye"):
				eye = s
				if IRIS.has(who):
					s.set_shader_parameter("iris", IRIS[who])
			elif kind.begins_with("mouth"):
				mouth = s
				if who in ["cafer", "kantinci", "sedat"]:
					s.set_shader_parameter("wide", 0.42)
				elif LIPS.has(who):
					s.set_shader_parameter("lip", LIPS[who])
					s.set_shader_parameter("full", 0.055)
			mats.append(s)
			m.set_surface_override_material(i, s)
	for i in skel.get_bone_count():
		_bone[skel.get_bone_name(i)] = i
		_rest[skel.get_bone_name(i)] = skel.get_bone_rest(i)
		_cur[skel.get_bone_name(i)] = Vector3.ZERO
	_leg = _rest.hips.origin.y
	_thigh = absf(_rest.shinL.origin.y)
	hand_r = BoneAttachment3D.new()
	hand_r.bone_name = "handR"
	skel.add_child(hand_r)
	shadow = MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = Vector2(1.15, 1.15)
	shadow.mesh = q
	shadow.material_override = Look.material("blob", {"strength": 0.55})
	shadow.position.y = 0.012
	add_child(shadow)
	_seen = VisibleOnScreenNotifier3D.new()
	_seen.aabb = AABB(Vector3(-0.8, -0.1, -0.8), Vector3(1.6, 2.2, 1.6))
	add_child(_seen)
	pose("idle", 100.0)
	_animate(1.0)


## Changes the pose. A higher speed gets there sooner; 100 is at once.
func pose(p: String, speed_ := 7.0) -> void:
	_pose = p
	_blend = speed_
	_target = POSES.get(p, POSES.idle).duplicate()
	if not _target.has("thighL") and POSES.has(p):
		for k in ["uarmL", "uarmR", "farmL", "farmR", "fingL", "fingR"]:
			if not _target.has(k):
				_target[k] = POSES.idle[k]


## Arms of one pose on the legs of another, for example thinking while sitting.
func pose_mix(arms: String, legs: String, speed_ := 7.0) -> void:
	pose(arms, speed_)
	for k: String in POSES[legs]:
		if k.begins_with("thigh") or k.begins_with("shin") or k == "_hip" or not _target.has(k):
			_target[k] = POSES[legs][k]


func say(env: Array) -> void:
	talk = env
	talk_time = 0.0


func hush() -> void:
	talk = []


func face(point: Vector3) -> void:
	var d := point - global_position
	rotation.y = atan2(d.x, d.z)


## Where something held in the right hand sits.
func grip(out := 0.0) -> Vector3:
	return hand_r.global_transform * (_rest.handR.origin.normalized() * (0.095 + out))


func head_position() -> Vector3:
	return skel.global_transform * skel.get_bone_global_pose(_bone.head).origin + Vector3(0, 0.13, 0)


func relight(now := false) -> void:
	var l := Look.light_at(global_position)
	if _light.is_empty() or now:
		_light = l
	else:
		for i in 3:
			_light[i] = _light[i].lerp(l[i], 0.16)
		_light[3] = lerpf(_light[3], l[3], 0.12)
	Look.apply_light(mats, _light)
	var sunny := clampf((l[0].y - 0.8) / 1.0, 0.0, 1.0) if l[3] < 1.0 else 0.0
	var m: ShaderMaterial = shadow.material_override
	m.set_shader_parameter("strength", lerpf(0.55, 0.85, sunny) * lerpf(1.0, 0.8, vanish))
	var len_ := lerpf(1.0, 1.9 if vanish < 0.5 else 1.0, sunny)
	shadow.global_rotation = Vector3(0, atan2(-Look.SUN.x, -Look.SUN.z), 0)
	shadow.scale = Vector3(lerpf(1.0, 0.75, sunny), 1, len_) * lerpf(1.0, 0.45, vanish)
	shadow.global_position = Vector3(global_position.x, shadow.global_position.y, global_position.z) - Vector3(Look.SUN.x, 0, Look.SUN.z) * sunny * 0.5 * (1.0 - vanish)


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	# nobody sees it: no work. Far away: every second or third frame is enough.
	_wait += delta
	_frame += 1
	var cam := get_viewport().get_camera_3d()
	var far := cam.global_position.distance_to(global_position) if cam else 0.0
	var every := 1 if far < 6.0 else (2 if far < 12.0 else 3)
	if calm and not led:
		every = 1 if far < 3.0 else (2 if far < 8.0 else 4)
	if not _seen.is_on_screen() and _wait < 0.4:
		return
	if _frame % every != 0:
		return
	if _lit_at.distance_squared_to(global_position) > 0.0004 or _settle > 0 or _lit_vanish != vanish or _lit_yaw != rotation.y:
		_settle = 24 if _lit_at.distance_squared_to(global_position) > 0.0004 else _settle - 1
		_lit_at = global_position
		_lit_vanish = vanish
		_lit_yaw = rotation.y
		relight()
	_animate(_wait)
	_wait = 0.0


## Takes the pose and the light of its new place at once.
func settle() -> void:
	relight(true)
	_animate(1.0)
	_settle = 4


func _animate(dt: float) -> void:
	_time += dt
	var k := 1.0 - exp(-_blend * dt)
	var sitting: bool = _target.has("_hip")
	_walk = move_toward(_walk, 1.0 if speed > 0.15 else 0.0, dt * 6.0)
	var run := clampf((speed - 2.2) / 1.8, 0.0, 1.0)
	var stride := lerpf(0.72, 1.15, run) * (_leg / 0.8)
	_phase = fposmod(_phase + speed / stride * PI * dt, TAU)
	# loudness of the voice
	var loud := 0.0
	if not talk.is_empty():
		talk_time += dt
		var i := int(talk_time * 20.0)
		if i < talk.size():
			loud = float(talk[i])
		else:
			talk = []
	var add := {}
	# breathing and swaying
	var br := sin(_time * 1.7)
	add.chest = Vector3(br * 0.9, 0, sin(_time * 0.6) * 0.8)
	add.uarmL = Vector3(br * 0.8, 0, -br * 0.6)
	add.uarmR = Vector3(-br * 0.6, 0, br * 0.6)
	add.head = Vector3(sin(_time * 0.8) * 1.2, sin(_time * 0.47) * 2.0, 0)
	if loud > 0.0 or not talk.is_empty():
		var g := sin(_time * 3.1)
		var h := sin(_time * 2.3 + 1.0)
		add.head += Vector3(-loud * 5.0 + g * 2.0, h * 4.0, g * 2.5)
		if _pose in ["idle", "sit", "sit_bench", "shrug", "slouch"]:
			add.farmR = Vector3(-34 - 16 * g, 0, -10 * h) * 0.9
			add.uarmR += Vector3(-16 - 6 * h, 0, 0)
			add.farmL = Vector3(-14 + 10 * h, 0, 6 * g)
			add.handR = Vector3(0, 0, 14 * h)
	# walking and running
	if _walk > 0.0 and not sitting:
		var amp := lerpf(25.0, 40.0, run) * _walk
		for s: Array in [["L", 0.0, 1.0], ["R", PI, -1.0]]:
			var p: float = _phase + s[1]
			var sw := sin(p)
			var th := -sw * amp - run * 8.0 * _walk
			var kn := (maxf(0.0, cos(p)) * lerpf(46.0, 88.0, run) + lerpf(5.0, 16.0, run)) * _walk
			add["thigh" + s[0]] = Vector3(th, 0, 0)
			add["shin" + s[0]] = Vector3(kn, 0, 0)
			add["foot" + s[0]] = Vector3(clampf(-(th + kn) * 0.75 + maxf(0.0, -sin(p + 0.5)) * 16.0 * _walk, -30, 40), 0, 0)
			if _pose == "idle" or _pose == "back":
				add["uarm" + s[0]] = Vector3(sw * lerpf(22.0, 44.0, run) * _walk, 0, 0) if _pose == "idle" else Vector3.ZERO
				add["farm" + s[0]] = Vector3(-lerpf(6.0, 62.0, run) * _walk, 0, 0) if _pose == "idle" else Vector3.ZERO
		add.spine = Vector3(lerpf(2.0, 9.0, run) * _walk, 0, 0)
		add.chest = Vector3(0, sin(_phase) * 7.0 * _walk, 0)
		add.hips = Vector3(0, -sin(_phase) * 6.0 * _walk, cos(_phase) * 2.0 * _walk)
	# bouncing to the beat
	if groove > 0.0 and not sitting:
		var down := (0.5 + 0.5 * cos(beat * TAU)) * groove
		var side_ := sin(beat * PI) * groove
		for s: String in ["L", "R"]:
			add["thigh" + s] = Vector3(-24 * down, 0, (6 if s == "L" else -6) * groove)
			add["shin" + s] = Vector3(46 * down, 0, 0)
			add["foot" + s] = Vector3(-22 * down, 0, 0)
		add.hips = add.get("hips", Vector3.ZERO) + Vector3(0, side_ * 7.0, side_ * 5.0)
		add.spine = add.get("spine", Vector3.ZERO) + Vector3(5.0 * down, 0, -side_ * 7.0)
		add.head += Vector3(11.0 * down, 0, side_ * 5.0)
	# head and eyes follow what they look at
	var aim := Vector2.ZERO
	var at := gaze_at
	if gaze and is_instance_valid(gaze):
		at = gaze.head_position() if gaze is Actor else gaze.global_position
	if at != Vector3.INF:
		var l := global_transform.affine_inverse() * at - Vector3(0, _leg * 1.95 + _hip, 0)
		aim = Vector2(rad_to_deg(atan2(l.x, l.z)), -rad_to_deg(atan2(l.y, Vector2(l.x, l.z).length())))
		if absf(aim.x) > 115.0:
			aim = Vector2.ZERO
		aim = Vector2(clampf(aim.x, -HEAD_TURN, HEAD_TURN), clampf(aim.y, -35, 35))
	_look = _look.lerp(aim, 1.0 - exp(-6.0 * dt))
	add.neck = Vector3(_look.y * 0.3, _look.x * 0.35, 0)
	add.head += Vector3(_look.y * 0.45, _look.x * 0.5, 0)
	# blinking and eyebrows
	_blink -= dt
	if _blink < -0.13:
		_blink = randf_range(1.6, 4.8)
	var lid := 1.0 if _blink < 0.0 else 0.0
	_mood = lerpf(_mood, mood, 1.0 - exp(-9.0 * dt))
	var lids := lerpf(clampf(-_mood * 10.0 + _look.y * 0.3, -14.0, 24.0), 56.0, lid)
	add.lidL = Vector3(lids, 0, 0)
	add.lidR = add.lidL
	for b: String in _bone:
		var t: Vector3 = Vector3.ZERO
		if _target.has(b):
			var q: Array = _target[b]
			t = Vector3(q[0], q[1], q[2])
		_cur[b] = (_cur[b] as Vector3).lerp(t, k)
		var e: Vector3 = _cur[b] + add.get(b, Vector3.ZERO)
		skel.set_bone_pose_rotation(_bone[b], Quaternion.from_euler(e * (PI / 180.0)))
	for s: String in ["L", "R"]:
		var side := 1.0 if s == "L" else -1.0
		var r: Transform3D = _rest["brow" + s]
		skel.set_bone_pose_position(_bone["brow" + s], r.origin + Vector3(0, _mood * 0.011 + loud * 0.003, 0))
		skel.set_bone_pose_rotation(_bone["brow" + s], Quaternion(Vector3(0, 0, 1), side * minf(_mood, 0.0) * 0.35))
	# hips: on the seat, or as low as the standing leg needs
	var want := 0.0
	if sitting:
		want = seat + 0.095 - _leg
	elif _walk > 0.0 or groove > 0.0:
		var low := 0.0
		for s: String in ["L", "R"]:
			var a := deg_to_rad((add["thigh" + s] as Vector3).x)
			var b := a + deg_to_rad((add["shin" + s] as Vector3).x)
			low = maxf(low, _thigh * cos(a) + (_leg - _thigh - 0.09) * cos(b))
		want = low - (_leg - 0.09)
	_hip = lerpf(_hip, want, 1.0 if (_walk > 0.0 or groove > 0.0) and not sitting else k)
	skel.set_bone_pose_position(_bone.hips, _rest.hips.origin + Vector3(0, _hip, 0))
	# mouth and eyes
	_open = lerpf(_open, clampf(loud * 0.95, 0.0, 1.0), 1.0 - exp(-24.0 * dt))
	_smile = lerpf(_smile, smile, 1.0 - exp(-8.0 * dt))
	if mouth:
		mouth.set_shader_parameter("open", _open)
		mouth.set_shader_parameter("smile", _smile)
	if eye:
		eye.set_shader_parameter("look", Vector2(clampf(_look.x * 0.0022 + sin(_time * 0.9) * 0.008, -0.12, 0.12), clampf(_look.y * 0.002, -0.07, 0.07)))
	# footsteps
	var left := sin(_phase) > 0.0
	if left != _foot_l:
		_foot_l = left
		if _walk > 0.6 and steps_loud > 0.0:
			Sound.step(self, vanish > 0.5, steps_loud)
