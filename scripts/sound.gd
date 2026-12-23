extends Node
## Plays the music, the voices and the effects. Autoload: Sound.

const DIR := "res://assets/audio/"

var lines := {} ## voice.json: id -> who, text, dur, env
var music_on := true:
	set(v):
		music_on = v
		_music_level()
var _music: Array[AudioStreamPlayer] = []
var _now := 0
var _song := ""
var _voice: AudioStreamPlayer
var _pool: Array[AudioStreamPlayer] = []
var _loops := {}
var _tween: Tween
var _duck := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for b in ["Music", "Voice", "Fx", "Tape"]:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, b)
	lines = (load("res://assets/voice/voice.json") as JSON).data
	for i in 2:
		_music.append(_player("Music"))
	_voice = _player("Voice")
	for i in 10:
		_pool.append(_player("Fx"))


func _player(bus: String) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = bus
	add_child(p)
	return p


func _process(delta: float) -> void:
	_duck = move_toward(_duck, 1.0 if _voice.playing else 0.0, delta * 4.0)
	_music_level()


func _music_level() -> void:
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Music"), -9.0 - 7.0 * _duck if music_on else -80.0)
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Tape"), -6.0 - 7.0 * _duck)


## `tape` songs belong to a game and play even when the music is switched off.
func music(song: String, fade := 1.2, from := 0.0, tape := false) -> void:
	if song == _song:
		return
	_song = song
	if _tween:
		_tween.kill()
	_tween = create_tween().set_parallel()
	var old := _music[_now]
	_now = 1 - _now
	var new := _music[_now]
	if old.playing:
		_tween.tween_property(old, "volume_db", -50.0, fade)
		_tween.tween_callback(old.stop).set_delay(fade)
	if song != "":
		new.stream = load(DIR + song + ".ogg")
		new.bus = "Tape" if tape else "Music"
		new.volume_db = -30.0 if fade > 0.1 else 0.0
		new.play(from)
		_tween.tween_property(new, "volume_db", 0.0, fade * 0.7)


## Background sound of a place, "" for none.
func ambience(kind: String) -> void:
	for k in ["birds", "murmur", "static", "sea", "class", "yard", "street"]:
		var on: bool = k == kind
		if on and not _loops.has(k):
			_loops[k] = _player("Fx")
			_loops[k].stream = load(DIR + k + ".ogg")
			_loops[k].volume_db = -40.0
			_loops[k].play()
		if _loops.has(k):
			create_tween().tween_property(_loops[k], "volume_db", -9.0 if on else -60.0, 1.0)


## Seconds into the song that is playing, as it is heard.
func song_time() -> float:
	var p := _music[_now]
	if not p.playing:
		return 0.0
	return p.get_playback_position() + AudioServer.get_time_since_last_mix() - AudioServer.get_output_latency()


func song_volume(db: float) -> void:
	if _tween:
		_tween.kill()
	_music[_now].volume_db = db


func fx(name_: String, db := 0.0, pitch := 1.0) -> AudioStreamPlayer:
	for p in _pool:
		if not p.playing:
			p.stream = load(DIR + name_ + ".ogg")
			p.volume_db = db
			p.pitch_scale = pitch
			p.play()
			return p
	return null


func step(_who: Node3D, squeaky: bool, loud: float) -> void:
	var tiles := Look.zone_at(_who.global_position) in ["hall", "class", "kantin"]
	fx(("squeak%d" % (randi() % 3)) if squeaky else (("step_tile%d" if tiles else "step%d") % (randi() % 4)), linear_to_db(loud) - 6.0, randf_range(0.92, 1.1))
	if randi() % 3 == 0:
		fx("cloth%d" % (randi() % 3), linear_to_db(loud) - 8.0, randf_range(0.9, 1.1))


func say(id: String) -> float:
	_voice.stream = load("res://assets/voice/%s.ogg" % id)
	_voice.play()
	return lines[id].dur


func hush() -> void:
	_voice.stop()
