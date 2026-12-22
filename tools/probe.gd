extends SceneTree
func _init() -> void:
	for p in [Vector3(3,0,20), Vector3(10,0,14), Vector3(2,0,14), Vector3(1.2,0,10.6), Vector3(17.9,0,8.4), Vector3(-3,0,4)]:
		print(p, Look.zone_at(p), Look.light_at(p))
	quit()
