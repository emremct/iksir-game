class_name DanceGame
extends MiniGame
## Dancing to Emre's tape: a ring closes on one of the three; tap him when it meets the circle.

const BEAT := 60.0 / 130.0
const EARLY := 1.15 ## seconds a ring is seen before its beat
const LATE := 0.20
const WORDS := ["DÖK", "ÇALKALA", "KARIŞTIR", "İÇ"]

var notes: Array[Dictionary] = [] ## t, who (0 to 2), done
var clock := 0.0
var hits := 0
var combo := 0
var best := 0
var score := 0.0
var _boys: Array[Actor] = []
var _pops: Array[Dictionary] = []
var _next := 0
var _down_until := [0.0, 0.0, 0.0]
var _move_no := 0


func _ready() -> void:
	var last := -1
	var beats: Array[float] = []
	for bar in range(2, 24):
		if bar < 6 or bar in [12, 13]:
			beats.append_array([bar * 4.0, bar * 4.0 + 2.0])
		elif bar < 12:
			beats.append_array([bar * 4.0, bar * 4.0 + 1.0, bar * 4.0 + 2.0] + ([bar * 4.0 + 3.0] if bar % 2 else []))
		else:
			beats.append_array([bar * 4.0, bar * 4.0 + 1.0, bar * 4.0 + 2.0, bar * 4.0 + 3.0])
			if bar % 4 == 3:
				beats.append(bar * 4.0 + 2.5)
	beats.sort()
	for b in beats:
		var w := randi() % 3
		while w == last:
			w = randi() % 3
		last = w
		notes.append({"t": b * BEAT, "who": w, "done": false})


func _spot(i: int) -> Vector2:
	return g.cam.unproject_position(_boys[i].global_position + Vector3(0, 1.02, 0))


func paint() -> void:
	var s := board.size
	for i in 3:
		var p := _spot(i)
		board.draw_arc(p, 58, 0, TAU, 48, Color(UI.INK, 0.6), 9, true)
		board.draw_arc(p, 58, 0, TAU, 48, Color(UI.PAPER, 0.85), 4, true)
	for n in notes:
		var left: float = n.t - clock
		if n.done or left > EARLY or left < -LATE:
			continue
		var p := _spot(n.who)
		var k := clampf(left / EARLY, 0.0, 1.0)
		var c := UI.GREEN.lerp(Color("ffd23f"), k)
		board.draw_circle(p, 58, Color(c, 0.28 * (1.0 - k)), true, -1, true)
		board.draw_arc(p, 58 + 150 * k, 0, TAU, 56, Color(c, 1.0 - k * 0.5), 9, true)
	for q in _pops:
		var a: float = q.age
		text(q.text, q.at + Vector2(-110, -80 - a * 60.0), 32, Color(q.color, 1.0 - a), 220, int(9 * (1.0 - a)))
	if combo > 3:
		text("%d'lik seri!" % combo, Vector2(0, 118), 34, Color("ffd23f"), s.x)
	var bar_ := int(clock / BEAT / 4.0)
	if bar_ >= 4 and bar_ < 24:
		var inside := fposmod(clock / BEAT, 4.0) / 4.0
		text(WORDS[bar_ % 4], Vector2(0, s.y - 34), int(60 - inside * 10.0), Color(UI.GREEN, 1.0 - inside * 0.6), s.x, 14)
	bar(Rect2(24, 24, 260, 18), score / maxf(notes.size(), 1), UI.GREEN)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PAUSED:
		Sound._music[Sound._now].stream_paused = true
	elif what == NOTIFICATION_UNPAUSED or what == NOTIFICATION_EXIT_TREE:
		Sound._music[Sound._now].stream_paused = false


func touched(p: Vector2) -> void:
	var who := 0
	for i in 3:
		if absf(_spot(i).x - p.x) < absf(_spot(who).x - p.x):
			who = i
	tap(who)


## Somebody touched boy `who` now.
func tap(who: int) -> void:
	for n in notes:
		if n.done or n.who != who:
			continue
		var off := absf(n.t - clock)
		if off < LATE:
			n.done = true
			hits += 1
			combo += 1
			best = maxi(best, combo)
			var fine := off < 0.085
			score += 1.0 if fine else 0.7
			_pop(who, "Süper!" if fine else "İyi", UI.GREEN if fine else UI.PAPER)
			Sound.fx("clap", -5.0, 1.0 + 0.04 * who)
			_move_no += 1
			_boys[who].pose("d%d" % (1 + (_move_no + who) % 5), 16.0)
			_boys[who].smile = 1.0
			return
		if n.t > clock + LATE:
			break


func _pop(who: int, t: String, c: Color) -> void:
	_pops.append({"at": _spot(who), "text": t, "color": c, "age": 0.0})


## Returns the stars.
func play(boys: Array[Actor]) -> int:
	_boys = boys
	open()
	Sound.music("dance", 0.05, 0.0, true)
	g.ui.hint("Halka daireye değince o çocuğa dokun!", 4.5, 0.18)
	clock = 0.0
	var end := 24.6 * 4.0 * BEAT
	while clock < end:
		await frame()
		var d := get_process_delta_time()
		clock += d
		if not auto: # the ear decides: stay with the song
			var s := Sound.song_time()
			clock = s if absf(s - clock) > 0.15 and s > 0.0 else clock + (s - clock) * 0.08
		var b := clock / BEAT
		for i in 3:
			_boys[i].beat = b
			_boys[i].groove = move_toward(_boys[i].groove, 1.0 if clock > _down_until[i] else 0.15, d * 4.0)
		for n in notes:
			if n.done:
				continue
			if n.t - clock > EARLY:
				break
			if auto and clock >= n.t - 0.02:
				tap(n.who)
			elif clock - n.t > LATE:
				n.done = true
				if combo > 5:
					Sound.fx("miss", -6.0)
				combo = 0
				_pop(n.who, "Kaçtı", Color("ff9a80"))
				_boys[n.who].pose("trip", 14.0)
				_boys[n.who].smile = -0.2
				_down_until[n.who] = clock + 0.7
		for q in _pops:
			q.age += d * 1.5
		_pops = _pops.filter(func(q: Dictionary) -> bool: return q.age < 1.0)
		_camera(b)
		board.queue_redraw()
	close()
	var k := score / notes.size()
	return 3 if k > 0.75 else (2 if k > 0.45 else 1)


## The camera changes its mind every four bars and nods with the kick drum.
func _camera(b: float) -> void:
	var part := int(b / 16.0)
	var k := fposmod(b, 16.0) / 16.0
	var c := Vector3(1.55, 0.98, 5.55)
	var from: Vector3 = [Vector3(-2.3, 1.75, 5.5), Vector3(-1.7, 1.25, 4.7), Vector3(-1.9, 2.3, 6.0)][part % 3]
	var to: Vector3 = [Vector3(-1.9, 1.6, 5.6), Vector3(-1.7, 1.35, 6.2), Vector3(-1.6, 1.9, 5.0)][part % 3]
	var kick := exp(-fposmod(b, 1.0) * 5.0) * 0.02
	g.cine.global_transform = Game.view(from.lerp(to, k) + Vector3(kick, 0, 0), c)
