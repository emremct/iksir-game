class_name World
extends Node3D
## Puts the school together: baked rooms, yard, Terrain3D hills, Sky3D sky, trees, town and collision.

const SKY := preload("res://addons/sky_3d/src/Sky3D.gd")
const LIGHT := "res://assets/light/"

## photo, bump, brightness against the old picture, wear
## Photographed materials: picture, depth of the relief, colour, traces of use. A Vector3 keeps the colour of the photograph.
const PHOTO := {
	"wall": ["wall", 0.6, 0.92, 1.0], "floor": ["floor", 0.2, 2.0, 0.8], "oak": ["oak", 0.5, 1.05, 0.7], "ply": ["oak", 0.35, 0.95, 0.5],
	"plaster": ["wall", 0.55, 0.92, 0.9], "asphalt": ["asphalt", 0.7, Vector3(1.75, 1.68, 1.58), 0.9], "pavers": ["pavers", 0.7, Vector3(1.7, 1.65, 1.6), 0.8], "cobble": ["cobble", 0.9, Vector3(1.25, 1.2, 1.2), 0.6],
}
var view: MeshInstance3D ## the photographed yard, seen only from inside the classroom
var sky: WorldEnvironment
var terrain: Node3D
var flag: MeshInstance3D
var trees_near: Array[Vector3] = []
var street: Node3D ## built the first time it is needed
var _info: Dictionary
var _school: Array[Node3D] = []


## Blender (x east, y north, z up) to Godot.
static func at(x: float, y: float, z := 0.0) -> Vector3:
	return Vector3(x, z, -y)


func _ready() -> void:
	_build_sky()
	_info = (load("res://assets/light/materials.json") as JSON).data
	for z in ["class", "hall", "kantin", "outside"]:
		_build_zone(z, _info, self)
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
	var old := Node3D.new()
	add_child(old)
	Memories.place(Memories.SCHOOL, old)
	Memories.rays(old)
	Memories.curtains(old)
	if not Actor.cartoon:
		_build_view()
	for c in get_children():
		if c is Node3D and not c is StaticBody3D:
			_school.append(c)


## Changes the scene: the school in the morning, or the way from Karaköy to Taksim in the evening.
func show_street(on: bool) -> void:
	if on and street == null:
		street = Node3D.new()
		street.name = "Street"
		add_child(street)
		street.position = Look.STREET
		_build_zone("street", _info, street)
		var far := MeshInstance3D.new()
		far.mesh = Props.mesh("skyline")
		far.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in far.mesh.get_surface_count():
			var lamp := far.mesh.surface_get_material(i).resource_name.begins_with("lamp")
			far.set_surface_override_material(i, Props._material("lamp") if lamp else Look.material("far", {"expo": 0.62, "air": Vector3(0.80, 0.52, 0.50), "sun_dir": Look.DUSK, "sun_col": Vector3(2.6, 1.3, 0.7), "sky_col": Vector3(0.55, 0.50, 0.85), "haze": 0.0042}))
		street.add_child(far)
		var sea := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(760, 370)
		sea.mesh = pm
		sea.material_override = Look.material("water")
		sea.position = Vector3(0, -1.5, 10.2 + 185)
		street.add_child(sea)
		var dome := MeshInstance3D.new()
		var ball := SphereMesh.new()
		ball.radius = 290.0
		ball.height = 580.0
		ball.radial_segments = 32
		ball.rings = 16
		dome.mesh = ball
		dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		dome.material_override = Look.material("dusk")
		street.add_child(dome)
		Memories.place(Memories.STREET, street)
		dome.position = Vector3(0, 0, -45) # nowhere further from a camera than it can see
	if street:
		street.visible = on
	for n in _school:
		n.visible = not on
	sky.current_time = 17.1 if on else 9.0
	sky.sky.exposure = 0.75 if on else 1.5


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


func _build_zone(zone: String, info: Dictionary, into: Node3D) -> void:
	var root: Node3D = (load("res://assets/models/%s.glb" % zone) as PackedScene).instantiate()
	root.name = zone
	into.add_child(root)
	for mi: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in mi.mesh.get_surface_count():
			var n := mi.mesh.surface_get_material(i).resource_name
			var d: Dictionary = info[n]
			var t: Array = d.tint
			var tint := Vector3(t[0], t[1], t[2])
			if zone == "class" and n == "curtain": # Memories hangs better ones
				var none := StandardMaterial3D.new()
				none.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				none.albedo_color.a = 0.0
				mi.set_surface_override_material(i, none)
				continue
			if zone == "class": # beige tops on dark blue frames, as in the video
				if n == "steel":
					tint = Vector3(0.055, 0.095, 0.24)
					d = d.duplicate()
					d.metal = 0.0
				elif n == "oak":
					tint *= Vector3(1.12, 1.05, 0.98)
			var p := {"light_tex": load(LIGHT + "lm_%s.png" % zone), "light_scale": 6.0 if zone == "outside" else 2.0, "expo": Look.EXPO[zone], "rough": d.rough, "metal": d.metal}
			if d.tex != null and d.tex != "cloth_n":
				p.albedo_tex = Look.texture(d.tex)
				if not d.tex in ["atlas", "posters", "oak", "ply"]:
					tint *= 2.9
			var bumps := {"wall": 0.25, "floor": 0.12, "oak": 0.35, "plaster": 0.5, "cloth_n": 0.5, "cobble": 0.8}
			if d.tex != null and bumps.has(d.tex):
				p.bump_tex = Look.texture(d.tex if d.tex == "cloth_n" else d.tex + "_n")
				p.bump = bumps[d.tex]
			if not Actor.cartoon and d.tex != null and PHOTO.has(d.tex): # photographed materials, and years of use
				var k: Array = PHOTO[d.tex]
				p.albedo_tex = load("res://assets/textures/real/%s.jpg" % k[0])
				p.bump_tex = load("res://assets/textures/real/%s_n.jpg" % k[0])
				p.bump = k[1]
				if k[2] is Vector3:
					tint = k[2]
				else:
					tint *= k[2]
				p.worn = k[3]
				p.wear_tex = load("res://assets/textures/real/wear.png")
			if n in ["grass", "soilg"] and not Actor.cartoon:
				p.albedo_tex = load("res://assets/textures/real/grass.jpg")
				p.grid = 0.45
				tint = Vector3(0.60, 0.70, 0.42)
			if n == "lamp":
				p.glow = 3.2
			elif float(d.get("glow", 0.0)) > 0.0:
				p.glow = float(d.glow)
				p.glow_col = tint
				if zone == "street" and not Actor.cartoon and n.begins_with("glow_"):
					p.shop = 1.0
					p.shop_tex = load("res://assets/textures/real/shops.jpg")
			p.tint = tint
			if zone == "street":
				p.open_sky = 1.0
				p.air = Vector3(0.75, 0.52, 0.50)
				if not Actor.cartoon:
					p.calm = 0.45
				if n == "stone":
					p.masonry = 1.0
					if not Actor.cartoon:
						p.photo = 1.0
						p.albedo_tex = load("res://assets/textures/real/stone.jpg")
						p.bump_tex = load("res://assets/textures/real/stone_n.jpg")
						p.tint = Vector3(0.98, 1.02, 1.06)
					p.tower = Look.STREET + Vector3(-5.6, 10.0, -47.6)
			elif zone == "outside":
				p.open_sky = 1.0
				if n == "window_dark":
					p.rough = 0.05
					p.metal = 0.35
					if not Actor.cartoon:
						p.mirror = 1.0
						p.shop_tex = load("res://assets/textures/real/houses.png")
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
	for x: Array in [[5.2, 16.2], [-14.2, -5.2]]: # the front of the school where there is no room behind it
		_box(body, Vector3(x[0], 0, 7.0), Vector3(x[1], 3.2, 7.2))
	_box(body, Vector3(-40, -1, -20), Vector3(40, 0, 45))


func _box(body: StaticBody3D, a: Vector3, b: Vector3) -> void:
	var s := CollisionShape3D.new()
	var q := BoxShape3D.new()
	q.size = (b - a).abs().max(Vector3.ONE * 0.02)
	s.shape = q
	s.position = (a + b) / 2.0
	body.add_child(s)


func _build_trees(list: Array) -> void:
	var real := not Actor.cartoon
	var leaf := Look.material("leaf", {"tex": Look.texture("real/crown" if real else "leaves"), "expo": 0.50 if real else 0.62, "sway": 0.6 if real else 1.0})
	var bark: Material = Look.material("baked", {"albedo_tex": Look.texture("real/bark"), "tint": Vector3(1.5, 1.4, 1.3), "light_scale": 1.1, "expo": 0.62, "open_sky": 1.0}) if real else Props._material("bark")
	var scan: Mesh = null
	if real:
		var root: Node = (load("res://assets/models/real/tree.glb") as PackedScene).instantiate()
		scan = (root.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		root.free()
	for v in 3:
		var of := list.filter(func(t: Array) -> bool: return int(t[3]) == v)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = scan if real else Props.mesh("tree%d" % v)
		mm.instance_count = of.size()
		for i in of.size():
			var t: Array = of[i]
			var size: float = t[2] * ([1.42, 1.5, 1.34][v] if real else 1.0)
			mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, t[0] * 1.7).scaled(Vector3(size, size * (0.94 + 0.05 * (i % 3)) if real else size, size)), at(t[0], t[1], -0.03)))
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
	if not Actor.cartoon:
		look.grass_tex = load("res://assets/textures/real/grass.jpg")
		look.photo = 1.0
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
	if not Actor.cartoon:
		var ring := MeshInstance3D.new()
		var c := CylinderMesh.new()
		c.top_radius = 62.0
		c.bottom_radius = 62.0
		c.height = 110.0
		c.radial_segments = 48
		c.rings = 1
		c.cap_top = false
		c.cap_bottom = false
		ring.mesh = c
		ring.position = Vector3(4, 40, 12)
		ring.material_override = Look.material("houses", {"tex": load("res://assets/textures/real/houses.png"), "air": Look.AIR})
		ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(ring)
		return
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


func _build_view() -> void:
	view = MeshInstance3D.new()
	view.name = "View"
	var q := QuadMesh.new()
	q.size = Vector2(60.0, 12.0) # wide enough for looking along the wall
	view.mesh = q
	view.position = Vector3(0.0, 1.6, 7.75)
	view.rotation.y = PI
	view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	view.material_override = Look.material("view", {"tex": load("res://assets/textures/real/yard.jpg")})
	view.visible = false
	add_child(view)


func _process(_dt: float) -> void:
	if view == null:
		return
	var c := get_viewport().get_camera_3d()
	if c == null:
		return
	var p := c.global_position
	var inside := not (street and street.visible) and p.x > -5.1 and p.x < 5.1 and p.z > -0.1 and p.z < 7.1 and p.y < 3.4
	if view.visible != inside:
		view.visible = inside
