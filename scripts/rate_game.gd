class_name RateGame
extends MiniGame
## A bench on the avenue. Women walk by and Onur gives them a mark out of ten.
## The hearts over Ömer and Emre show how much they like her: the closer Onur comes to the two, the better.
## The last one stops and marks the three of them.

const Z := -81.6 ## where the bench stands, along the street
const FLOOR := 11.0
const SEATS := [["omer", 0.80], ["onur", 0.0], ["emre", -0.80]]
const LANE := -2.55
const FROM := -6.6 ## she comes from here ...
const TO := 1.5 ## ... and is past the bench here
const PACE := 1.15
const PASSING := [["w1", 3, 2, "puan4"], ["w2", 2, 3, "puan5"], ["w3", 2, 2, "puan6"], ["w4", 1, 3, "puan7"], ["w5", 3, 3, "puan8"]] ## who, hearts of Ömer, hearts of Emre, what is said
const LAST := "w6"
const PINK := Color("ff6f91")

var points := 0
var picked := 0 ## Onur's mark for the one who is passing, 0 = not yet
var given: Array[int] = []
var asking := false
var her: Actor
var _i := 0
var _t := 0.0
var _cards: Array[int] = [0, 0, 0] ## the marks they hold up, 0 = none
var _verdict := ""
var _women: Array[Actor] = []


static func mark(hearts: int) -> int:
	return 4 + hearts * 2


## How well a mark fits the two friends: 2, 1 or 0 points.
static func fit(n: int, a: int, b: int) -> int:
	if n <= 0:
		return 0
	var off := absf(n - (mark(a) + mark(b)) / 2.0)
	return 2 if off <= 1.0 else (1 if off <= 2.0 else 0)


func _exit_tree() -> void:
	for w in _women:
		g.people.erase(w.who)
	super()


func _spot(x: float, z: float) -> Vector3:
	return Look.STREET + Vector3(x, FLOOR, Z + z)


func _button(i: int) -> Vector2:
	var s := board.size
	var gap := minf((s.x - 150.0) / 9.0, 112.0)
	return Vector2(s.x / 2.0 + (i - 5.5) * gap, s.y - 76.0)


func touched(p: Vector2) -> void:
	if not asking or picked > 0:
		return
	for i in range(1, 11):
		if _button(i).distance_to(p) < 56.0:
			picked = i
			Sound.fx("tab")
			return


func paint() -> void:
	if asking:
		for k in 2:
			_hearts(g.people[["omer", "emre"][k]], PASSING[_i][k + 1])
		for i in range(1, 11):
			var c := _button(i)
			var on := picked == i
			board.draw_circle(c, 50, Color(UI.INK, 0.75), true, -1, true)
			board.draw_circle(c, 44, UI.GREEN if on else (Color(UI.PAPER, 0.95) if picked == 0 else Color(UI.PAPER, 0.35)), true, -1, true)
			text(str(i), c + Vector2(-50, 13), 36, UI.INK, 100, 0)
	for k in 3:
		if _cards[k] == 0:
			continue
		var a: Actor = g.people[SEATS[k][0]]
		var p := g.cam.unproject_position(a.head_position() + Vector3(0, 0.36, 0))
		var r := Rect2(p - Vector2(56, 82), Vector2(112, 92))
		board.draw_style_box(g.ui._box(UI.INK, 18), r.grow(5))
		board.draw_style_box(g.ui._box(UI.PAPER if k != 1 else UI.GREEN, 14), r)
		text("?" if _cards[k] < 0 else str(_cards[k]), r.position + Vector2(0, 68), 62, UI.INK, r.size.x, 0)
	if _verdict != "":
		text(_verdict, Vector2(0, 92), 46, UI.PAPER, board.size.x, 14)


func _hearts(a: Actor, n: int) -> void:
	var p := g.cam.unproject_position(a.head_position() + Vector3(0, 0.34, 0))
	p.x = maxf(p.x, 84.0)
	for i in n:
		var k := clampf((_t - 0.7 - i * 0.45) * 4.0, 0.0, 1.0)
		if k > 0.15:
			_heart(p + Vector2((i - (n - 1) / 2.0) * 42.0, -14.0 + sin(_t * 4.0 + i) * 4.0), 19.0 * k)


func _heart(c: Vector2, r: float) -> void:
	for q: Array in [[r + 4.0, UI.INK], [r, PINK]]:
		var v := PackedVector2Array()
		for i in 28:
			var t := TAU * i / 28.0
			v.append(c + Vector2(pow(sin(t), 3.0) * 16.0, -(13.0 * cos(t) - 5.0 * cos(2.0 * t) - 2.0 * cos(3.0 * t) - cos(4.0 * t))) * q[0] / 16.0)
		board.draw_colored_polygon(v, q[1])


func _process(_d: float) -> void:
	board.queue_redraw()


## Along the pavement: the friends on the left, whoever comes on the right.
func _look_up_the_street() -> void:
	g.shot(_spot(-2.95, 3.35) + Vector3(0, 1.50, 0), _spot(-3.42, -2.0) + Vector3(0, 0.98, 0), 45.0, Vector3(0.0, 0, -0.12), 7.0)


func _look_at_the_boys() -> void:
	g.shot(_spot(-1.35, 0.0) + Vector3(0, 1.30, 0), _spot(-4.7, 0.0) + Vector3(0, 1.12, 0), 44.0, Vector3(-0.2, 0, 0), 6.0)


func _setup() -> void:
	var bench := Props.make("bench")
	add_child(bench)
	bench.global_position = _spot(-4.80, 0)
	bench.rotation.y = PI / 2
	Props.light(bench)
	for s: Array in SEATS:
		var a := g.place(s[0], _spot(-4.72, s[1]), PI / 2, "sit_bench")
		a.seat = 0.46
		a.smile = 0.4
		a.settle()
	(g.people.onur as Actor).pose("sit", 100.0)
	for id: String in PASSING.map(func(p: Array) -> String: return p[0]) + [LAST]:
		var w := Actor.create(id)
		add_child(w)
		w.visible = false
		g.people[id] = w
		_women.append(w)


func _all_look(at_: Node3D) -> void:
	for s: Array in SEATS:
		(g.people[s[0]] as Actor).gaze = at_


## Starts and ends in the dark.
func play() -> void:
	open()
	_setup()
	_look_at_the_boys()
	g.ui.fade(0.0, 0.5)
	await g.say("puan1", 0.2)
	(g.people.omer as Actor).gaze = g.people.emre
	(g.people.onur as Actor).gaze = g.people.emre
	await g.say("puan2", 0.2)
	await g.say("puan3", 0.3)
	for i in PASSING.size():
		await _pass(i)
	_verdict = ""
	var best := PASSING.size() * 2
	await g.ui.stars(3 if points >= best - 2 else (2 if points >= best / 2 else 1), "Uyum: %d / %d" % [points, best])
	await _hers()
	await g.ui.fade(1.0, 0.4)
	for s: Array in SEATS:
		(g.people[s[0]] as Actor).gaze = null
		(g.people[s[0]] as Actor).smile = 0.3
	close()


func _pass(i: int) -> void:
	_i = i
	var row: Array = PASSING[i]
	her = g.place(row[0], _spot(LANE, FROM), 0.0)
	her.smile = 0.5
	her.speed = PACE
	_cards = [0, 0, 0]
	_verdict = ""
	picked = 0
	_t = 0.0
	asking = true
	_all_look(her)
	for k in 2:
		(g.people[["omer", "emre"][k]] as Actor).smile = [0.1, 0.5, 1.0][row[k + 1] - 1]
	_look_up_the_street()
	if i == 0:
		g.ui.hint("1 ile 10 arası puan ver. Kalpler arkadaşlarının ne kadar beğendiğini gösteriyor.", 6.0, 0.06)
	var z := FROM
	while z < TO:
		await frame()
		var d := dt()
		_t += d
		z += d * PACE * (1.0 if picked == 0 else 1.7)
		her.speed = PACE * (1.0 if picked == 0 else 1.5)
		her.global_position = _spot(LANE, z)
		if auto and picked == 0 and _t > 1.2:
			picked = clampi((mark(row[1]) + mark(row[2])) / 2 + randi() % 3 - 1, 1, 10)
		if picked > 0 and _t > 2.2 and z > -1.4:
			break
	g.ui.no_hint()
	asking = false
	her.visible = false
	her.speed = 0.0
	_look_at_the_boys()
	_all_look(null)
	var marks := [mark(row[1]), picked if picked > 0 else -1, mark(row[2])]
	for k: int in [0, 2, 1]:
		await pause(0.30)
		_cards[k] = marks[k]
		(g.people[SEATS[k][0]] as Actor).pose_mix("point_up", "sit_bench", 12.0)
		Sound.fx("tab", -4.0, 1.0 + k * 0.1)
	given.append(picked)
	var n := fit(picked, row[1], row[2])
	points += n
	_verdict = "Geç kaldın!" if picked == 0 else ["Zevkler tartışılmaz.", "Yakın!", "Aynı fikirdeyiz!"][n]
	Sound.fx("ding" if n > 0 else "wah", -5.0)
	await g.say(row[3], 0.5)
	_cards = [0, 0, 0]
	for s: Array in SEATS:
		(g.people[s[0]] as Actor).pose("sit_bench")


## The last one does not walk by.
func _hers() -> void:
	her = g.place(LAST, _spot(LANE, -5.5), 0.0)
	her.speed = PACE
	her.smile = 0.1
	_all_look(her)
	_look_up_the_street()
	var z := -5.5
	while z < -0.9:
		await frame()
		z += dt() * PACE
		her.global_position = _spot(LANE, z)
	her.speed = 0.0
	her.global_position = _spot(LANE - 0.35, -0.6)
	her.face(_spot(-4.7, 0))
	her.pose("hips")
	her.gaze = g.people.onur
	g.shot(_spot(-4.35, 1.75) + Vector3(0, 1.35, 0), _spot(-2.95, -0.55) + Vector3(0, 1.30, 0), 48.0, Vector3(0, 0, -0.15), 6.0)
	await g.say("puan9", 0.3)
	_look_at_the_boys()
	her.visible = false
	for s: Array in SEATS:
		(g.people[s[0]] as Actor).smile = -0.2
	(g.people.onur as Actor).pose_mix("shrug", "sit_bench")
	await g.say("puan10", 0.3)
	her.visible = true
	her.smile = 0.7
	her.pose("folded")
	g.shot(_spot(-4.2, 0.35) + Vector3(0, 1.45, 0), her.head_position() - Vector3(0, 0.12, 0), 38.0, Vector3(0.12, 0, 0), 6.0)
	await g.say("puan11", 0.3)
	await g.say("puan12", 0.5)
	her.visible = false
	_look_at_the_boys()
	_cards = [1, 1, 1]
	Sound.fx("wah", -4.0)
	(g.people.onur as Actor).pose_mix("facepalm", "sit_bench")
	await g.say("puan13", 0.5)
	_cards = [0, 0, 0]
	await g.say("puan14", 0.3)
