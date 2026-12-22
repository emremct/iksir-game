class_name FormulaGame
extends Node3D
## Emre's formula: remember the order in which the chalk signs light up, then tap them.

signal finished

const N := 4
const NOTES := ["note0", "note1", "note2", "note3"]

var g: Game
var story: Story
var auto := false ## tests let it play itself
var order: Array[int] = []
var _signs: Array[MeshInstance3D] = []
var _slots: Array[MeshInstance3D] = []
var _listening := false
var _got := 0
var _wrong := false
var _misses := 0


func _ready() -> void:
	for i in N:
		var s := _chalk(i, 0.70)
		s.position = Story.BOARD + Vector3(0.012, -0.12, 1.26 - i * 0.84)
		_signs.append(s)
	for i in 5:
		_slots.append(_chalk(5, 0.26))
	_show_slots(0)


func _chalk(cell: int, size: float) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(size, size)
	m.mesh = q
	m.rotation.y = PI / 2
	m.material_override = Look.material("chalk", {"tex": load("res://assets/ui/symbols.png"), "cell": float(cell)})
	add_child(m)
	return m


func _glow(i: int, k: float) -> void:
	(_signs[i].material_override as ShaderMaterial).set_shader_parameter("glow", k)


func _flash(i: int, secs := 0.42) -> void:
	Sound.fx(NOTES[i], 0.0)
	var t := create_tween()
	t.tween_method(func(k: float) -> void: _glow(i, k), 1.0, 0.0, secs).set_ease(Tween.EASE_IN)
	_signs[i].scale = Vector3.ONE * 1.14
	t.parallel().tween_property(_signs[i], "scale", Vector3.ONE, secs)


## Plays three rounds and returns the stars (1 to 3).
func play() -> int:
	g.glide(Vector3(-2.0, 1.66, 3.6), Vector3(-5, 1.62, 3.6), 50.0, 0.8)
	await g.wait(0.9)
	g.ui.tapped.connect(_tap)
	g.ui.pause_button(true)
	g.ui.hint("Emre'nin sırasını aklında tut, sonra işaretlere dokun", 5.0, 0.06)
	for round_ in 3:
		var length := 3 + round_
		order.clear()
		for i in length:
			var c := randi() % N
			while i > 0 and c == order[i - 1]:
				c = randi() % N
			order.append(c)
		_show_slots(length)
		var ok := false
		while not ok:
			_got = 0
			_wrong = false
			for i in length:
				_set_slot(i, -1)
			await _pause(0.8)
			for c in order:
				_flash(c, 0.5)
				await _pause(0.62 - round_ * 0.06)
			g.ui.hint("Şimdi sen!", 1.4, 0.06)
			_listening = true
			while _got < length and not _wrong:
				if auto:
					await _pause(0.05)
					press(order[_got])
				await get_tree().process_frame
			_listening = false
			ok = not _wrong
			if _wrong:
				_misses += 1
				Sound.fx("wah", -8.0)
				await _pause(0.3)
				Sound.fx("erase")
				g.remark("f2")
				await _pause(1.6)
		Sound.fx("ding")
		g.ui.hint(["Güzel!", "Harika!", "Oldu!"][round_], 1.0, 0.06)
		await _pause(0.9)
	g.ui.tapped.disconnect(_tap)
	g.ui.pause_button(false)
	_show_slots(0)
	# the finished formula
	for i in N:
		var t := create_tween()
		t.tween_property(_signs[i], "position", Story.BOARD + Vector3(0.012, 0.32, 1.45 - i * 0.62), 0.6).set_trans(Tween.TRANS_BACK)
		t.parallel().tween_property(_signs[i], "scale", Vector3.ONE * 0.8, 0.6)
	Sound.fx("chalk")
	await _pause(0.7)
	var eq := _chalk(4, 0.56)
	eq.position = Story.BOARD + Vector3(0.012, 0.32, -1.05)
	var a := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(2.6, 0.65)
	a.mesh = q
	a.rotation.y = PI / 2
	a.position = Story.BOARD + Vector3(0.012, -0.26, 0.1)
	a.material_override = Look.material("chalk", {"tex": load("res://assets/ui/answer.png"), "cell": 0.0, "cells": 1.0, "glow": 0.25})
	add_child(a)
	Sound.fx("chalk")
	return clampi(3 - _misses, 1, 3)


func _pause(t: float) -> void:
	await get_tree().create_timer(t / g.speed_up, false).timeout


func _show_slots(n: int) -> void:
	for i in _slots.size():
		_slots[i].visible = i < n
		_slots[i].position = Story.BOARD + Vector3(0.012, 0.46, (n - 1) * 0.17 - i * 0.34)


func _set_slot(i: int, cell: int) -> void:
	var m: ShaderMaterial = _slots[i].material_override
	m.set_shader_parameter("cell", 5.0 if cell < 0 else float(cell))
	m.set_shader_parameter("dim", 0.35 if cell < 0 else 1.0)


func _tap() -> void:
	if not _listening:
		return
	var p := g.ui.tap_at
	var best := -1
	var near := 0.0
	for i in N:
		var c := g.cam.unproject_position(_signs[i].global_position)
		var r := absf(g.cam.unproject_position(_signs[i].global_position + Vector3(0, 0.42, 0)).y - c.y)
		var d := p.distance_to(c) / r
		if d < 1.0 and (best < 0 or d < near):
			best = i
			near = d
	if best >= 0:
		press(best)


func press(i: int) -> void:
	if not _listening or _got >= order.size():
		return
	_flash(i)
	if order[_got] == i:
		_set_slot(_got, i)
		_got += 1
	else:
		_wrong = true
