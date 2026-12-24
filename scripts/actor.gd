class_name Actor
extends Node3D
## A person. Recorded movements (Motion) are the base of everything; poses, looks, speech and small habits are laid over
## them, and every joint follows its pose like a damped spring, so nothing starts or stops at once.
## The model faces +Z. Every bone's rest rotation is zero, so a pose is a list of Euler angles in degrees.

const POSES := {
	"idle": {},
	"pockets": {"shldL": [0, 0, 5], "shldR": [0, 0, -5], "uarmL": [16, 0, -20], "uarmR": [16, 0, 20], "farmL": [-40, 0, -22], "farmR": [-40, 0, 22], "handL": [16, 0, 0], "handR": [16, 0, 0], "fingL": [-26, 0, 0], "fingR": [-26, 0, 0], "spine": [2, 0, 1.5], "chest": [4, 0, 0], "neck": [5, 0, 0]},
	"scratch": {"uarmR": [-70, 0, 44], "farmR": [-138, 0, 30], "fingR": [-46, 0, 0], "head": [7, -6, 7]},
	"fix_glasses": {"uarmR": [-48, 0, 26], "farmR": [-124, 0, 32], "fingR": [-30, 0, 0], "head": [5, 0, 0]},
	"hair": {"uarmR": [-96, 0, 40], "farmR": [-124, 0, 34], "fingR": [-34, 0, 0], "head": [6, 8, -9]},
	"thumbs_up": {"uarmR": [-40, 0, 16], "farmR": [-76, 0, 6], "fingR": [-92, 0, 0], "thumbR": [0, 0, -40], "head": [2, 0, 6]},
	"palms": {"uarmL": [-26, 0, -8], "uarmR": [-26, 0, 8], "farmL": [-62, -58, 0], "farmR": [-62, 58, 0], "shldL": [0, 0, 9], "shldR": [0, 0, -9], "head": [-3, 0, 7], "fingL": [-10, 0, 0], "fingR": [-10, 0, 0]},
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
	"slouch": {"spine": [3.1, 0.0, 1.5], "chest": [2.7, 0.0, 0.0], "neck": [2.7, 0.0, 0.0], "head": [-1.8, 0.0, 4.5], "uarmL": [16, 0, -24], "uarmR": [16, 0, 24], "farmL": [-46, 0, -18], "farmR": [-46, 0, 18], "fingL": [-40, 0, 0], "fingR": [-40, 0, 0]},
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
const IRIS := {"hazal": Color(0.30, 0.36, 0.20), "recep": Color(0.33, 0.22, 0.12), "guzin": Color(0.24, 0.34, 0.22), "sedat": Color(0.26, 0.30, 0.36), "w2": Color(0.24, 0.36, 0.20), "w5": Color(0.24, 0.38, 0.52)}

## How each of them stands and walks when nothing else is asked, and what their hands do out of habit.
const WAYS := {
	"onur": {"idle": "pockets", "habits": ["hair", "scratch"]},
	"omer": {"habits": ["fix_glasses", "scratch"]},
	"emre": {"habits": ["hair", "scratch"]},
	"cafer": {"idle": "back", "walk": "walk_formal"},
	"guzin": {"walk": "walk_formal"}, "sedat": {"walk": "walk_formal", "habits": ["scratch"]},
	"w1": {"walk": "walk_formal"}, "w2": {"walk": "walk_formal"}, "w3": {"walk": "walk_formal"}, "w4": {"walk": "walk_formal"}, "w5": {"walk": "walk_formal"}, "w6": {"walk": "walk_formal"},
}
const CLIPS := {"folded": "fold", "eyeroll": "fold"} ## poses that have a movement of their own
## How quickly a joint follows (1 = like the spine) : the hand comes after the arm, the arm after the back.
const LAG := {"shldL": 1.1, "shldR": 1.1, "uarmL": 1.0, "uarmR": 1.0, "farmL": 0.86, "farmR": 0.86, "handL": 0.72, "handR": 0.72, "fingL": 0.8, "fingR": 0.8, "head": 0.9}
## Hands that touch something: where the grip of the hand goes, seen from the head or from the hips, for the right hand.
const REACH := {
	"drink": {"R": ["head", Vector3(-0.012, 0.024, 0.160)]}, "smoke": {"R": ["head", Vector3(-0.022, 0.012, 0.130)]}, "eat": {"R": ["head", Vector3(-0.012, 0.004, 0.165)]},
	"think": {"R": ["head", Vector3(-0.020, -0.034, 0.110)]}, "facepalm": {"R": ["head", Vector3(-0.030, 0.135, 0.125)]}, "fix_glasses": {"R": ["head", Vector3(-0.030, 0.072, 0.128)]},
	"scratch": {"R": ["head", Vector3(-0.085, 0.150, -0.045)]}, "hair": {"R": ["head", Vector3(-0.060, 0.190, 0.070)]}, "sit_bored": {"R": ["head", Vector3(-0.058, 0.010, 0.082)], "L": ["hips", Vector3(0.150, 0.240, 0.410)]},
	"shock": {"R": ["head", Vector3(-0.108, 0.150, 0.030)], "L": ["head", Vector3(0.108, 0.150, 0.030)]},
	"sit_bench": {"R": ["hips", Vector3(-0.130, 0.110, 0.300)], "L": ["hips", Vector3(0.130, 0.110, 0.300)]},
	"pockets": {"R": ["hips", Vector3(-0.140, -0.085, 0.050)], "L": ["hips", Vector3(0.140, -0.085, 0.050)]},
}
const LOWER := Vector3(0, -0.054, -0.006) ## a realistic face sits lower on its neck joint than a drawn one
const SHUT := -3.4 ## degrees the jaw turns to close the sculpted mouth
## The realistic people: what they wear, and the colour of the hair.
const REAL := { ## written by art/real.py -- list
	"onur": {"brow": "eyebrow010", "hair": "3A2B22", "cut": "cut_short01", "suit": "male_casualsuit03", "shoes": "shoes05", "shoe": "A81C18"},
	"omer": {"brow": "eyebrow006", "hair": "3E2F26", "cut": "cut_short02", "suit": "male_casualsuit03", "shoes": "shoes02"},
	"emre": {"brow": "eyebrow001", "hair": "2C221C", "cut": "cut_short02", "suit": "male_casualsuit05", "shoes": "shoes03"},
	"cafer": {"brow": "eyebrow005", "hair": "D8D5CE", "suit": "toigo_male_suit_3", "shoes": "shoes04", "shoe": "3A2418", "vest": "2A2622"},
	"sedat": {"brow": "eyebrow010", "hair": "3A3633", "cut": "cut_short01", "suit": "male_casualsuit05", "shoes": "shoes04", "shoe": "3A2A1E"},
	"kantinci": {"brow": "eyebrow001", "hair": "241E1B", "suit": "male_casualsuit03", "shoes": "shoes04", "shoe": "2A2624"},
	"guzin": {"brow": "eyebrow006", "hair": "4A3228", "suit": "toigo_female_double-breasted_suit", "shoes": "shoes04", "shoe": "4A2028"},
	"hazal": {"brow": "eyebrow011", "hair": "4A3428", "cut": "cut_long01", "suit": "male_casualsuit05", "shoes": "shoes04", "shoe": "26262A"},
	"recep": {"brow": "eyebrow002", "hair": "4E3B2B", "cut": "cut_short01", "suit": "male_casualsuit03", "shoes": "shoes06", "vest": "465067"},
	"burak": {"brow": "eyebrow001", "hair": "1C1613", "cut": "cut_short04", "suit": "male_casualsuit03", "shoes": "shoes05", "shoe": "2F6A44", "vest": "465067"},
	"kiz": {"brow": "eyebrow004", "hair": "2A1E19", "cut": "cut_ponytail01", "suit": "male_casualsuit03", "shoes": "shoes04", "shoe": "3A3A42", "vest": "465067"},
	"oglan": {"brow": "eyebrow002", "hair": "6E5A42", "cut": "cut_short02", "suit": "male_casualsuit05", "shoes": "shoes04", "shoe": "2A2A30"},
	"w1": {"brow": "eyebrow011", "hair": "2E201A", "cut": "cut_long01", "suit": "male_casualsuit02", "shoes": "toigo_ballet_flats", "shoe": "C9A24C"},
	"w2": {"brow": "eyebrow006", "hair": "6A3E2A", "cut": "cut_toigo_curled_under_bob", "suit": "male_casualsuit05", "shoes": "toigo_ballet_flats", "shoe": "22284A"},
	"w3": {"brow": "eyebrow011", "hair": "2A1A14", "suit": "male_casualsuit05", "shoes": "toigo_ballet_flats", "shoe": "7C2B49"},
	"w4": {"brow": "eyebrow011", "hair": "221814", "cut": "cut_rehmanpolanski_hair_bun_brown", "suit": "male_casualsuit02", "shoes": "toigo_ballet_flats", "shoe": "1E1A1C"},
	"w5": {"brow": "eyebrow006", "hair": "9A8058", "cut": "cut_toigo_blunt_bob", "suit": "male_casualsuit02", "shoes": "toigo_ballet_flats", "shoe": "C9CCD6"},
	"w6": {"brow": "eyebrow006", "hair": "3E2C22", "cut": "cut_ponytail01", "suit": "toigo_female_suit_2", "shoes": "toigo_ballet_flats", "shoe": "2A1C1A"},
}
static var cartoon := false ## the drawn people of 2006, for comparison
var real := false

var who := ""
var skel: Skeleton3D
var mats: Array[ShaderMaterial] = []
var eye: ShaderMaterial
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
var snug := 0.0 ## 1 when a wall touches the shoulder
var seat := 0.46 ## height of the seat when sitting
var talk: Array = [] ## loudness of the line being spoken, 20 values a second
var talk_time := 0.0
var words := "" ## what is being said, for the shape of the lips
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
var _vel := {}
var _use := {} ## 0 = the recorded movement, 1 = the pose
var _target := {}
var _hip := 0.0
var _hip_vel := 0.0
var _blend := 7.0
var _phase := randf()
var _walk := 0.0
var _blink := 2.0
var _time := randf() * 10.0
var _light: Array = []
var _look := Vector2.ZERO
var _look_vel := Vector2.ZERO
var _eyes := Vector2.ZERO
var _dart := Vector2.ZERO
var _dart_in := 1.0
var _smile := 0.2
var _open := 0.0
var _round := 0.0
var _mood := 0.0
var _lift := 0.0
var _leg := 0.8
var _eye_h := 1.52
var _thigh := 0.36
var _foot_l := false
var _root: Node3D
var _yaw := 0.0
var _yaw_vel := 0.0
var _turn := 0.0
var _speak := 0.0
var _clip := "idle"
var _clip_was := "idle"
var _clip_mix := 1.0
var _one := "" ## a movement that is played once
var _one_t := 0.0
var _one_w := 0.0
var _one_arms := false
var _habit := ""
var _habit_t := 6.0
var _habit_w := 0.0
var _voiced := 0.0
var _voiced_all := 1.0
var _ids: Array[int] = []
var _bench := false ## sits on a bench without a table: free hands lie on the knees
var _hold := {"L": 0.0, "R": 0.0}
var _hold_at := {"L": [], "R": []}


static func create(name_: String) -> Actor:
	var a := Actor.new()
	a.who = name_
	a.name = name_
	return a


func _ready() -> void:
	real = not cartoon and ResourceLoader.exists("res://assets/models/real/%s.glb" % who)
	var root: Node3D = (load("res://assets/models/%s%s.glb" % ["real/" if real else "", who]) as PackedScene).instantiate()
	add_child(root)
	_root = root
	Motion.ready()
	skel = root.find_children("*", "Skeleton3D", true, false)[0]
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.custom_aabb = AABB(Vector3(-1.2, -0.3, -1.2), Vector3(2.4, 2.9, 2.4))
		for i in m.mesh.get_surface_count():
			var kind := m.mesh.surface_get_material(i).resource_name
			if real:
				_dress(m, i, kind)
				continue
			var s := Look.material("eye" if kind.begins_with("eye") else "actor")
			if kind == "lens":
				var g := StandardMaterial3D.new()
				g.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				g.albedo_color = Color(0.8, 0.92, 1.0, 0.07)
				m.set_surface_override_material(i, g)
				continue
			if kind.begins_with("eye"):
				eye = s
				if IRIS.has(who):
					s.set_shader_parameter("iris", IRIS[who])
			else:
				s.set_shader_parameter("fine", 1.0)
				s.set_shader_parameter("detail", Look.texture("detail"))
				s.set_shader_parameter("fair", Look.texture("fair"))
			mats.append(s)
			m.set_surface_override_material(i, s)
	for i in skel.get_bone_count():
		_bone[skel.get_bone_name(i)] = i
		_rest[skel.get_bone_name(i)] = skel.get_bone_rest(i)
		_cur[skel.get_bone_name(i)] = Vector3.ZERO
		_vel[skel.get_bone_name(i)] = Vector3.ZERO
		_use[skel.get_bone_name(i)] = 0.0
	for b: String in Motion.bones:
		_ids.append(_bone.get(b, -1))
	_leg = _rest.hips.origin.y
	_eye_h = skel.get_bone_global_rest(_bone.lidL).origin.y if real else _leg * 1.90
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


## Gives a part of a realistic person its material.
func _dress(m: MeshInstance3D, i: int, kind: String) -> void:
	var s := cloth_of(who, kind)
	if kind == "eyes":
		eye = s
	mats.append(s)
	m.set_surface_override_material(i, s)


static func cloth_of(who: String, kind: String) -> ShaderMaterial:
	var r: Dictionary = REAL[who]
	var at := func(n: String) -> Texture2D: return Look.texture("real/" + n)
	var s: ShaderMaterial
	if kind == "eyes":
		s = Look.material("real_eye")
	elif kind == "hair":
		s = Look.material("strands", {"tex": at.call("hair"), "cut_tex": at.call(r.cut) if r.has("cut") else null})
	elif kind == "lash":
		s = Look.material("lash", {"tex": at.call("eyelashes01"), "brow_tex": at.call(r.brow)})
	else:
		var c := Color(r.hair as String).srgb_to_linear()
		s = Look.material("real", {"tex": at.call(who + "_skin"), "folds": at.call(r.suit + "_n"), "shoe_tex": at.call(r.shoes), "teeth_tex": at.call("teeth"), "detail": Look.texture("detail"), "fair": Look.texture("fair"), "hair_color": Vector3(c.r, c.g, c.b)})
		for k: Array in [["shoe", "tint"], ["vest", "vest"]]:
			if r.has(k[0]):
				var t := Color(r[k[0]] as String).srgb_to_linear()
				s.set_shader_parameter(k[1], Vector3(t.r, t.g, t.b))
	return s


## Changes the pose. A higher speed gets there sooner; 100 is at once.
func pose(p: String, speed_ := 7.0) -> void:
	_pose = p
	_blend = speed_
	_habit = ""
	_bench = p == "sit_bench"
	var own: String = WAYS.get(who, {}).get("idle", "idle")
	_target = (POSES.get(p if p != "idle" else own, {}) as Dictionary).duplicate()
	if CLIPS.has(p):
		for k in ["uarmL", "uarmR", "farmL", "farmR"]:
			_target.erase(k)


## Arms of one pose on the legs of another, for example thinking while sitting.
func pose_mix(arms: String, legs: String, speed_ := 7.0) -> void:
	pose(arms, speed_)
	_bench = legs == "sit_bench" and arms in ["eat", "point_up", "facepalm", "think"]
	_target = (POSES.get(arms, {}) as Dictionary).duplicate()
	for k: String in POSES[legs]:
		if k.begins_with("thigh") or k.begins_with("shin") or k == "_hip" or not _target.has(k):
			_target[k] = POSES[legs][k]


## Plays a recorded movement once, over whatever they are doing. arms_only leaves the legs and the back alone.
func act(clip: String, arms_only := false) -> void:
	_one = clip
	_one_t = 0.0
	_one_arms = arms_only


func say(env: Array, text := "") -> void:
	talk = env
	talk_time = 0.0
	words = text.to_lower()
	_voiced = 0.0
	_voiced_all = 0.001
	for e: float in env:
		_voiced_all += minf(e, 0.5)
	_habit = ""


func hush() -> void:
	talk = []


func face(point: Vector3) -> void:
	var d := point - global_position
	rotation.y = atan2(d.x, d.z)


## Where something held in the right hand sits.
func grip(out := 0.0) -> Vector3:
	return hand_r.global_transform * (_rest.handR.origin.normalized() * (0.095 + out))


func head_position() -> Vector3:
	return skel.global_transform * skel.get_bone_global_pose(_bone.head).origin + Vector3(0, 0.12, 0)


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
	_yaw = rotation.y
	_yaw_vel = 0.0
	_animate(1.0)
	_settle = 4


const ARMS := [5, 6, 7, 8, 9, 10, 11, 16, 17, 18, 19, 20, 21, 22]
const LEGS := [12, 13, 14, 15, 23, 24, 25, 26]
const UPPER := [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 16, 17, 18, 19, 20, 21, 22]
const ALL := [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26]
const RAD := PI / 180.0
var _out: Array[Quaternion] = []
var _hips := Vector3.ZERO


## Lays a recorded movement over what is there.
func _lay(clip: String, t: float, w: float, which: Array) -> void:
	if w <= 0.001:
		return
	var m := Motion.at(clip, t)
	var a: Array[Quaternion] = m[0]
	var b: Array[Quaternion] = m[1]
	var f: float = m[2]
	if w >= 0.999:
		for i: int in which:
			_out[i] = a[i].slerp(b[i], f)
	else:
		for i: int in which:
			_out[i] = _out[i].slerp(a[i].slerp(b[i], f), w)
	if which.size() > 20:
		_hips = _hips.lerp(m[3], w)


func _spring(b: String, to: Vector3, dt: float) -> void:
	var x: Vector3 = _cur[b]
	var v: Vector3 = _vel[b]
	if v == Vector3.ZERO and x == to:
		return
	var o: float = minf(_blend, 16.0) * 1.5 * float(LAG.get(b, 1.0))
	var n := ceili(dt * o / 0.5)
	var h := dt / n
	for i in n:
		v += ((to - x) * o * o - v * 1.5 * o) * h
		x += v * h
	_cur[b] = x
	_vel[b] = v


func _animate(dt: float) -> void:
	var snap := dt >= 1.0 or _blend >= 99.0
	dt = minf(dt, 0.12)
	_time += dt
	var k := 1.0 - exp(-_blend * dt)
	if snap:
		k = 1.0
	if _out.is_empty():
		_out.resize(Motion.bones.size())
		_out.fill(Quaternion.IDENTITY)
	var sitting: bool = _target.has("_hip")
	# the body turns after the feet have decided where to go
	var off := wrapf(rotation.y - _yaw, -PI, PI)
	if snap:
		_yaw = rotation.y
		_yaw_vel = 0.0
	else:
		var o := 15.0 if speed > 0.15 or led else 7.5
		var n := ceili(dt * o / 0.5)
		for i in n:
			_yaw_vel += (off * o * o - _yaw_vel * 1.8 * o) * dt / n
			_yaw += _yaw_vel * dt / n
			off = wrapf(rotation.y - _yaw, -PI, PI)
	_root.rotation.y = -off
	_turn = lerpf(_turn, clampf(absf(_yaw_vel) * 0.45 - 0.2, 0.0, 0.8) if not sitting else 0.0, 1.0 - exp(-12.0 * dt))
	_walk = move_toward(_walk, 1.0 if speed > 0.15 else 0.0, dt * 4.5)
	var run := smoothstep(2.2, 3.4, speed)
	# the voice
	var loud := 0.0
	if not talk.is_empty():
		talk_time += dt
		var i := int(talk_time * 20.0)
		if i < talk.size():
			loud = float(talk[i])
			_voiced += minf(loud, 0.5) * dt * 20.0
		else:
			talk = []
	_speak = move_toward(_speak, 0.0 if talk.is_empty() else 1.0, dt * (1.8 if talk.is_empty() else 3.2))
	var sp := smoothstep(0.0, 1.0, _speak)
	# ---- recorded movements
	var ways: Dictionary = WAYS.get(who, {})
	var stand: String = CLIPS.get(_pose, "idle") if not sitting else "sit"
	if stand != _clip:
		_clip_was = _clip
		_clip = stand
		_clip_mix = 0.0
	_clip_mix = 1.0 if snap else minf(1.0, _clip_mix + dt * 3.2)
	_hips = Vector3.ZERO
	var tt := _time * 0.92
	if _clip_mix < 1.0:
		_lay(_clip_was, tt, 1.0, ALL)
	_lay(_clip, tt, smoothstep(0.0, 1.0, _clip_mix), ALL)
	if not sitting and sp > 0.0 and _clip == "idle":
		_lay("talk", tt, sp * 0.95, UPPER)
	if not sitting: # the recording stands like a hero of a film, they stand like people in a corridor
		var close := 0.72 if who in ["guzin", "hazal", "w1", "w2", "w3", "w4", "w5", "w6"] else 0.58
		for i: int in LEGS:
			_out[i] = _out[i].slerp(Quaternion.IDENTITY, close)
		for i: int in [9, 10, 20, 21]:
			_out[i] = _out[i].slerp(Quaternion.IDENTITY, 0.55)
		_out[6] = Quaternion(Vector3(0, 0, 1), -0.10) * _out[6]
		_out[17] = Quaternion(Vector3(0, 0, 1), 0.10) * _out[17]
	var step := maxf(_walk, _turn)
	if step > 0.0 and not sitting:
		var gait: String = ways.get("walk", "walk")
		var v: float = Motion.clips[gait].v * _leg
		var amp := clampf(sqrt(maxf(speed, 0.5) / v), 0.8, 1.22)
		var pace: float = lerpf(speed / (v * amp) / Motion.length(gait), speed / (3.9 * _leg) / Motion.length("jog"), run)
		_phase = fposmod(_phase + maxf(pace, _turn * 0.9) * dt, 1.0)
		_lay(gait, _phase * Motion.length(gait), smoothstep(0.0, 1.0, step), ALL)
		if amp != 1.0:
			var a2 := lerpf(1.0, amp, _walk * (1.0 - run))
			for i: int in [12, 13, 23, 24]:
				_out[i] = Quaternion.IDENTITY.slerp(_out[i], a2) if a2 <= 1.0 else _out[i] * Quaternion.IDENTITY.slerp(_out[i], a2 - 1.0)
		_lay("jog", _phase * Motion.length("jog"), run * _walk, ALL)
	if snug > 0.0 and step > 0.0 and not sitting: # no swinging arms beside a wall
		_lay("idle", tt, snug * 0.85, ARMS)
		_out[6] = Quaternion(Vector3(0, 0, 1), -0.24 * snug) * _out[6]
		_out[17] = Quaternion(Vector3(0, 0, 1), 0.24 * snug) * _out[17]
	if groove > 0.0 and not sitting:
		_lay("dance", beat * 0.5 * Motion.length("dance"), groove, ALL)
	if _one != "":
		_one_t += dt
		var left := Motion.length(_one) - _one_t
		_one_w = minf(minf(_one_t * 5.0, 1.0), clampf(left * 4.0, 0.0, 1.0))
		_lay(_one, _one_t, smoothstep(0.0, 1.0, _one_w), (UPPER if _one_arms or sitting else ALL))
		if left <= 0.0:
			_one = ""
			_one_w = 0.0
	# ---- small habits
	_habit_t -= dt
	if _habit_t < 0.0:
		if _habit != "" or not ways.has("habits"):
			_habit = ""
			_habit_t = randf_range(5.0, 13.0)
		elif _pose in ["idle", "sit"] and talk.is_empty() and speed == 0.0 and not calm and groove == 0.0:
			_habit = (ways.habits as Array).pick_random()
			_habit_t = randf_range(1.1, 1.9)
		else:
			_habit_t = 2.0
	var habit: Dictionary = POSES[_habit] if _habit != "" and talk.is_empty() and speed == 0.0 else {}
	# ---- what lives in a pose that is held: the breath and the hands of the recording
	var live := "sit_talk" if sitting and sp > 0.0 else ("sit" if sitting else ("talk" if sp > 0.5 else "idle"))
	var lm := Motion.at(live, tt)
	var l0: Array = Motion.clips[live].q[0]
	var lw := (lerpf(0.8, 1.0, sp) if sitting else lerpf(0.9, 0.30, sp)) if _pose != "attention" else 0.3
	var add := {}
	var g := sin(_time * 3.1)
	var h2 := sin(_time * 2.3 + 1.0)
	_lift = lerpf(_lift, loud, 1.0 - exp(-9.0 * dt))
	add.head = Vector3((0.35 - _lift) * 7.0 * sp + g * 1.6 * sp, h2 * 4.5 * sp + sin(_time * 0.47) * 1.2, g * 2.4 * sp)
	add.chest = Vector3(sin(_time * 1.7) * 0.5, 0, 0)
	# ---- head and eyes follow what they look at
	var aim := Vector2.ZERO
	var at := gaze_at
	if gaze and is_instance_valid(gaze):
		at = gaze.head_position() if gaze is Actor else gaze.global_position
	if at != Vector3.INF:
		var l := _root.global_transform.affine_inverse() * at - Vector3(0, _eye_h + _hip, 0)
		aim = Vector2(rad_to_deg(atan2(l.x, l.z)), -rad_to_deg(atan2(l.y, Vector2(l.x, l.z).length())))
		if absf(aim.x) > 115.0:
			aim = Vector2.ZERO
		aim = Vector2(clampf(aim.x, -HEAD_TURN - 12.0, HEAD_TURN + 12.0), clampf(aim.y, -35, 35))
	_dart_in -= dt
	if _dart_in < 0.0:
		_dart_in = randf_range(0.35, 2.4)
		var wide := 2.6 if at != Vector3.INF else 11.0
		_dart = Vector2(randf_range(-wide, wide), randf_range(-wide, wide) * 0.5)
		if randf() < 0.3:
			_blink = minf(_blink, 0.05)
	if snap:
		_look = aim * 0.86
		_look_vel = Vector2.ZERO
	else:
		var n2 := ceili(dt * 14.0)
		for i in n2:
			_look_vel += ((aim * 0.86 + _dart * 0.25 - _look) * 49.0 - _look_vel * 12.0) * dt / n2
			_look += _look_vel * dt / n2
	_look = _look.clamp(Vector2(-HEAD_TURN, -34), Vector2(HEAD_TURN, 34))
	if (aim - _look).length() > 30.0 and _blink > 0.4:
		_blink = 0.02
	_eyes = _eyes.lerp((aim + _dart - _look).clamp(Vector2(-24, -13), Vector2(24, 13)), 1.0 - exp(-26.0 * dt))
	add.chest += Vector3(0, _look.x * 0.12, 0)
	add.neck = Vector3(_look.y * 0.35, _look.x * 0.38, 0)
	if real: # the recordings carry the head in front of the chest; on a real neck that looks like a hunch
		add.neck.x -= 9.0
		add.head.x -= 1.0
		add.chest.x -= 3.0 if not sitting else 0.0
	add.head += Vector3(_look.y * 0.65 - 9.0 * _walk, _look.x * 0.50, -_look.x * 0.05) # the recording looks at the floor when it walks
	# ---- put it together
	for i in _ids.size():
		var id := _ids[i]
		if id < 0:
			continue
		var b: String = Motion.bones[i]
		var tb := b
		var fing := 0.0
		if i in [9, 10, 20, 21]:
			tb = "fingL" if i < 12 else "fingR"
			fing = 1.0 if i < 12 else -1.0
		var from: Dictionary = habit if habit.has(tb) else _target
		var has: bool = from.has(tb)
		if tb == b or i == 10 or i == 21:
			var to := Vector3.ZERO
			if has:
				var q: Array = from[tb]
				to = Vector3(q[0], q[1], q[2])
			if tb == b:
				if snap:
					_cur[b] = to
					_vel[b] = Vector3.ZERO
				elif has or i <= 5 or i == 16:
					_spring(b, to, dt)
		var e: Vector3 = _cur[tb]
		if fing != 0.0: # fingers bend across the palm
			e = Vector3(0, 0, e.x * fing * (0.85 if tb == b else 1.05))
		var q2 := _out[i]
		if i <= 5 or i == 16: # the back, the neck and the shoulders lean on top of the recording
			if sitting:
				q2 = Quaternion.IDENTITY.slerp((l0[i] as Quaternion).inverse() * (lm[0][i] as Quaternion).slerp(lm[1][i], lm[2]), lw)
			q2 = q2 * Quaternion.from_euler((e + add.get(b, Vector3.ZERO)) * RAD)
		else:
			var u: float = _use[b]
			u = lerpf(u, 1.0 if has else 0.0, k)
			if absf(u - (1.0 if has else 0.0)) < 0.004:
				u = 1.0 if has else 0.0
			if u > 0.0 and _use[b] == 0.0 and not snap: # start from where the recording has the arm now
				_cur[b] = q2.get_euler() * (180.0 / PI) if fing == 0.0 else _cur[b]
			_use[b] = u
			if u > 0.0:
				var live_q := Quaternion.IDENTITY
				if i < 12 or (i > 16 and i < 23):
					live_q = Quaternion.IDENTITY.slerp((l0[i] as Quaternion).inverse() * (lm[0][i] as Quaternion).slerp(lm[1][i], lm[2]), lw)
				var w := u * (1.0 - _one_w)
				q2 = q2.slerp(Quaternion.from_euler(e * RAD) * live_q, w)
		_out[i] = q2
		skel.set_bone_pose_rotation(id, q2)
	_hands(habit, k if not snap else 1.0, sp)
	# ---- the hips: on the seat, or so high that the lower foot stands on the ground
	var low := [0.0, 0.0]
	for s in 2:
		var i := 12 + s * 11
		var side := "L" if s == 0 else "R"
		var qt := _out[0] * _out[i]
		var qs := qt * _out[i + 1]
		var qf := qs * _out[i + 2]
		var ankle: Vector3 = _out[0] * _rest["thigh" + side].origin + qt * _rest["shin" + side].origin + qs * _rest["foot" + side].origin
		low[s] = minf((ankle + qf * Vector3(0, -0.085, -0.06)).y, (ankle + qf * Vector3(0, -0.075, 0.09)).y)
	var want: float = -minf(low[0], low[1]) - _leg
	if run > 0.0:
		want = lerpf(want, maxf(want, _hips.y * _leg + 0.03), run * _walk)
	if sitting:
		want = seat + 0.095 - _leg
		_hip = lerpf(_hip, want, k)
	else:
		_hip = want if step > 0.1 or groove > 0.0 or snap else lerpf(_hip, want, 1.0 - exp(-14.0 * dt))
	var side_ := Vector3(_hips.x, 0, _hips.z) * _leg * (0.0 if sitting else 1.0)
	skel.set_bone_pose_position(_bone.hips, _rest.hips.origin + Vector3(side_.x, _hip, side_.z))
	_face(dt, loud, aim)
	# footsteps
	var left_: bool = low[0] < low[1]
	if left_ != _foot_l:
		_foot_l = left_
		if _walk > 0.6 and steps_loud > 0.0:
			Sound.step(self, vanish > 0.5, steps_loud)


## Brings a hand to the place that a pose wants to touch.
func _hands(habit: Dictionary, k: float, sp: float) -> void:
	var own: String = _pose if _pose != "idle" else WAYS.get(who, {}).get("idle", "idle")
	var plan: Dictionary = REACH.get(_habit if not habit.is_empty() else own, {})
	if _bench and plan.size() < 2: # the hand with nothing to do lies on the knee
		plan = {"L": REACH.sit_bench.L}.merged(plan, true) if own != "sit_bench" else REACH.sit_bench
	if plan.is_empty() and _hold.L == 0.0 and _hold.R == 0.0:
		return
	var q_back := _out[0] * _out[1]
	var q_chest := q_back * _out[2]
	var p_chest: Vector3 = _out[0] * _rest.spine.origin + q_back * _rest.chest.origin
	var q_neck := q_chest * _out[3]
	var p_head: Vector3 = p_chest + q_chest * _rest.neck.origin + q_neck * _rest.head.origin
	var q_head := q_neck * _out[4]
	for s: String in ["L", "R"]:
		var there := plan.has(s) and not (own == "pockets" and s == "R" and sp > 0.0 and habit.is_empty())
		_hold[s] = move_toward(_hold[s], 1.0 if there else 0.0, maxf(k * 0.55, 0.01)) if k < 1.0 else (1.0 if there else 0.0)
		if there:
			_hold_at[s] = plan[s]
		var w := smoothstep(0.0, 1.0, _hold[s]) * (1.0 - _one_w)
		if w <= 0.0:
			continue
		var i := 5 if s == "L" else 16
		var g := q_chest * _out[i]
		var from: Vector3 = p_chest + q_chest * _rest["shld" + s].origin + g * _rest["uarm" + s].origin
		var on_head: bool = _hold_at[s][0] == "head"
		var to: Vector3 = (p_head + q_head * (_hold_at[s][1] + (LOWER if real else Vector3.ZERO))) if on_head else _out[0] * _hold_at[s][1]
		var side := 1.0 if s == "L" else -1.0
		var d0: Vector3 = _rest["farm" + s].origin.normalized()
		var a: float = _rest["farm" + s].origin.length()
		var b: float = _rest["hand" + s].origin.length() + 0.095
		var way := to - from
		var far := clampf(way.length(), absf(a - b) + 0.02, a + b - 0.004)
		way = way.normalized()
		var pole := Vector3(side * 0.75, -1.0, 0.05) if on_head else Vector3(side * 0.7, 0.1, -1.0)
		pole = (pole - way * pole.dot(way)).normalized()
		var c := (a * a + far * far - b * b) / (2.0 * a * far)
		var u := way * c + pole * sqrt(maxf(0.0, 1.0 - c * c))
		var f := (way * far - u * a).normalized()
		var h := f.cross(u).normalized()
		var h0 := Vector3(0, 0, 1).cross(d0).normalized()
		var rest_ := Basis(h0, d0, h0.cross(d0)).get_rotation_quaternion()
		var qu := Basis(h, u, h.cross(u)).get_rotation_quaternion() * rest_.inverse()
		var qf := Basis(h, f, h.cross(f)).get_rotation_quaternion() * rest_.inverse()
		_out[i + 1] = _out[i + 1].slerp(g.inverse() * qu, w)
		_out[i + 2] = _out[i + 2].slerp(qu.inverse() * qf, w)
		_out[i + 3] = _out[i + 3].slerp(Quaternion.IDENTITY, w * 0.8)
		for j in 3:
			skel.set_bone_pose_rotation(_ids[i + 1 + j], _out[i + 1 + j])


## Lids, brows, jaw and the corners of the mouth.
func _face(dt: float, loud: float, _aim: Vector2) -> void:
	_blink -= dt
	if _blink < -0.15:
		_blink = randf_range(1.4, 5.2)
	var lid := 1.0 if _blink < 0.0 else 0.0
	_mood = lerpf(_mood, mood, 1.0 - exp(-9.0 * dt))
	_smile = lerpf(_smile, smile, 1.0 - exp(-7.0 * dt))
	var lids := lerpf((-6.0 if real else 0.0) + clampf(-_mood * 9.0 + (_look.y * 0.1 + _eyes.y) * 0.55 + _smile * 5.0, -10.0, 22.0), 40.0 if real else 46.0, lid)
	for s: String in ["L", "R"]:
		skel.set_bone_pose_rotation(_bone["lid" + s], Quaternion(Vector3.RIGHT, lids * RAD))
		var side := 1.0 if s == "L" else -1.0
		var r: Transform3D = _rest["brow" + s]
		skel.set_bone_pose_position(_bone["brow" + s], r.origin + Vector3(0, _mood * 0.0055 + 0.0016 + _lift * 0.0022 + _smile * 0.0008, 0))
		skel.set_bone_pose_rotation(_bone["brow" + s], Quaternion(Vector3(0, 0, 1), side * (minf(_mood, 0.0) * 0.30 + maxf(_mood, 0.0) * 0.06 - 0.10)))
	# the lips take the shape of the letter that is being said
	var want := clampf(loud * 1.05, 0.0, 1.0)
	var ring := 0.0
	if want > 0.0 and words != "":
		var i := clampi(int(_voiced / _voiced_all * words.length()), 0, words.length() - 1)
		for j in 3:
			var c := words[clampi(i + j - 1, 0, words.length() - 1)]
			if c in "oöuü":
				ring = maxf(ring, 1.0 if j == 1 else 0.6)
			elif j == 1 and c in "mbp":
				want *= 0.12
			elif j == 1 and c in "ıisşzcç":
				want *= 0.55
	_open = lerpf(_open, want, 1.0 - exp(-26.0 * dt))
	_round = lerpf(_round, ring * clampf(want * 2.0, 0.0, 1.0), 1.0 - exp(-16.0 * dt))
	skel.set_bone_pose_rotation(_bone.jaw, Quaternion(Vector3.RIGHT, ((0.0 if real else SHUT) + _open * (11.0 if real else 14.0)) * RAD))
	var grin := _smile - _round * 0.6
	for s: String in ["L", "R"]:
		var side := 1.0 if s == "L" else -1.0
		var up := grin * (0.0078 if grin > 0.0 else 0.0060) - _open * 0.0040 + (0.0 if real else 0.0032)
		skel.set_bone_pose_position(_bone["mc" + s], _rest["mc" + s].origin + Vector3(side * (maxf(grin, 0.0) * 0.0052 - _round * 0.0070), up, _round * 0.0035 - maxf(grin, 0.0) * 0.0030))
	if eye:
		var e := _eyes * RAD
		eye.set_shader_parameter("look", Vector2(sin(e.x), sin(e.y)) * 0.5)
