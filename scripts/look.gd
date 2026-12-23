class_name Look
extends RefCounted
## Shared materials, and the light that people and things stand in (read from maps baked in Blender).

const EXPO := {"class": 2.5, "hall": 2.7, "kantin": 2.4, "outside": 0.62, "street": 1.2}
const STREET := Vector3(600, 0, 0) ## where the evening street stands, far from the school
const ROOMS := { # bounds and the point the reflection was rendered from
	"class": [Vector3(-5, 0, 0), Vector3(5, 3.2, 7), Vector3(0, 1.5, 3.5)],
	"hall": [Vector3(-14, 0, -3.2), Vector3(16, 3.2, -0.2), Vector3(0, 1.5, -1.7)],
	"kantin": [Vector3(16.2, 0, -3.2), Vector3(24, 3.2, 7), Vector3(19.8, 1.5, 2)],
}
const SUN := Vector3(0.626857, 0.54075, 0.560927)
const AIR := Vector3(0.62, 0.76, 0.95)
const DUSK := Vector3(-0.80, 0.30, 0.52) ## towards the evening sun over the street

static var _direct: Image
static var _soft: Image
static var _shaders := {}
static var _street: Array = []


static func shader(name: String) -> Shader:
	if not _shaders.has(name):
		_shaders[name] = load("res://shaders/%s.gdshader" % name)
	return _shaders[name]


static func material(name: String, params := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = shader(name)
	for k in params:
		m.set_shader_parameter(k, params[k])
	return m


static func texture(name: String) -> Texture2D:
	for e in ["jpg", "png"]:
		var p := "res://assets/textures/%s.%s" % [name, e]
		if ResourceLoader.exists(p):
			return load(p)
	return null


## Which part of the school a point is in.
static func zone_at(p: Vector3) -> String:
	if p.x > 300.0:
		return "street"
	if p.y > -1.0 and p.y < 3.2:
		if p.x > -5.1 and p.x < 5.1 and p.z > -0.1 and p.z < 7.1:
			return "class"
		if (p.x > -14.1 and p.x < 16.1 and p.z > -3.3 and p.z <= 0.0) or (p.x > -13.1 and p.x < -5.9 and p.z > -0.2 and p.z < 5.1):
			return "hall"
		if p.x > 16.0 and p.x < 24.1 and p.z > -3.3 and p.z < 7.1:
			return "kantin"
	return "outside"


static func _read(img: Image, p: Vector2) -> Vector3:
	var w := img.get_width()
	var h := img.get_height()
	var u := clampf((p.x + 24.0) / 56.0 * w - 0.5, 0.0, w - 1.01)
	var v := clampf((p.y + 12.0) / 48.0 * h - 0.5, 0.0, h - 1.01)
	var x := int(u)
	var y := int(v)
	var a := img.get_pixel(x, y).lerp(img.get_pixel(x + 1, y), u - x)
	var b := img.get_pixel(x, y + 1).lerp(img.get_pixel(x + 1, y + 1), u - x)
	var c := a.lerp(b, v - y)
	return Vector3(c.r * c.r, c.g * c.g, c.b * c.b) * 6.0


## Light at a point: [direct, soft, direction it comes from, exposure].
static func light_at(p: Vector3) -> Array:
	if p.x > 300.0:
		return _street_light(p - STREET)
	if _direct == null:
		_direct = (load("res://assets/light/probe_direct.png") as Texture2D).get_image()
		_soft = (load("res://assets/light/probe_indirect.png") as Texture2D).get_image()
		for i: Image in [_direct, _soft]:
			if i.is_compressed():
				i.decompress()
	var zone := zone_at(p)
	var at := Vector2(p.x, p.z)
	var d := _read(_direct, at)
	var s := _read(_soft, at)
	if s.y < 0.02 or (zone == "outside" and s.y < 0.15): # inside a wall or a cupboard: look around for open air
		var best := s
		for i in 16:
			var q := at + Vector2.from_angle(i * TAU / 8.0) * (0.35 if i < 8 else 0.8)
			var t := _read(_soft, q)
			if t.y > best.y:
				best = t
				d = _read(_direct, q)
		s = best
	var sunny := clampf((d.y - 0.5) / 1.0, 0.0, 1.0)
	var room := Vector3(0.25, 0.85, 0.45)
	if zone == "hall" and p.z < 0.0:
		room = Vector3(0.1, 0.9, -0.42)
	if zone != "outside":
		d *= lerpf(1.0, 0.45, sunny) # soften the patches of sun indoors, faces should not burn out
		s = s.lerp(Vector3.ONE * s.y, 0.6) * 2.3 + Vector3.ONE * 0.015
		d = d.lerp(Vector3.ONE * d.y, 0.5) * 1.25
	else:
		# the baked direct light holds the sky as well as the sun; the sky reaches every side
		s = s * 1.6 + d * 0.48
		d *= 0.85
	return [d, s, room.normalized().lerp(SUN, sunny).normalized(), EXPO[zone]]


## The street has a strip of light samples, one row a metre.
static func _street_light(p: Vector3) -> Array:
	if _street.is_empty():
		_street = (load("res://assets/light/street.json") as JSON).data
	var j := clampf(-p.z + 9.75, 0.0, _street.size() - 1.01)
	var i := clampf((p.x + 1.5) / 2.0, 0.0, 2.99)
	var at := func(a: int, b: int) -> Vector3:
		var q: Array = _street[a][b]
		return Vector3(q[0], q[1], q[2])
	var a: Vector3 = (at.call(int(j), int(i)) as Vector3).lerp(at.call(int(j), int(i) + 1), i - int(i))
	var b: Vector3 = (at.call(int(j) + 1, int(i)) as Vector3).lerp(at.call(int(j) + 1, int(i) + 1), i - int(i))
	var c := a.lerp(b, j - int(j))
	c = c.lerp(Vector3.ONE * (c.x * 0.3 + c.y * 0.55 + c.z * 0.15), 0.35)
	return [c * Vector3(0.95, 0.80, 0.62), c * 0.95 + Vector3(0.02, 0.025, 0.05), Vector3(-0.35, 0.72, 0.60).normalized(), EXPO.street]


static func apply_light(mats: Array, l: Array) -> void:
	for m: ShaderMaterial in mats:
		m.set_shader_parameter("light_direct", l[0])
		m.set_shader_parameter("light_soft", l[1])
		m.set_shader_parameter("key_dir", l[2])
		m.set_shader_parameter("expo", l[3])
