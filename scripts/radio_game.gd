class_name RadioGame
extends MiniGame
## The tape player's radio: turn the dial through the hiss until the three bands of the posters come in.

const LOW := 88.0
const HIGH := 108.0

var freq := 88.6
var bands := [91.4, 98.1, 105.0]
var found: Array[bool] = [false, false, false]
var _names := ["KUTUP IŞIĞI", "uykusuz şehir", "PASLI MAKAS"]
var _players: Array[AudioStreamPlayer] = []
var _hiss: AudioStreamPlayer
var _stay := 0.0
var _locked := -1


func _ready() -> void:
	for i in 4:
		var p := AudioStreamPlayer.new()
		p.bus = "Fx"
		p.stream = load("res://assets/audio/%s.ogg" % ("band%d" % i if i < 3 else "static"))
		p.volume_db = -60.0
		add_child(p)
		if i < 3:
			_players.append(p)
		else:
			_hiss = p


func paint() -> void:
	var s := board.size
	var r := Rect2(s.x / 2 - 430, s.y - 176, 860, 122)
	board.draw_style_box(g.ui._box(Color("20242c"), 20), r.grow(8))
	board.draw_style_box(g.ui._box(Color("f0d9a0"), 12), r)
	for i in 41:
		var x := r.position.x + 30 + i * (r.size.x - 60) / 40.0
		var big := i % 4 == 0
		board.draw_line(Vector2(x, r.position.y + 14), Vector2(x, r.position.y + (46 if big else 32)), UI.INK, 3 if big else 2)
		if big:
			text(str(int(LOW + i * 0.5)), Vector2(x - 30, r.position.y + 72), 21, UI.INK, 60, 0)
	var x := r.position.x + 30 + (freq - LOW) / (HIGH - LOW) * (r.size.x - 60)
	board.draw_rect(Rect2(x - 3, r.position.y + 4, 6, r.size.y - 8), Color("d02a2a"))
	board.draw_circle(Vector2(x, r.end.y - 16), 14, Color("d02a2a"), true, -1, true)
	for i in 3:
		var w := 250.0
		var q := Rect2(s.x / 2 - 395 + i * 270, 74, w, 46)
		board.draw_style_box(g.ui._box(UI.GREEN if found[i] else Color(UI.INK, 0.7), 20), q)
		text(_names[i] if found[i] else "? ? ?", q.position + Vector2(0, 32), 24, UI.INK if found[i] else Color(UI.PAPER, 0.6), w, 0)
	if _stay > 0.0:
		board.draw_arc(Vector2(x, r.end.y - 16), 22, -PI / 2, -PI / 2 + TAU * minf(_stay / 1.3, 1.0), 32, UI.INK, 6, true)


func _mix(quiet := 0.0) -> void:
	var clear := 0.0
	for i in 3:
		var c := clampf(1.0 - absf(freq - bands[i]) / 1.1, 0.0, 1.0)
		clear = maxf(clear, c)
		_players[i].volume_db = linear_to_db(maxf(c * c * 0.75, 0.0005)) - quiet
	_hiss.volume_db = linear_to_db(maxf((1.0 - clear) * 1.1, 0.0005)) - quiet


func play() -> void:
	open()
	Sound.fx("click")
	for p: AudioStreamPlayer in _players + [_hiss]:
		p.play()
	g.ui.hint("Parmağını sağa sola kaydır, şarkıyı bul", 4.0, 0.2)
	while found.has(false):
		await frame()
		var d := get_process_delta_time()
		var m := moved()
		if auto:
			var to: float = bands[found.find(false)]
			freq = move_toward(freq, to, d * 9.0)
		freq = clampf(freq + m.x * 0.014, LOW, HIGH)
		_mix()
		var on := -1
		for i in 3:
			if not found[i] and absf(freq - bands[i]) < 0.33:
				on = i
		_stay = _stay + d if on >= 0 else 0.0
		board.queue_redraw()
		if _stay > 1.3:
			_stay = 0.0
			found[on] = true
			freq = bands[on]
			board.queue_redraw()
			Sound.fx("star")
			_mix()
			await story.heard(on)
			moved()
	await pause(0.5)
	var t := create_tween()
	t.tween_method(func(k: float) -> void: _mix(k), 0.0, 50.0, 0.8)
	await t.finished
	close()
