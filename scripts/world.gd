class_name World
extends Node3D
## Puts the school together: baked rooms, yard, Terrain3D hills, Sky3D sky, trees, town and collision.

const SKY := preload("res://addons/sky_3d/src/Sky3D.gd")
const LIGHT := "res://assets/light/"

var sky: WorldEnvironment
var terrain: Node3D
var flag: MeshInstance3D
var trees_near: Array[Vector3] = []


## Blender (x east, y north, z up) to Godot.
static func at(x: float, y: float, z := 0.0) -> Vector3:
	return Vector3(x, z, -y)


func _ready() -> void:
	_build_sky()
	var info: Dictionary = (load("res://assets/light/materials.json") as JSON).data
	for z in ["class", "hall", "kantin", "outside"]:
		_build_zone(z, info)
	var data: Dictionary = (load("res://assets/light/school.json") as JSON).data
	_build_walls(data.colliders)
	_build_trees(data.trees)
	_build_terrain()
	_build_town()
	_build_flag()
	for x: float in [-6.8, -3.0, 5.2, 8.6, 14.8]:
		var s := Props.make("shrub")
		s.position = at(x, -8.35)
		add_child(s)
		Props.light(s)


func _build_sky() -> void:
	sky = SKY.new()
	sky.name = "Sky3D"
	add_child(sky)
	sky.game_time_enabled = false
	sky.current_time = 9.0
	sky.fog_enabled = false
	sky.sky.exposure = 1.5
	sky.sky.atm_darkness = 0.15
	var e: Environment = sky.environment
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 1.0
	e.ssao_enabled = false
	e.glow_enabled = false
	e.adjustment_enabled = false
	for l: DirectionalLight3D in sky.find_children("*", "DirectionalLight3D", true, false):
		l.shadow_enabled = false


func _build_zone(zone: String, info: Dictionary) -> void:
	var root: Node3D = (load("res://assets/models/%s.glb" % zone) as PackedScene).instantiate()
	root.name = zone
	add_child(root)
	for mi: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in mi.mesh.get_surface_count():
			var n := mi.mesh.surface_get_material(i).resource_name
			var d: Dictionary = info[n]
			var t: Array = d.tint
			var tint := Vector3(t[0], t[1], t[2])
			var p := {"light_tex": load(LIGHT + "lm_%s.png" % zone), "light_scale": 6.0 if zone == "outside" else 2.0, "expo": Look.EXPO[zone], "rough": d.rough, "metal": d.metal}
			if d.tex != null and d.tex != "cloth_n":
				p.albedo_tex = Look.texture(d.tex)
				if not d.tex in ["atlas", "oak", "ply"]:
					tint *= 2.9
			var bumps := {"wall": 0.25, "floor": 0.12, "oak": 0.35, "plaster": 0.5, "cloth_n": 0.5}
			if d.tex != null and bumps.has(d.tex):
				p.bump_tex = Look.texture(d.tex if d.tex == "cloth_n" else d.tex + "_n")
				p.bump = bumps[d.tex]
			if n == "lamp":
				p.glow = 3.2
			p.tint = tint
			if zone == "outside":
				p.open_sky = 1.0
				if n == "window_dark":
					p.rough = 0.05
					p.metal = 0.35
			else:
				p.pano = load(LIGHT + "pano_%s.png" % zone)
				p.room_min = Look.ROOMS[zone][0]
				p.room_max = Look.ROOMS[zone][1]
				p.room_eye = Look.ROOMS[zone][2]
			mi.set_surface_override_material(i, Look.material("baked", p))


func _build_walls(list: Array) -> void:
	var body := StaticBody3D.new()
	body.name = "Walls"
	body.collision_layer = 1
	add_child(body)
	for c: Array in list:
		_box(body, at(c[0], c[1], c[2]), at(c[3], c[4], c[5]))
	_box(body, Vector3(-40, -1, -20), Vector3(40, 0, 45))


func _box(body: StaticBody3D, a: Vector3, b: Vector3) -> void:
	var s := CollisionShape3D.new()
	var q := BoxShape3D.new()
	q.size = (b - a).abs().max(Vector3.ONE * 0.02)
	s.shape = q
	s.position = (a + b) / 2.0
	body.add_child(s)


func _build_trees(list: Array) -> void:
	var leaf := Look.material("leaf", {"tex": Look.texture("leaves"), "expo": 0.62})
	var bark: Material = Props._material("bark")
	for v in 3:
		var of := list.filter(func(t: Array) -> bool: return int(t[3]) == v)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = Props.mesh("tree%d" % v)
		mm.instance_count = of.size()
		for i in of.size():
			var t: Array = of[i]
			mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, t[0] * 1.7).scaled(Vector3.ONE * t[2]), at(t[0], t[1], -0.03)))
			trees_near.append(at(t[0], t[1]))
		var node := MultiMeshInstance3D.new()
		node.multimesh = mm
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(node)
		for i in mm.mesh.get_surface_count():
			mm.mesh.surface_set_material(i, leaf if mm.mesh.surface_get_material(i).resource_name == "leaf" or mm.mesh.surface_get_material(i) == leaf else bark)
	var trunks := StaticBody3D.new()
	add_child(trunks)
	for t: Array in list:
		var s := CollisionShape3D.new()
		var c := CylinderShape3D.new()
		c.radius = 0.22
		c.height = 3.0
		s.shape = c
		s.position = at(t[0], t[1], 1.5)
		trunks.add_child(s)


func _build_terrain() -> void:
	var look := {"light_tex": load(LIGHT + "ground.png"), "grass_tex": load("res://assets/terrain/ground037_alb_ht.png"), "rock_tex": load("res://assets/terrain/rock023_alb_ht.png"), "expo": 0.62, "air": Look.AIR}
	if ClassDB.class_exists("Terrain3D"):
		var mat: Resource = ClassDB.instantiate("Terrain3DMaterial")
		terrain = ClassDB.instantiate("Terrain3D")
		terrain.name = "Terrain3D"
		terrain.set("material", mat)
		terrain.set("mesh_size", 24)
		terrain.set("mesh_lods", 4)
		terrain.set("collision_mode", 0)
		terrain.set("data_directory", "res://assets/terrain/data")
		add_child(terrain)
		mat.set("shader_override", Look.shader("terrain"))
		mat.set("shader_override_enabled", true)
		mat.set("show_checkered", false)
		var where: Array = terrain.get("data").call("get_region_locations")
		var layer := func(x: int, y: int) -> float: return float(maxi(where.find(Vector2i(x, y)), 0))
		look.layers = Vector4(layer.call(-1, -1), layer.call(0, -1), layer.call(-1, 0), layer.call(0, 0))
		for k: String in look:
			mat.call("set_shader_param", k, look[k])
	else:
		push_warning("Terrain3D is missing: using a flat lawn")
		var mi := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(260, 260)
		mi.mesh = pm
		mi.position.y = -0.05
		mi.material_override = Look.material("baked", {"albedo_tex": look.grass_tex, "expo": 0.62})
		add_child(mi)


func _build_town() -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = Props.mesh("town")
	mi.material_override = Look.material("far", {"expo": 0.6, "air": Look.AIR})
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


func _build_flag() -> void:
	flag = MeshInstance3D.new()
	var p := PlaneMesh.new()
	p.size = Vector2(2.4, 1.6)
	p.subdivide_width = 18
	p.subdivide_depth = 4
	p.orientation = PlaneMesh.FACE_Z
	flag.mesh = p
	flag.position = at(-13.5 + 1.25, -20, 7.2)
	flag.material_override = Look.material("flag", {"tex": Look.texture("atlas")})
	add_child(flag)
