class_name Potion
extends Node3D
## The cup with whatever is in it. level 0..1, magic 0 (cola) .. 1 (glowing green).

const BOTTOM := 0.010
const HIGH := 0.088

var level := 0.0:
	set(v):
		level = v
		_update()
var magic := 0.0:
	set(v):
		magic = v
		_update()
var swirl := 0.0
var follow: Actor
var _liquid: MeshInstance3D
var _mat: ShaderMaterial
var _bub: CPUParticles3D
var _steam: CPUParticles3D


func _init() -> void:
	_mat = Look.material("liquid")
	_liquid = MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.bottom_radius = 0.0320
	c.top_radius = 0.0380
	c.height = 1.0
	c.radial_segments = 32
	c.rings = 1
	_liquid.mesh = c
	_liquid.material_override = _mat
	add_child(_liquid)
	add_child(Props.make("cup_label+cup"))
	_bub = CPUParticles3D.new()
	_bub.amount = 26
	_bub.lifetime = 0.9
	_bub.emitting = false
	_bub.mesh = _ball(0.0035, Color(0.75, 1.0, 0.85, 0.75))
	_bub.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
	_bub.emission_ring_axis = Vector3.UP
	_bub.emission_ring_radius = 0.032
	_bub.emission_ring_inner_radius = 0.0
	_bub.emission_ring_height = 0.0
	_bub.direction = Vector3.UP
	_bub.spread = 14.0
	_bub.gravity = Vector3(0, -0.05, 0)
	_bub.initial_velocity_min = 0.02
	_bub.initial_velocity_max = 0.07
	_bub.scale_amount_min = 0.5
	_bub.scale_amount_max = 1.5
	add_child(_bub)
	_steam = CPUParticles3D.new()
	_steam.amount = 10
	_steam.lifetime = 1.8
	_steam.emitting = false
	_steam.mesh = _puff_quad(0.05, Color(0.55, 1.0, 0.75, 0.16))
	_steam.direction = Vector3.UP
	_steam.spread = 12.0
	_steam.gravity = Vector3(0, 0.03, 0)
	_steam.initial_velocity_min = 0.05
	_steam.initial_velocity_max = 0.09
	_steam.scale_amount_curve = _grow()
	_steam.color_ramp = _fade_out()
	add_child(_steam)
	_update()


static func _ball(r: float, c: Color) -> Mesh:
	var s := SphereMesh.new()
	s.radius = r
	s.height = r * 2.0
	s.radial_segments = 8
	s.rings = 4
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = c
	m.vertex_color_use_as_albedo = true
	if c.a < 1.0:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	s.material = m
	return s


static func _puff_quad(size: float, c: Color) -> Mesh:
	var q := QuadMesh.new()
	q.size = Vector2(size, size)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.billboard_keep_scale = true
	m.vertex_color_use_as_albedo = true
	m.albedo_color = c
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(1.0, 0.5)
	g.width = 64
	g.height = 64
	var r := Gradient.new()
	r.set_color(0, Color.WHITE)
	r.set_color(1, Color(1, 1, 1, 0))
	g.gradient = r
	m.albedo_texture = g
	q.material = m
	return q


static func _grow() -> Curve:
	var c := Curve.new()
	c.add_point(Vector2(0, 0.4))
	c.add_point(Vector2(1, 1.0))
	return c


static func _fade_out() -> Gradient:
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	return g


## The cloud Onur disappears in.
static func puff() -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.amount = 46
	p.lifetime = 1.5
	p.one_shot = true
	p.explosiveness = 0.86
	p.emitting = false
	p.mesh = _puff_quad(0.62, Color(0.82, 1.0, 0.9, 0.42))
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(0.22, 0.75, 0.15)
	p.direction = Vector3.UP
	p.spread = 180.0
	p.gravity = Vector3(0, 0.25, 0)
	p.initial_velocity_min = 0.25
	p.initial_velocity_max = 0.9
	p.damping_min = 0.6
	p.damping_max = 0.9
	p.scale_amount_curve = _grow()
	p.color_ramp = _fade_out()
	return p


## A pinch of falling powder.
static func dust(c: Color, size := 0.0022) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.amount = 60
	p.lifetime = 0.42
	p.emitting = false
	p.mesh = _ball(size, c)
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = 0.012
	p.direction = Vector3.DOWN
	p.spread = 12.0
	p.gravity = Vector3(0, -1.2, 0)
	p.initial_velocity_min = 0.05
	p.initial_velocity_max = 0.15
	return p


func bubbling(on: bool) -> void:
	_bub.emitting = on
	_steam.emitting = on


func surface() -> float:
	return BOTTOM + HIGH * clampf(level, 0.0, 1.0)


func _update() -> void:
	if _liquid == null:
		return
	var h := HIGH * clampf(level, 0.001, 1.0)
	_liquid.visible = level > 0.005
	_liquid.scale = Vector3(lerpf(0.90, 1.0, level), h, lerpf(0.90, 1.0, level))
	_liquid.position.y = BOTTOM + h / 2.0
	_mat.set_shader_parameter("magic", magic)
	_bub.position.y = BOTTOM + h
	_steam.position.y = BOTTOM + h + 0.02


func _process(delta: float) -> void:
	swirl = move_toward(swirl, 0.0, delta * 0.4)
	_mat.set_shader_parameter("swirl", swirl)
	var l := Look.light_at(global_position)
	_mat.set_shader_parameter("light", l[0] * 0.6 + l[1])
	if follow:
		var h := follow.grip()
		var tilt := clampf((h.y - follow.global_position.y - 1.12) * 3.2, 0.0, 1.35)
		global_basis = Basis(follow.global_transform.basis.x, -tilt) * follow.global_transform.basis
		global_position = h - global_basis.y * 0.05
