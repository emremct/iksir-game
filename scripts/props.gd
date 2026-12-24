class_name Props
extends RefCounted
## Hands out copies of the small models in props.glb with the right materials.

static var _lib := {}


static func _load(path: String) -> void:
	var root: Node = (load(path) as PackedScene).instantiate()
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		_lib[String(m.name)] = m.mesh
	root.free()


static func mesh(name: String) -> Mesh:
	if _lib.is_empty():
		_load("res://assets/models/props.glb")
		_load("res://assets/models/far.glb")
		_load("res://assets/models/crowd.glb" if Actor.cartoon else "res://assets/models/real/crowd.glb")
		_load("res://assets/models/props2006.glb")
	return _lib.get(name)


## A lit copy of one or more props. Call `Props.light(node)` again after moving it to another place.
static func make(names: String) -> Node3D:
	var holder := Node3D.new()
	for n in names.split("+"):
		var mi := MeshInstance3D.new()
		mi.mesh = mesh(n)
		mi.name = n
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in mi.mesh.get_surface_count():
			mi.set_surface_override_material(i, _neon() if n in Memories.NEON and mi.mesh.surface_get_material(i).resource_name.begins_with("atlas") else _material(mi.mesh.surface_get_material(i).resource_name))
		holder.add_child(mi)
	return holder


## A sign with a lamp inside.
static func _neon() -> Material:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = Look.texture("atlas2006")
	m.albedo_color = Color(1.25, 1.2, 1.2)
	return m


static func _material(kind: String) -> Material:
	match kind:
		"atlas":
			return Look.material("actor", {"use_tex": 1.0, "tex": Look.texture("atlas")})
		"atlas2006":
			return Look.material("actor", {"use_tex": 1.0, "tex": Look.texture("atlas2006")})
		"posters":
			return Look.material("actor", {"use_tex": 1.0, "tex": Look.texture("posters")})
		"lamp":
			var l := StandardMaterial3D.new()
			l.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			l.vertex_color_use_as_albedo = true
			l.albedo_color = Color(1.5, 1.35, 1.1)
			return l
		"glass":
			var g := StandardMaterial3D.new()
			g.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			g.albedo_color = Color(0.75, 0.9, 0.95, 0.20)
			g.cull_mode = BaseMaterial3D.CULL_DISABLED
			return g
		"leaf":
			return Look.material("leaf", {"tex": Look.texture("leaves"), "expo": 0.55, "sway": 0.4})
		"bark":
			return Look.material("baked", {"albedo_tex": Look.texture("ply"), "tint": Vector3(0.30, 0.22, 0.16), "light_scale": 1.1, "expo": 0.62, "open_sky": 1.0})
	return Look.material("actor")


static func materials(node: Node3D) -> Array:
	var out := []
	for mi: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var m := mi.get_surface_override_material(i)
			if m is ShaderMaterial and m.shader == Look.shader("actor"):
				out.append(m)
	return out


static func light(node: Node3D) -> void:
	Look.apply_light(materials(node), Look.light_at(node.global_position))


static func glint(node: Node3D, c: Vector3) -> void:
	for m: ShaderMaterial in materials(node):
		m.set_shader_parameter("glint", c)
