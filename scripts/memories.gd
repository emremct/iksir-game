class_name Memories
extends RefCounted
## The things of 2006: bags, coats, a payphone, a telly on wheels, cats, taxis. Small models from props2006.glb and where they stand.

const H := PI / 2
## name, place, yaw, and (for what one can walk into) half width and half depth
const SCHOOL := [
	# classroom
	["bag_b", Vector3(2.98, 0, 4.22), -H + 0.35], ["bag_a", Vector3(-0.46, 0, 4.42), -H - 0.3], ["bag_c", Vector3(-1.86, 0, 2.55), -H + 0.2], ["bag_a", Vector3(1.75, 0, 2.28), -H + 0.5],
	["coat_a", Vector3(-2.17, 0.79, 0.11), 0.0], ["coat_b", Vector3(-1.33, 0.75, 0.12), 0.05], ["coat_a", Vector3(-0.77, 0.79, 0.11), -0.04],
	["tvcart", Vector3(-4.45, 0, 6.60), H + 0.35, 0.4, 0.35], ["globe", Vector3(-4.12, 0.876, 5.36), 1.2],
	["testbooks", Vector3(-0.36, 0.737, 1.74), -H + 0.2], ["notebook_open", Vector3(1.42, 0.737, 3.86), H], ["testbooks", Vector3(-2.18, 0.737, 3.30), H - 0.3], ["notebook_open", Vector3(-2.16, 0.737, 3.92), H + 0.1],
	["eraser_sponge", Vector3(-4.92, 0.985, 4.85), H], ["phone", Vector3(2.76, 0.741, 5.02), 2.0], ["keys", Vector3(2.72, 0.741, 4.66), 0.6], ["taso", Vector3(2.76, 0.741, 6.52), 0.3],
	["camera2006", Vector3(3.62, 0.95, 6.94), PI - 0.3], ["cdpile", Vector3(3.18, 0.95, 6.93), PI], ["discman", Vector3(2.62, 0.95, 6.92), PI + 0.2], ["magpile", Vector3(4.16, 0.45, 5.0), -H, 0.25, 0.25],
	# corridor
	["payphone", Vector3(-7.45, 1.02, -0.41), PI], ["noticeboard2006", Vector3(14.6, 1.22, -0.225), PI], ["sebil", Vector3(-1.15, 0, -0.45), PI, 0.74, 0.25], ["trashbin", Vector3(-2.35, 0, -0.45), 0.0, 0.18, 0.18],
	["bag_c", Vector3(-11.6, 0.46, -0.45), PI + 0.3], ["globe", Vector3(-9.9, 0.767, 2.75), 0.4], ["tea", Vector3(-9.05, 0.767, 2.72), 0.2], ["phone_flip", Vector3(-8.8, 0.767, 3.0), 0.9],
	["desk", Vector3(-13.25, 0, -2.75), 0.0, 0.6, 0.27], ["bench2", Vector3(-13.25, 0.76, -2.75), PI],
	# canteen
	["fridge", Vector3(16.56, 0, 0.80), H, 0.33, 0.33], ["snackrack", Vector3(22.05, 0, 3.55), -H - 0.35, 0.3, 0.3], ["toaster", Vector3(22.50, 1.05, 1.02), -H], ["tea", Vector3(18.05, 0.75, 3.66), 0.5], ["simit", Vector3(18.32, 0.752, 3.50), 0.2], ["tea", Vector3(20.52, 0.75, 4.52), 1.5], ["kontor", Vector3(20.28, 0.752, 4.70), 0.7],
	["simit", Vector3(22.42, 1.052, -1.30), 0.0], ["simit", Vector3(22.55, 1.052, -1.44), 0.8],
	# yard
	["cat_sit", Vector3(2.75, 0, 9.75), 0.2], ["catcorner", Vector3(11.35, 0.466, 10.62), 0.3], ["car_sedan", Vector3(23.0, 0, 9.55), H + 0.04, 2.2, 0.9], ["aircon", Vector3(9.10, 3.35, 7.40), 0.0], ["aircon", Vector3(-1.58, 3.72, 7.40), 0.0], ["dish", Vector3(12.0, 7.04, 6.7), 0.4], ["dish", Vector3(3.4, 7.04, 6.6), 0.5], ["bag_b", Vector3(-8.55, 0.466, 10.60), 0.2],
]
const STREET := [
	["taxi", Vector3(7.6, 0, 3.9), H - 0.06], ["car_sedan", Vector3(13.4, 0, 3.9), H],
	["cat_sit", Vector3(-1.55, 10.0, -50.05), 1.86], ["catcorner", Vector3(2.4, 10.0, -46.2), 0.4],
	["netcafe", Vector3(-4.62, 14.35, -61.0), 0.0], ["netcafe", Vector3(-4.62, 14.35, -61.13), PI], ["kaset", Vector3(4.85, 14.55, -66.5), 0.0], ["kaset", Vector3(4.85, 14.55, -66.63), PI], ["atari", Vector3(-4.85, 14.5, -73.0), 0.0], ["atari", Vector3(-4.85, 14.5, -73.13), PI], ["netcafe", Vector3(4.60, 14.5, -84.0), 0.0], ["netcafe", Vector3(4.60, 14.5, -84.13), PI], ["kaset", Vector3(-4.85, 14.55, -90.0), 0.0], ["kaset", Vector3(-4.85, 14.55, -90.13), PI],
	["chestnutcart", Vector3(3.55, 11.0, -91.5), -H + 0.5], ["phonebox", Vector3(-4.75, 11.0, -87.6), H],
	["taxi", Vector3(9.4, 11.0, -110.5), H + 0.15], ["taxi", Vector3(-10.6, 11.0, -112.5), -H - 0.1], ["minibus", Vector3(5.6, 11.0, -121.0), H - 0.1], ["car_sedan", Vector3(-4.6, 11.0, -122.5), -H],
	["dish", Vector3(5.1, 13.8, -57.6), -0.6], ["aircon", Vector3(5.32, 14.4, -70.0), -H], ["aircon", Vector3(-5.32, 14.5, -66.0), H],
]
const NEON := ["netcafe", "kaset", "atari"]


static func place(list: Array, into: Node3D) -> void:
	for d: Array in list:
		var n := Props.make(d[0])
		into.add_child(n)
		n.position = d[1]
		n.rotation.y = d[2]
		Props.light(n)
		var big := (n.get_child(0) as MeshInstance3D).mesh.get_aabb().get_longest_axis_size()
		(n.get_child(0) as MeshInstance3D).visibility_range_end = clampf(big * 45.0, 7.0, 90.0)
		if d.size() > 3:
			var b := StaticBody3D.new()
			b.collision_layer = 1
			var s := CollisionShape3D.new()
			var q := BoxShape3D.new()
			q.size = Vector3(d[3] * 2.0, 1.6, d[4] * 2.0)
			s.shape = q
			s.position.y = 0.8
			b.add_child(s)
			n.add_child(b)


## Curtains of thin yellowed cloth, with real folds.
static func curtains(into: Node3D) -> void:
	for w: Array in [[-4.3, -2.0], [-1.15, 1.15], [2.0, 4.3]]:
		for side in 2:
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			var x0: float = w[0] - 0.34 if side == 0 else w[1] - 0.14
			for i in 48:
				for j in 5:
					for k: Array in [[0, 0], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1]]:
						var u: float = (i + k[0]) / 48.0
						var v: float = (j + k[1]) / 5.0
						var wave := u * TAU * 5.5 + sin(v * 3.0 + side) * 0.35
						var deep := lerpf(0.022, 0.036, v)
						var tight := lerpf(0.88, 1.0, v)
						var fold := cos(wave)
						st.set_uv(Vector2(0.3, 0.0))
						st.set_uv2(Vector2(u * 0.9, v * 1.9))
						st.set_color(Color(0.86, 0.78, 0.60, 0.74 + 0.26 * smoothstep(-1.0, 0.3, -fold)))
						st.set_normal(Vector3(-sin(wave) * 0.72, 0.0, -1.0).normalized())
						st.add_vertex(Vector3(x0 + 0.24 + (u - 0.5) * 0.48 * tight, 2.81 - v * 1.98, 6.815 + fold * deep))
			var mi := MeshInstance3D.new()
			mi.mesh = st.commit()
			var m := Look.material("actor", {"fine": 0.0, "expo": Look.EXPO["class"]})
			var l := Look.light_at(Vector3(clampf(x0 + 0.24, -4.4, 4.4), 0, 6.3))
			m.set_shader_parameter("light_direct", Vector3.ZERO)
			m.set_shader_parameter("light_soft", (l[1] as Vector3) * 1.25)
			mi.material_override = m
			mi.visibility_range_begin = 1.35 # the camera sometimes stands in a curtain
			into.add_child(mi)


## Sunlight in the dust of the classroom.
static func rays(into: Node3D) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var run := -Look.SUN / Look.SUN.y * 2.7
	for w: Array in [[-4.3, -2.0], [-1.15, 1.15], [2.0, 4.3]]:
		for i in 6:
			var x: float = lerpf(w[0] + 0.1, w[1] - 0.1, i / 5.0)
			var a := Vector3(x, 0.98, 6.82)
			var b := Vector3(x, 2.62, 6.82)
			var q := [[a, Vector2(0, 0)], [b, Vector2(0, 1)], [b + run, Vector2(1, 1)], [a + run, Vector2(1, 0)]]
			var n := (b - a).cross(run).normalized()
			for k: int in [0, 1, 2, 0, 2, 3]:
				st.set_uv(q[k][1])
				st.set_normal(n)
				st.add_vertex(q[k][0])
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = Look.material("ray", {"power": 0.050})
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	into.add_child(mi)
	var p := CPUParticles3D.new()
	p.amount = 60
	p.lifetime = 11.0
	p.preprocess = 11.0
	p.position = Vector3(0.6, 1.5, 4.4)
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(4.2, 1.3, 2.4)
	p.gravity = Vector3.ZERO
	p.direction = Vector3(-0.4, 0.3, -0.2)
	p.spread = 70.0
	p.initial_velocity_min = 0.02
	p.initial_velocity_max = 0.07
	var q2 := QuadMesh.new()
	q2.size = Vector2.ONE * 0.011
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.vertex_color_use_as_albedo = true
	m.albedo_color = Color(1.0, 0.85, 0.6, 0.5)
	var gt := GradientTexture2D.new()
	gt.width = 16
	gt.height = 16
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5)
	gt.fill_to = Vector2(0.5, 0.0)
	var gr := Gradient.new()
	gr.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0)])
	gt.gradient = gr
	m.albedo_texture = gt
	q2.material = m
	p.mesh = q2
	var fade := Gradient.new()
	fade.offsets = PackedFloat32Array([0.0, 0.25, 0.75, 1.0])
	fade.colors = PackedColorArray([Color(1, 1, 1, 0), Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)])
	p.color_ramp = fade
	into.add_child(p)
