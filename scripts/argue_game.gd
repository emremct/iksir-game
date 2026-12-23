class_name ArgueGame
extends MiniGame
## Onur against a teacher: pick what he answers before the time is up. Nobody ever wins, but style counts.
## The lines are in voice.json: <topic><round>0 the teacher, 1 to 3 the answers, 4 to 6 what the teacher says to each.

const STYLE := {"ay1": [3, 1, 2], "ay2": [3, 1, 2], "gz1": [2, 1, 3], "gz2": [3, 2, 1], "kt1": [1, 2, 3], "sd1": [2, 3, 1], "sd2": [1, 3, 2]}
const POSES := {"ay11": "slouch", "ay12": "offer_both", "ay13": "eyeroll", "ay21": "slouch", "ay22": "waveoff", "ay23": "heart", "gz11": "heart", "gz12": "offer_both", "gz13": "air_guitar", "gz21": "slouch", "gz22": "point_up", "gz23": "eyeroll", "kt11": "offer_both", "kt12": "point_up", "kt13": "cheer", "sd11": "waveoff", "sd12": "slouch", "sd13": "shrug", "sd21": "facepalm", "sd22": "slouch", "sd23": "eyeroll"}

var topic := "ay"
var teacher: Actor
var onur: Actor
var patience := 1.0
var cool := 0.0
var points := 0
var _p := 1.0
var _c := 0.0


func paint() -> void:
	var s := board.size
	_p = lerpf(_p, patience, 0.12)
	_c = lerpf(_c, cool, 0.12)
	var w := 300.0
	text("Hocanın sabrı", Vector2(s.x / 2 - w - 30, 88), 21)
	bar(Rect2(s.x / 2 - w - 30, 98, w, 16), _p, Color("ff7a5c"))
	text("Onur'un havası", Vector2(s.x / 2 + 30, 88), 21)
	bar(Rect2(s.x / 2 + 30, 98, w, 16), _c, UI.GREEN)


func _process(_d: float) -> void:
	board.queue_redraw()


## Over one shoulder to the other's face.
func _over(a: Actor, b: Actor, side: float, fov := 38.0) -> void:
	var from := a.head_position()
	var to := b.head_position()
	var d := (to - from).normalized()
	var r := d.cross(Vector3.UP).normalized()
	var p := from - d * 0.62 + r * side * 0.46 + Vector3(0, 0.12, 0)
	g.shot(p, to - Vector3(0, 0.12, 0), fov, d * 0.14, 6.0)


## Needs a scene that has begun. Returns the points for style.
func play() -> int:
	open(false)
	onur.face(teacher.global_position)
	teacher.face(onur.global_position)
	onur.gaze = teacher
	teacher.gaze = onur
	teacher.mood = -0.8
	teacher.smile = -0.6
	var r := 1
	while Sound.lines.has("%s%d0" % [topic, r]) and not g.skipping:
		var id := "%s%d" % [topic, r]
		onur.pose("folded")
		teacher.pose("scold" if r == 1 else "hips")
		_over(onur, teacher, 1.0)
		await g.say(id + "0", 0.1)
		if g.skipping:
			break
		g.ui.subtitle(teacher.who, Sound.lines[id + "0"].text)
		_over(teacher, onur, -1.0)
		var t0 := Time.get_ticks_msec()
		var list := []
		for i in 3:
			list.append(Sound.lines[id + str(i + 1)].text)
		var a: int = await g.ui.ask(list, 9.0)
		g.ui.no_subtitle()
		if g.skipping:
			break
		if a < 0: # too slow
			onur.pose("eyeroll")
			Sound.fx("wah", -8.0)
			g.ui.hint("Onur söyleyecek söz bulamadı", 1.6)
			await g.wait(1.4)
			a = 1
		else:
			var quick := 1 if Time.get_ticks_msec() - t0 < 3500 else 0
			var n: int = STYLE[id][a] * 10 + quick * 5
			onur.pose(POSES.get(id + str(a + 1), "slouch"))
			onur.smile = 0.7
			g.say(id + str(a + 1), 0.15)
			await g.wait(0.7)
			points += n
			cool = minf(cool + n / 70.0, 1.0)
			patience = maxf(patience - 0.16 - STYLE[id][a] * 0.10, 0.06)
			Sound.fx("star", -4.0, 0.9 + STYLE[id][a] * 0.12)
			g.ui.hint("Hava +%d%s" % [n, "  Hızlı cevap!" if quick else ""], 1.5)
			await g.wait(Sound.lines[id + str(a + 1)].dur - 0.5)
		if g.skipping:
			break
		_over(onur, teacher, 1.0, 34.0)
		teacher.mood = -1.0
		teacher.pose(["shock", "facepalm", "scold"][a] if patience < 0.45 else "scold", 12.0)
		await g.say(id + str(a + 4), 0.3)
		r += 1
	onur.smile = 0.2
	close()
	g.hava += points
	return points
