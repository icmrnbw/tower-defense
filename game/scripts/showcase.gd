class_name Showcase
extends RefCounted
## Staged battles for screenshots and clips: towers and monsters on request, unlimited gold.
## godot res://scenes/main.tscn -- --level=level_12 --showcase --towers=silo:5b,venom:4b
##   --enemies=scuttler*12,brute*3 --nuke_at=5 --select_at=8 --shots=DIR --shot_times=4,6.2 --quit_at=9

var game: Node
var opts: Dictionary = {}
var elapsed := 0.0
var spawned := 0.0
var queue: Array = []
var shot_times: Array = []
var _finishing := false


func _init(game_ref: Node) -> void:
	game = game_ref
	for arg in OS.get_cmdline_user_args():
		opts[arg.get_slice("=", 0).trim_prefix("--")] = arg.get_slice("=", 1) if "=" in arg else "1"
	game.gold = 99999
	game.lives = int(opts.get("lives", "999"))
	game.nuke_charge = float(opts.get("charge", "1.0"))
	game.available_towers = Data.towers.keys()
	for t in String(opts.get("shot_times", "")).split(",", false):
		shot_times.append(float(t))
	for e in String(opts.get("enemies", "scuttler*10")).split(",", false):
		for i in (int(e.get_slice("*", 1)) if "*" in e else 1):
			queue.append(e.get_slice("*", 0))
	if opts.has("shuffle"):
		queue.shuffle()


func tick(delta: float) -> void:
	if elapsed == 0.0:
		_build()
	elapsed += delta
	# draw only the last few frames before a shot: far faster without a GPU. Needs --fixed-fps,
	# and would have to go if the game ever used GPU particles.
	if not opts.has("film"):
		RenderingServer.render_loop_enabled = _finishing or (not shot_times.is_empty() and elapsed >= shot_times[0] - 0.17)
	spawned -= delta
	if elapsed > float(opts.get("start", "0.5")) and spawned <= 0.0 and not queue.is_empty():
		spawned = float(opts.get("interval", "0.45"))
		game.wave_index = maxi(game.wave_index, 0)
		var id: String = queue.pop_front()
		var lane: int = queue.size() % game.paths.size()
		if Data.enemies[id].get("flying", false):
			game.spawn_enemy_at(id, game.air_paths[0], 0, float(opts.get("from", "60")), float(opts.get("hp", "1")))
		else:
			game.spawn_enemy_at(id, game.paths[lane], lane, float(opts.get("from", "60")), float(opts.get("hp", "1")))
		if opts.get("loop", "") != "":
			queue.append(id)
	if _once("nuke_at"):
		game.nuke_charge = 1.0
		game.launch_strike(_crowd())
	if _once("aim_at"):
		game.toggle_nuke_aim()
		game.aim_pos = _crowd()
	if _once("select_at"):
		game.select_pad(int(opts.get("select", "0")))
	if _once("upgrade_at"):
		for t in game.tower_layer.get_children():
			if not t.next_states().is_empty():
				game.upgrade(t.pad_index, t.next_states()[0])
	if _once("back_at"):
		game.get_tree().root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	if _once("boss_at"):
		game.hud.boss_intro(String(opts.get("boss", "iron_beetle")))
	if _once("win_at"):
		_finishing = true
		RenderingServer.render_loop_enabled = true
		game._end(opts.get("win", "1") == "1")
		_shoot.call_deferred(2.2)
	if not shot_times.is_empty() and elapsed >= shot_times[0]:
		_save(shot_times.pop_front())
	if elapsed >= float(opts.get("quit_at", "10")):
		game.get_tree().quit()


func _once(key: String) -> bool:
	if opts.has(key) and elapsed >= float(opts[key]):
		opts.erase(key)
		return true
	return false


func _crowd() -> Vector2:
	var best := Vector2(640, 360)
	var most := 0
	for e in game.get_tree().get_nodes_in_group("enemies"):
		var n: int = game.enemies_near(e.position, 120.0).size()
		if n > most:
			most = n
			best = e.position
	return best


func _build() -> void:
	var pad := 0
	for t in String(opts.get("towers", "")).split(",", false):
		var at := int(t.get_slice("@", 1)) if "@" in t else pad
		t = t.get_slice("@", 0)
		if at < game.pads.size() and game.build(at, t.get_slice(":", 0)):
			var state := t.get_slice(":", 1) if ":" in t else "1"
			for s in {"1": [], "2": ["2"], "3": ["2", "3"], "4a": ["2", "3", "4a"], "4b": ["2", "3", "4b"], "5a": ["2", "3", "4a", "5a"], "5b": ["2", "3", "4b", "5b"]}[state]:
				game.tower_at(at).upgrade(s)
			game.tower_at(at).upgrade_age = 99.0
		pad = at + 1


func _shoot(wait: float) -> void:
	await game.get_tree().create_timer(wait).timeout
	_save(999.0)
	game.get_tree().quit()


func _save(time: float) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = game.get_viewport().get_texture().get_image()
	img.save_png(String(opts.get("shots", "/tmp")).path_join("%s%s_%06.2f.png" % [opts.get("name", ""), Data.current_level, time]))


func on_leak(_e: Enemy) -> void:
	pass


func finish() -> void:
	pass
