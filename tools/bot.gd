class_name Bot
extends RefCounted
## Plays the game by itself: jumps to the next goal and presses the button. Used for pictures and tests.


static func tick(g: Game) -> void:
	for n in g.get_children():
		if n is StealthGame:
			if g.player.enabled and not n._busy and n.step < 3:
				var t: Vector3 = [Vector3(-9.05, 0, 1.75), Vector3(21.7, 0, 1.35), Vector3(17.9, 0, 7.6)][n.step]
				if g.player.global_position.distance_to(t) > 0.6:
					g.player.put(t, g.player.actor.rotation.y)
				elif g.ui.action != "":
					g.ui.acted.emit()
		elif "auto" in n:
			n.auto = true
	if g.ui.asking > 0:
		g.ui.answer(randi() % g.ui.asking)
	var s := g.story
	if g.player.enabled and s._ball and is_instance_valid(s._ball) and s.have.has("money") and s._scored == 0 and s.have.get("money", 0) == 4:
		s._ball.global_position = Vector3(-10.4, 0.5, 20.5)
	if g.player.enabled and not s._busy and not s.spots.is_empty():
		var q: Dictionary = {}
		for x in s.spots:
			if not x.has("free"):
				q = x
				break
		if q.is_empty():
			return
		var away: Vector3 = {"chalk": Vector3(0.55, 0, 0), "crumbs": Vector3(0, 0, 0.95), "kantin": Vector3(-1.0, 0, 0), "cola2": Vector3(0, 0, 0.9), "back": Vector3(0.2, 0, 0.3), "burak": Vector3(-0.3, 0, 1.0), "elif": Vector3(0, 0, -1.0), "can": Vector3(0, 0, -1.0), "zeynep": Vector3(0, 0, 1.0), "sedat": Vector3(0, 0, 0.9), "guzin": Vector3(0, 0, 0.9), "mert": Vector3(0, 0, 1.0)}.get(q.id, Vector3.ZERO)
		var to: Vector3 = Vector3(q.at.x, 0.13 if q.id == "chalk" else 0.0, q.at.z) + away
		if g.player.global_position.distance_to(to) > 0.6:
			g.player.put(to, atan2(-away.x, -away.z))
		elif g.ui.action != "":
			g.ui.acted.emit()
