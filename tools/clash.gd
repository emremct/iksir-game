extends Node
## Plays one chapter with the bot and looks for people who go through walls, furniture or each other: -- out_prefix chapter [scale=4] [secs=50]
## Prints one line for each fault and keeps a picture of the first ones that the camera could see.

const LAYER := 1 << 19
const LIMBS := [["hips", "chest"], ["chest", "head"], ["chest", "uarmL"], ["chest", "uarmR"], ["uarmL", "farmL"], ["uarmR", "farmR"], ["farmL", "handL"], ["farmR", "handR"], ["thighL", "shinL"], ["thighR", "shinR"], ["shinL", "footL"], ["shinR", "footR"]]
const SKIP := ["View", "Terrain", "Sky", "Rays", "ray", "Water"]

const SPOTS := [[-13, 15, -2.8, -1.0], [-13, 15, -2.8, -1.0], [4.4, 11.6, -1.6, -1.0], [-3.2, 4.4, 4.4, 4.45], [0.65, 0.95, 1.0, 6.2], [17.0, 21.8, 0.5, 3.0], [-12.0, 14.0, 8.9, 14.0]]

var g: Game
var found := {}
var shots := 0
var out := ""


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	var ch := int(a[1])
	var scale_ := 4.0
	var secs := 50.0
	for q in a:
		if q.begins_with("scale="):
			scale_ = float(q.substr(6))
		if q.begins_with("secs="):
			secs = float(q.substr(5))
	g = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	g.saving = false
	add_child(g)
	await get_tree().create_timer(1.0).timeout
	g.ui.chosen.emit("ch%d" % ch)
	while g.reached != ch:
		await get_tree().process_frame
	await get_tree().create_timer(0.3).timeout
	_solid(g.world)
	Engine.time_scale = scale_
	var t0 := Time.get_ticks_msec()
	var roam := "roam" in a ## walks into walls and people instead of playing
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var left := 0.0
	while roam and Time.get_ticks_msec() - t0 < secs * 1000.0:
		await get_tree().process_frame
		if not g.player.enabled:
			g.skipping = g.in_scene
			continue
		g.skipping = false
		left -= get_process_delta_time()
		if left <= 0.0:
			left = 2.2
			var spot: Array = SPOTS[rng.randi() % SPOTS.size()]
			g.player.put(Vector3(rng.randf_range(spot[0], spot[1]), 0, rng.randf_range(spot[2], spot[3])), rng.randf_range(-PI, PI))
			g.ui.auto_stick = Vector2.from_angle(rng.randf_range(-PI, PI)) * (0.6 if rng.randf() < 0.5 else 1.0)
			await get_tree().physics_frame
			await get_tree().process_frame
		await _look()
		var cam := get_viewport().get_camera_3d().global_position
		var head: Vector3 = g.player.global_position + Vector3(0, 1.42, 0)
		var q := PhysicsRayQueryParameters3D.create(head, cam, LAYER)
		q.hit_back_faces = true
		var h := g.get_world_3d().direct_space_state.intersect_ray(q)
		if h and left < 1.8:
			await _note("camera behind %s" % (h.collider as Node).get_meta("what"), g.player.actor, h.position, get_viewport().get_camera_3d())
	while not roam and g.reached == ch and not g.finished and Time.get_ticks_msec() - t0 < secs * 1000.0:
		await get_tree().process_frame
		Bot.tick(g)
		await _look()
	var keys := found.keys()
	keys.sort()
	for k in keys:
		var f: Dictionary = found[k]
		print("CLASH ch%d %s | %d frames%s | pose %s at %s hit %s%s" % [ch, k, f.n, " SEEN" if f.seen else "", f.pose, f.at, f.hit, (" picture %d" % f.shot) if f.shot >= 0 else ""])
	print("CLASH ch%d done in %.0f s, next chapter %s" % [ch, (Time.get_ticks_msec() - t0) / 1000.0, g.reached != ch or g.finished])
	get_tree().quit()


func _solid(root: Node) -> void:
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null or not m.is_visible_in_tree():
			continue
		if SKIP.any(func(s: String) -> bool: return String(m.get_path()).contains(s)) or m.get_aabb().size.length() > 400.0 or m.mesh is CylinderMesh or m.mesh is SphereMesh:
			continue
		var over := m.material_override as ShaderMaterial
		if over and not over.shader.resource_path.contains("curtain") and not over.shader.resource_path.contains("cloth") and not over.shader.resource_path.contains("baked"): # beams of light, glass, water
			continue
		for i in m.mesh.get_surface_count():
			var kind := m.mesh.surface_get_material(i)
			if kind and kind.resource_name.begins_with("cush"): # soft
				continue
			var arr := m.mesh.surface_get_arrays(i)
			var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] else PackedInt32Array()
			var faces := PackedVector3Array()
			if idx.is_empty():
				faces = v
			else:
				faces.resize(idx.size())
				for k in idx.size():
					faces[k] = v[idx[k]]
			if faces.size() < 3:
				continue
			var shape := ConcavePolygonShape3D.new()
			shape.backface_collision = true
			shape.set_faces(m.global_transform * faces)
			var b := StaticBody3D.new()
			b.collision_layer = LAYER
			b.collision_mask = 0
			var c := CollisionShape3D.new()
			c.shape = shape
			b.add_child(c)
			var mat := m.mesh.surface_get_material(i)
			b.set_meta("what", "%s/%s" % [m.name, mat.resource_name if mat else "?"])
			add_child(b)


func _look() -> void:
	var space := g.get_world_3d().direct_space_state
	var cam := get_viewport().get_camera_3d()
	var people: Array[Actor] = []
	for a: Actor in g.find_children("*", "Actor", true, false):
		if a.is_visible_in_tree() and a.vanish <= 0.0:
			people.append(a)
	for a in people:
		var at := {}
		for b: String in ["hips", "chest", "head", "uarmL", "uarmR", "farmL", "farmR", "handL", "handR", "thighL", "thighR", "shinL", "shinR", "footL", "footR"]:
			at[b] = a.skel.global_transform * a.skel.get_bone_global_pose(a._bone[b]).origin
		var rays := []
		for l: Array in LIMBS:
			rays.append([l[1], at[l[0]], at[l[1]]])
		var f := a.global_basis.z.normalized()
		var s := a.global_basis.x.normalized()
		for b: Array in [["chest", 0.10, 0.16], ["hips", 0.08, 0.13]]:
			rays.append([b[0] + " front", at[b[0]], at[b[0]] + f * b[1]])
			rays.append([b[0] + " back", at[b[0]], at[b[0]] - f * b[1]])
			rays.append([b[0] + " side", at[b[0]], at[b[0]] + s * b[2]])
			rays.append([b[0] + " side", at[b[0]], at[b[0]] - s * b[2]])
		for r: Array in rays:
			var q := PhysicsRayQueryParameters3D.create(r[1], r[2], LAYER)
			q.hit_back_faces = true
			var h := space.intersect_ray(q)
			if h:
				await _note("%s %s in %s" % [a.who, r[0], (h.collider as Node).get_meta("what")], a, h.position, cam)
		for o in people:
			if o.who > a.who:
				var p: Vector3 = o.skel.global_transform * o.skel.get_bone_global_pose(o._bone.chest).origin
				if Vector2(p.x - at.chest.x, p.z - at.chest.z).length() < 0.33 and absf(p.y - at.chest.y) < 0.8:
					await _note("%s inside %s" % [a.who, o.who], a, p, cam)


func _note(k: String, a: Actor, p: Vector3, cam: Camera3D) -> void:
	var seen := cam != null and cam.is_position_in_frustum(p) and cam.global_position.distance_to(p) < 14.0
	if not found.has(k):
		found[k] = {"n": 0, "seen": false, "pose": a._pose, "at": Vector3(a.global_position.snappedf(0.01)), "shot": -1, "hit": p.snappedf(0.01)}
	var f: Dictionary = found[k]
	f.n += 1
	if seen and not f.seen:
		f.seen = true
	if f.seen and f.n >= 4 and f.shot < 0 and seen and shots < 12:
		f.shot = shots
		shots += 1
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s_%02d.jpg" % [out, f.shot], 0.85)
