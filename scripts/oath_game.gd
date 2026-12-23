class_name OathGame
extends MiniGame
## The oath in the school yard: listen to the line, then hold the finger down and say it with everyone.

var level := 0.0
var good := 0.0
var total := 0.0
var _line := ""
var _k := 0.0
var _ours := false
var _slips := 0


func paint() -> void:
	var s := board.size
	if _line == "":
		return
	var f := g.ui._bold
	var px := 33
	var lines: Array[String] = [""]
	for w in _line.split(" "):
		if f.get_string_size(lines[-1] + w, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > s.x - 420.0:
			lines.append("")
		lines[-1] += w + " "
	var h := lines.size() * 44 + 26
	var top := s.y - h - 74
	var wide := 0.0
	for l in lines:
		wide = maxf(wide, f.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x)
	board.draw_style_box(g.ui._box(Color(UI.INK, 0.80), 18), Rect2((s.x - wide) / 2 - 26, top, wide + 52, h))
	var seen := int(_line.length() * _k) if _ours else 0
	for i in lines.size():
		var w := f.get_string_size(lines[i], HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
		var p := Vector2((s.x - w) / 2, top + 44 + i * 44)
		board.draw_string(f, p, lines[i], HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(UI.PAPER, 0.55 if _ours else 0.95))
		board.draw_string(f, p, lines[i].substr(0, clampi(seen, 0, lines[i].length())), HORIZONTAL_ALIGNMENT_LEFT, -1, px, UI.GREEN)
		seen -= lines[i].length()
	bar(Rect2(s.x / 2 - 210, s.y - 52, 420, 22), level, UI.GREEN if _ours else Color(UI.PAPER, 0.5))
	var m := Vector2(s.x - 130, s.y - 130)
	var r := 62.0 + (6.0 * sin(Time.get_ticks_msec() * 0.008) if _ours and not down else 0.0)
	board.draw_circle(m, r + 6, Color(UI.INK, 0.5), true, -1, true)
	board.draw_circle(m, r, UI.GREEN if _ours else Color(0.45, 0.5, 0.55), true, -1, true)
	text("SÖYLE" if _ours else "DİNLE", m + Vector2(-70, 9), 26, UI.INK, 140, 0)


## Returns the stars.
func play() -> int:
	open()
	var boys: Array = [g.people.omer, g.people.onur, g.people.emre]
	var lead: Actor = g.people.hazal
	var cafer: Actor = g.people.cafer
	for i in range(1, 7):
		_line = Sound.lines["and%d" % i].text
		_ours = false
		_k = 0.0
		if i % 2 == 1:
			g.shot(Vector3(-8.7, 1.75, 13.75), Vector3(-11.6, 1.62, 13.0), 40.0, Vector3(-0.3, 0, 0), 5.0)
		else:
			g.shot(Vector3(2.6, 2.35, 14.9), Vector3(-11.0, 1.7, 13.9), 46.0, Vector3(-0.5, 0, -0.3), 6.0)
		if i == 1:
			g.ui.hint("Önce dinle, sonra basılı tut ve sen de söyle", 5.0, 0.12)
		var l: Dictionary = Sound.lines["and%d" % i]
		lead.say(l.env)
		await _during(Sound.say("and%d" % i) + 0.05, i)
		lead.hush()
		# everybody together
		_ours = true
		l = Sound.lines["andk%d" % i]
		g.shot(Vector3(-3.2, 1.5, 12.3 if i % 2 else 14.1), Vector3(-0.6, 1.36, 13.2), 46.0, Vector3(0.4, 0, 0), 6.0)
		var d := Sound.say("andk%d" % i)
		for b: Actor in boys:
			b.say(l.env)
		await _during(d, i)
		for b: Actor in boys:
			b.hush()
		_ours = false
		await pause(0.25)
	cafer.gaze = null
	_line = ""
	close()
	var k := good / maxf(total, 0.1)
	return 3 if k > 0.72 and _slips < 3 else (2 if k > 0.4 else 1)


func _during(secs: float, _i: int) -> void:
	var e := 0.0
	var slip := false
	while e < secs:
		await frame()
		var d := dt() if not auto else get_process_delta_time()
		e += d
		_k = clampf(e / maxf(secs - 0.35, 0.1), 0.0, 1.0)
		var on := down or (auto and _ours)
		if _ours:
			total += d
			if on:
				good += d
			(g.people.onur as Actor).mood = 0.4 if on else -0.4
		elif on and e > 0.5 and not slip: # speaking while the others listen
			slip = true
			_slips += 1
			Sound.fx("alert", -10.0)
			g.ui.hint("Şşş! Sıra sende değil.", 1.4, 0.12)
			(g.people.cafer as Actor).gaze = g.people.onur
		level = lerpf(level, (0.72 + 0.2 * sin(e * 17.0) + 0.08 * sin(e * 41.0)) if on else 0.0, 0.25)
		board.queue_redraw()
