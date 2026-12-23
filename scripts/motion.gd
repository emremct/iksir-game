class_name Motion
extends RefCounted
## Movements of real people, made for the skeleton of the cast by art/motion.py.

static var clips := {} ## name -> {n, len, loop, v, q: Array of frames, each an Array[Quaternion], hip: PackedVector3Array}
static var bones: Array = []
static var fps := 20.0


static func ready() -> void:
	if not clips.is_empty():
		return
	var d: Dictionary = (load("res://assets/motion/clips.json") as JSON).data
	var raw := Marshalls.base64_to_raw(d.data)
	bones = d.bones
	fps = d.fps
	var m := bones.size()
	for name: String in d.clips:
		var c: Dictionary = d.clips[name]
		var o: int = c.at
		var frames := []
		var hip := PackedVector3Array()
		for f in int(c.n):
			var row: Array[Quaternion] = []
			for b in m:
				row.append(Quaternion(raw.decode_s16(o) / 32767.0, raw.decode_s16(o + 2) / 32767.0, raw.decode_s16(o + 4) / 32767.0, raw.decode_s16(o + 6) / 32767.0).normalized())
				o += 8
			frames.append(row)
			hip.append(Vector3(raw.decode_s16(o), raw.decode_s16(o + 2), raw.decode_s16(o + 4)) / 32767.0 * 2.0)
			o += 6
		clips[name] = {"n": int(c.n), "len": float(c.len), "loop": bool(c.loop), "v": float(c.v), "q": frames, "hip": hip}


static func length(clip: String) -> float:
	return clips[clip].len


## Two frames of a clip and how far it is between them, at a time in seconds.
static func at(clip: String, t: float) -> Array:
	var c: Dictionary = clips[clip]
	var p: float = (fposmod(t, c.len) if c.loop else clampf(t, 0.0, c.len)) / c.len * (c.n - 1)
	var i: int = mini(int(p), c.n - 2)
	return [c.q[i], c.q[i + 1], p - i, c.hip[i].lerp(c.hip[i + 1], p - i)]
