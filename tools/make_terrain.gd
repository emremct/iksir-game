extends Node
## Builds the Terrain3D data: flat under the school, rolling hills around it. Run: godot --path . res://art_tools/make_terrain.tscn


func _ready() -> void:
	var n := FastNoiseLite.new()
	n.seed = 5
	n.frequency = 0.011
	n.fractal_octaves = 4
	var img := Image.create_empty(256, 256, false, Image.FORMAT_RF)
	for y in 256:
		for x in 256:
			var p := Vector2(x - 128, y - 128)
			var d := (Vector2(absf(p.x - 3.5), absf(p.y - 14)) - Vector2(24, 22)).max(Vector2.ZERO).length()
			var k := smoothstep(4.0, 46.0, d)
			var h := -0.05 + k * (3.6 + n.get_noise_2d(p.x, p.y) * 6.0) + smoothstep(50.0, 110.0, d) * 9.0
			img.set_pixel(x, y, Color(h, 0, 0))
	var t := Terrain3D.new()
	add_child(t)
	t.region_size = 128
	t.data.import_images([img, null, null], Vector3(-128, 0, -128), 0.0, 1.0)
	DirAccess.make_dir_recursive_absolute("res://assets/terrain/data")
	t.data.save_directory("res://assets/terrain/data")
	print("regions ", t.data.get_region_locations(), " h ", t.data.get_height(Vector3(0, 0, 0)), " ", t.data.get_height(Vector3(90, 0, 60)))
	get_tree().quit()
