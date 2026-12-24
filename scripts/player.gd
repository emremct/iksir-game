class_name Player
extends CharacterBody3D
## Whoever the person holding the phone is walking around as: Ömer, or a pair of shoes.

const WALK := 1.9
const RUN := 3.9
const ROOM := 0.52 ## closest that two people come to each other

var actor: Actor
var pcam: PhantomCamera3D
var ui: UI
var enabled := false:
	set(v):
		enabled = v
		if not v:
			velocity = Vector3.ZERO
			if actor:
				actor.speed = 0.0
				actor.snug = 0.0
var top_speed := RUN
var aim: Node3D
var moving := 0.0 ## seconds since it last stood still, 0 when still
var still := 0.0

var _drag_rest := 9.0


static func create(ui_: UI) -> Player:
	var p := Player.new()
	p.ui = ui_
	p.name = "Player"
	return p


func _ready() -> void:
	collision_layer = 2
	collision_mask = 1
	floor_snap_length = 0.3
	var s := CollisionShape3D.new()
	var c := CapsuleShape3D.new()
	c.radius = 0.32 # shoulders and swinging arms stay out of the walls
	c.height = 1.5
	s.shape = c
	s.position.y = 0.77
	add_child(s)
	aim = Node3D.new()
	add_child(aim)
	pcam = PhantomCamera3D.new()
	pcam.name = "FollowCamera"
	pcam.follow_mode = PhantomCamera3D.FollowMode.THIRD_PERSON
	pcam.tween_on_load = false
	var shape := SphereShape3D.new()
	shape.radius = 0.14
	pcam.shape = shape
	pcam.follow_target = aim
	pcam.follow_damping = true
	pcam.follow_damping_value = Vector3(0.06, 0.12, 0.06)
	pcam.spring_length = 2.6
	pcam.tween_duration = 0.8
	add_sibling.call_deferred(pcam)


## Puts an actor under the player's control.
func take(a: Actor, as_shoes := false) -> void:
	if actor:
		actor.led = false
	actor = a
	actor.led = true
	global_position = a.global_position
	actor.steps_loud = 0.8 if as_shoes else 0.5
	aim.position = Vector3(0, 0.42 if as_shoes else 1.42, 0)
	pcam.spring_length = 1.75 if as_shoes else 2.7
	top_speed = 2.9 if as_shoes else RUN
	look_along(a.rotation.y)


func put(at: Vector3, yaw: float) -> void:
	global_position = at
	velocity = Vector3.ZERO
	if actor:
		actor.global_position = at
		actor.rotation.y = yaw
	look_along(yaw)


## Turns the camera to look the way `yaw` faces.
func look_along(yaw: float, pitch := -14.0) -> void:
	pcam.set_third_person_rotation_degrees(Vector3(pitch, rad_to_deg(yaw) + 180.0, 0))
	pcam.teleport_position()


func _process(delta: float) -> void:
	if not enabled or actor == null:
		return
	var turn: Vector2 = ui.take_drag()
	var angles := pcam.get_third_person_rotation_degrees()
	if turn != Vector2.ZERO:
		_drag_rest = 0.0
		angles.x = clampf(angles.x - turn.y * 0.20, -52.0, 14.0)
		angles.y -= turn.x * 0.26
	_drag_rest += delta
	var yaw := deg_to_rad(angles.y)
	var stick: Vector2 = ui.stick()
	var want := Vector3(stick.x, 0, stick.y).rotated(Vector3.UP, yaw)
	var speed := 0.0
	if stick.length() > 0.12:
		speed = lerpf(WALK * 0.7, top_speed, smoothstep(0.35, 0.95, stick.length()))
		# the camera drifts behind the walker unless a finger is turning it
		if _drag_rest > 1.1:
			angles.y += clampf(-stick.x, -1.0, 1.0) * 62.0 * delta
	pcam.set_third_person_rotation_degrees(angles)
	var flat := Vector3(velocity.x, 0, velocity.z).move_toward(want.normalized() * speed, 16.0 * delta)
	velocity = Vector3(flat.x, velocity.y - 14.0 * delta if not is_on_floor() else -0.5, flat.z)
	move_and_slide()
	_make_room()
	var real := Vector2(get_real_velocity().x, get_real_velocity().z).length()
	actor.speed = lerpf(actor.speed, real if real > 0.2 else 0.0, 1.0 - exp(-14.0 * delta))
	actor.snug = move_toward(actor.snug, 1.0 if is_on_wall() else 0.0, delta * 5.0)
	actor.global_position = global_position
	if want.length() > 0.1:
		var way := get_real_velocity() if real > 0.4 else want # along a wall he looks where he goes, not into the wall
		actor.rotation.y = lerp_angle(actor.rotation.y, atan2(way.x, way.z), 1.0 - exp(-11.0 * delta))
	if real > 0.35:
		moving += delta
		still = 0.0
	else:
		still += delta
		if still > 0.08:
			moving = 0.0


## Nobody walks through anybody: steps aside from people who stand or walk in the way.
func _make_room() -> void:
	for o: Node in actor.get_parent().get_children():
		var a := o as Actor
		if a == null or a == actor or not a.visible or a._target.has("_hip"): # those who sit are kept apart by their benches
			continue
		var d := global_position - a.global_position
		if absf(d.y) > 1.2:
			continue
		d.y = 0.0
		var gap := ROOM - d.length()
		if gap > 0.0:
			var out := d.normalized() if d.length() > 0.01 else -actor.global_basis.z
			if move_and_collide(out * gap) != null: # a wall behind: slide past instead
				move_and_collide(out.cross(Vector3.UP) * gap)
