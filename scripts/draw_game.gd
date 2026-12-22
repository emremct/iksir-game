class_name DrawGame
extends Node3D
## Three pens in Ömer's fist. Whatever you pull, the long one waits for Onur.

var g: Game
var story: Story
var auto := false
var _pens: Array[Node3D] = []
var _left: Array[int] = [0, 1, 2]
var _pick := -1
var _open := false
var _names := ["pen_short_a", "pen_short_b", "pen_long"]
var _hand: Vector3
var _shown: Array[Node3D] = []


func _ready() -> void:
	for i in 3:
		var n := Node3D.new()
		add_child(n)
		# before it is pulled every pen looks the same: only the top shows
		var p := Props.make("pen_short_a" if i == 0 else ("pen_short_b" if i == 1 else "pen_long"))
		n.add_child(p)
		_pens.append(n)


func _fist() -> Vector3:
	return g.people.omer.grip() + Vector3(0, 0.01, 0)


func _process(_d: float) -> void:
	_hand = _fist()
	for i in _left:
		var n := _pens[i]
		var k := _left_at(i)
		n.global_position = _hand + Vector3((k - 1) * -0.019, 0.085 + (0.004 if k == 1 else 0.0), 0.0)
		n.rotation = Vector3(0.12, 0, (k - 1) * 0.16)
		Props.light(n)


func _left_at(i: int) -> int:
	return [1, 0, 2][i]


## Emre pulls, then Ömer; the last pen is Onur's.
func play() -> void:
	var omer: Actor = g.people.omer
	omer.pose("offer")
	omer.gaze = null
	await g.wait(0.45)
	_hand = _fist()
	g.glide(_hand + Vector3(0.0, 0.20, 0.52), _hand + Vector3(0, 0.055, 0), 34.0, 0.7)
	await g.wait(0.8)
	g.ui.pause_button(true)
	g.ui.tapped.connect(_tap)
	var who := ["Emre", "Ömer", "Onur"]
	for turn in 3:
		g.ui.hint(["Önce Emre: onun için bir kalem çek", "Sıra Ömer'de: bir kalem daha", "Sona kalan... Onur'un kalemi"][turn], 6.0, 0.06)
		_open = true
		_pick = -1
		while _pick < 0:
			if auto:
				_pick = _left[0]
			await get_tree().process_frame
		_open = false
		g.ui.no_hint()
		await _pull(_pick, turn, who[turn])
	g.ui.tapped.disconnect(_tap)
	g.ui.pause_button(false)
	await g.wait(0.5)
	for n in _pens:
		n.visible = false


func _pull(i: int, turn: int, _who: String) -> void:
	# fate: the first two are always short, whichever was touched
	var want: int = [0, 1, 2][turn]
	if i != want:
		var a := _pens[i].get_child(0)
		var b := _pens[want].get_child(0)
		_pens[i].remove_child(a)
		_pens[want].remove_child(b)
		_pens[i].add_child(b)
		_pens[want].add_child(a)
	_left.erase(i)
	var n := _pens[i]
	var long := turn == 2
	Sound.fx("longpull" if long else "pull")
	var to := _hand + (Vector3(0.0, 0.215, 0.06) if long else Vector3(0.10 - turn * 0.20, 0.175, 0.03))
	var t := create_tween().set_parallel()
	t.tween_property(n, "global_position", to, 1.15 if long else 0.35).set_trans(Tween.TRANS_BACK if not long else Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	t.tween_property(n, "rotation", Vector3(0, 0, 0.0 if long else (0.35 - turn * 0.7)), 0.5)
	await t.finished
	if long:
		g.ui.card("UZUN!", 0.8)
		await g.wait(1.3)
		return
	if turn == 0:
		await g.say("emre7", 0.1)
	else:
		await g.say("omer8", 0.1)
	var o := create_tween()
	o.tween_property(n, "global_position", to + Vector3(0.4 if turn == 0 else -0.4, 0.05, 0.1), 0.35)
	await o.finished
	n.visible = false


func _tap() -> void:
	if not _open:
		return
	var p := g.ui.tap_at
	var near := 130.0
	for i in _left:
		var d := absf(g.cam.unproject_position(_pens[i].global_position).x - p.x) + 0.25 * absf(g.cam.unproject_position(_pens[i].global_position).y - p.y)
		if d < near:
			near = d
			_pick = i
