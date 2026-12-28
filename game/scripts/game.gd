extends Node2D
## Runs one level: map, waves, economy, towers, world mechanics and win/lose.
## Command line: `-- --level=level_07` picks a level, `--autotest=auto` lets a bot play headless.

signal changed  # gold, lives, wave or selection changed; the HUD refreshes on it

const DESIGN_SIZE := Vector2(1280, 720)
const PAD_RADIUS := 30.0
const NEXT_WAVE_DELAY := 14.0
const NODE_BONUS := 1.25
const MAP_RECT := Rect2(-200, -60, 1680, 840)  # the baked picture reaches past the 1280x720 play field
const POOL_SHEETS := {"poison": "pool_acid", "fire": "pool_fire", "nuke": "pool_rad"}
const MAX_DECALS := 70
const DECAL_LIFE := 45.0

# the player's own nuclear strike, charged by kills
const STRIKE_RADIUS := 175.0
const STRIKE_PCT := 0.8        # share of max HP taken from ordinary enemies
const STRIKE_BOSS_PCT := 0.12
const STRIKES_PER_LEVEL := 5.0
const STRIKE_START := 0.6

var level: Dictionary = {}
var level_number := 1
var paths: Array[Curve2D] = []
var air_paths: Array[Curve2D] = []
var pads: Array[Vector2] = []
var power_pads: Dictionary = {}
var pad_towers: Array = []
var available_towers: Array = []

# world mechanics
var level_resist: Dictionary = {}
var ice_zones: Array = []
var rifts: Array = []
var sandstorm: Dictionary = {}
var sandstorm_timer := 0.0
var sandstorm_active := 0.0
var range_factor := 1.0
var pools: Array = []
var decals: Array = []          # splats, scorch marks and craters left on the map

var nuke_charge := STRIKE_START
var nuke_need := 1.0            # kill gold that fills the charge once
var aiming_nuke := false
var aim_pos := DESIGN_SIZE * 0.5
var aim_down := false

var gold := 0
var lives := 20
var start_lives := 20
var wave_index := -1
var wave_time := 0.0
var spawn_queue: Array = []
var countdown := -1.0
var alt_counter := 0
var air_counter := 0
var game_over := false
var won := false
var selected_pad := -1
var speed := 1
var elapsed := 0.0

var map_texture: Texture2D
var base_offset := Vector2.ZERO
var shake := 0.0
var word_time := 0.0

var world: Node2D
var ground_layer: Node2D
var ground_fx: Node2D
var tower_layer: Node2D
var enemy_layer: Node2D
var projectile_layer: Node2D
var fx_layer: Node2D
var overlay: Node2D
var ambience: Ambience
var screen_fx: ScreenFx
var last_flash := -99.0
var hud: Hud
var bot: RefCounted  # Bot or Showcase when the game plays itself


func _ready() -> void:
	randomize()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--level="):
			Data.current_level = arg.get_slice("=", 1)
	level = Data.load_level(Data.current_level)
	level_number = int(level.get("number", 1))
	gold = int(level["start_gold"])
	lives = int(level["lives"])
	start_lives = lives
	available_towers = Data.towers_for_level(level_number)
	for i in level["paths"].size():
		var pts: Array = level["paths"][i]
		paths.append(_make_curve(pts))
	for pts in level.get("air_paths", []):
		air_paths.append(_make_curve(pts))
	for i in level["pads"].size():
		var p: Array = level["pads"][i]
		pads.append(Vector2(p[0], p[1]))
		pad_towers.append(null)
		if p.size() > 2 and int(p[2]) == 1:
			power_pads[i] = true
	var mods: Dictionary = level.get("modifiers", {})
	level_resist = mods.get("resist", {})
	ice_zones = mods.get("ice", [])
	rifts = mods.get("rifts", [])
	sandstorm = mods.get("sandstorm", {})
	sandstorm_timer = float(sandstorm.get("interval", 0.0))
	map_texture = load("res://art/maps/%s.webp" % level["id"])
	nuke_need = maxf(_total_kill_gold() / STRIKES_PER_LEVEL, 1.0)

	world = Node2D.new()
	add_child(world)
	world.draw.connect(_draw_map)
	ground_layer = _layer("Ground")
	ground_layer.draw.connect(_draw_ground_fx)
	ground_fx = _layer("GroundFx")
	enemy_layer = _layer("Enemies")
	enemy_layer.y_sort_enabled = true
	tower_layer = _layer("Towers")
	tower_layer.y_sort_enabled = true
	projectile_layer = _layer("Projectiles")
	fx_layer = _layer("Fx")
	ambience = Ambience.new()
	ambience.setup(self, int(level.get("world", 1)))
	world.add_child(ambience)
	overlay = _layer("Overlay")
	overlay.draw.connect(_draw_overlay)

	screen_fx = ScreenFx.new()
	add_child(screen_fx)

	hud = Hud.new()
	add_child(hud)
	hud.setup(self)
	get_viewport().size_changed.connect(_layout)
	_layout()

	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--autotest"):
			bot = Bot.new(self, arg.get_slice("=", 1) if "=" in arg else "auto")
		elif arg == "--showcase":
			bot = Showcase.new(self)
	changed.emit()


func _layer(layer_name: String) -> Node2D:
	var n := Node2D.new()
	n.name = layer_name
	world.add_child(n)
	return n


func _total_kill_gold() -> float:
	var total := 0.0
	for wave in level["waves"]:
		for g in wave["groups"]:
			total += float(Data.enemies[g["enemy"]]["gold"]) * int(g["count"])
	return total


func _make_curve(pts: Array) -> Curve2D:
	var c := Curve2D.new()
	c.bake_interval = 4.0
	for p in pts:
		c.add_point(Vector2(p[0], p[1]))
	return c


func _layout() -> void:
	var size := get_viewport_rect().size
	var s := minf(size.x / DESIGN_SIZE.x, size.y / DESIGN_SIZE.y)
	world.scale = Vector2(s, s)
	base_offset = (size - DESIGN_SIZE * s) * 0.5
	world.position = base_offset
	hud.place_nuke_button()


# ---------------------------------------------------------------- waves

func wave_count() -> int:
	return level["waves"].size()


func can_call_wave() -> bool:
	return not game_over and wave_index < wave_count() - 1 and spawn_queue.is_empty()


func early_bonus() -> int:
	return int(countdown * 2.0) if countdown > 0.0 and wave_index >= 0 else 0


func call_next_wave() -> void:
	if not can_call_wave():
		return
	var bonus := early_bonus()
	if bonus > 0:
		gold += bonus
		hud.flash("+%d gold for calling early!" % bonus)
	wave_index += 1
	wave_time = 0.0
	countdown = -1.0
	var wave: Dictionary = level["waves"][wave_index]
	for g in wave["groups"]:
		for i in int(g["count"]):
			spawn_queue.append({
				"t": float(g.get("delay", 0.0)) + i * float(g.get("interval", 1.0)),
				"enemy": g["enemy"],
				"path": g.get("path", "alt"),
				"air": Data.enemies[g["enemy"]].get("flying", false),
			})
	spawn_queue.sort_custom(func(a, b): return a["t"] < b["t"])
	if wave.get("boss", false):
		hud.boss_intro(wave["groups"][0]["enemy"])
	changed.emit()


func _process(delta: float) -> void:
	_update_shake(delta)
	word_time = maxf(word_time - delta, 0.0)
	if game_over:
		return
	elapsed += delta
	if bot:
		bot.tick(delta)
	_update_world(delta)
	_update_buffs()
	if wave_index >= 0:
		wave_time += delta
	while not spawn_queue.is_empty() and spawn_queue[0]["t"] <= wave_time:
		_spawn(spawn_queue.pop_front())
	if spawn_queue.is_empty() and wave_index >= 0:
		if wave_index < wave_count() - 1:
			if countdown < 0.0:
				countdown = NEXT_WAVE_DELAY
			countdown -= delta
			if countdown <= 0.0:
				countdown = 0.0
				call_next_wave()
		elif get_tree().get_nodes_in_group("enemies").is_empty():
			_end(true)
	hud.tick()


func _spawn(entry: Dictionary) -> void:
	var curve: Curve2D
	var index := 0
	if entry["air"]:
		if air_paths.is_empty():
			air_paths.append(_make_curve([[-40, 360], [1320, 360]]))
		index = air_counter % air_paths.size()
		air_counter += 1
		curve = air_paths[index]
	elif str(entry["path"]) == "alt":
		index = alt_counter % paths.size()
		alt_counter += 1
		curve = paths[index]
	else:
		index = int(entry["path"]) % paths.size()
		curve = paths[index]
	spawn_enemy_at(entry["enemy"], curve, index, 0.0, -1.0)


func hp_mult_now() -> float:
	return float(level.get("hp_mult", 1.0)) * (1.0 + 0.04 * maxi(wave_index, 0))


func spawn_enemy_at(enemy_id: String, curve: Curve2D, index: int, progress: float, mult: float) -> Enemy:
	var e := Enemy.new()
	e.setup(self, enemy_id, mult if mult > 0.0 else hp_mult_now(), curve, index, progress)
	e.died.connect(_on_enemy_died)
	e.leaked.connect(_on_enemy_leaked)
	enemy_layer.add_child(e)
	return e


func _on_enemy_died(e: Enemy) -> void:
	var mult := 1.0
	for t in tower_layer.get_children():
		var tower := t as Tower
		if tower and tower.disabled_time <= 0.0 and tower.stat("gold_mult", 0.0) > 0.0 and tower.position.distance_to(e.position) <= tower.range_px():
			mult = maxf(mult, float(tower.stat("gold_mult")))
	var earned := int(round(e.gold * mult * float(level.get("gold_mult", 1.0))))
	gold += earned
	_charge_nuke(e.gold)
	_death_fx(e)
	if earned > 0:
		flash_text(e.position + Vector2(0, e.top_y() - 4.0), "+%d" % earned, Comic.GOLD, 20 if e.radius < 14.0 else 26)
	changed.emit()


## Blood, acid or ash: what stays on the ground tells how the monster died.
func _death_fx(e: Enemy) -> void:
	var s := clampf(e.radius / 17.0, 0.35, 2.2)
	var ground := e.position + Vector2(0, e.radius * 0.6)
	match e.last_type:
		"poison":
			spawn_fx("acid_splash", ground, s * 0.7)
			add_decal("decal_splat", ground, s, Color("86b814"))
		"fire":
			spawn_fx("smoke", e.center(), s, false, Color.WHITE, 0.3)
			add_decal("decal_splat", ground, s * 0.8, Color("1d1a1c"))
		"energy":
			spawn_fx("zap", e.center(), s)
			spawn_fx("smoke", e.center(), s * 0.7, false, Color.WHITE, 0.2)
		"nuke":
			add_decal("decal_splat", ground, s, Color("1d1a1c"))
		_:
			spawn_fx("splat", e.center(), s * 0.95, false, e.blood.lightened(0.12))
			add_decal("decal_splat", ground, s, e.blood)
	if e.is_boss:
		spawn_explosion(e.center(), 120.0)
		for i in 5:
			spawn_fx("boom", e.center() + Vector2.from_angle(i * 1.3) * e.radius * 1.6, 0.9, false, Color.WHITE, 0.12 + 0.13 * i)
		spawn_word("doom", e.center() + Vector2(0, -90), 260.0)
		shake = maxf(shake, 14.0)


func _on_enemy_leaked(e: Enemy) -> void:
	lives = maxi(lives - e.lives_cost, 0)
	if bot:
		bot.on_leak(e)
	shake = maxf(shake, 3.0 + e.lives_cost)
	hud.hurt(e.lives_cost)
	changed.emit()
	if lives <= 0:
		_end(false)


func stars() -> int:
	if not won:
		return 0
	var ratio := float(lives) / float(start_lives)
	return 3 if ratio >= 0.9 else 2 if ratio >= 0.5 else 1


func _end(victory: bool) -> void:
	if game_over:
		return
	game_over = true
	won = victory
	aiming_nuke = false
	aim_down = false
	deselect()
	if victory:
		Data.record_result(Data.current_level, stars())
	hud.show_end(victory, stars())
	if bot:
		bot.finish()


func restart() -> void:
	get_tree().paused = false
	Engine.time_scale = 1.0
	get_tree().reload_current_scene()


func go_to_level(level_id: String) -> void:
	Data.current_level = level_id
	restart()


func go_to_menu() -> void:
	get_tree().paused = false
	Engine.time_scale = 1.0
	get_tree().change_scene_to_file("res://scenes/menu.tscn")


func set_speed(s: int) -> void:
	speed = s
	Engine.time_scale = float(s)


# ---------------------------------------------------------------- world mechanics

func _update_world(delta: float) -> void:
	if not sandstorm.is_empty() and wave_index >= 0:
		if sandstorm_active > 0.0:
			sandstorm_active -= delta
			if sandstorm_active <= 0.0:
				range_factor = 1.0
				sandstorm_timer = float(sandstorm["interval"])
		else:
			sandstorm_timer -= delta
			if sandstorm_timer <= 0.0:
				sandstorm_active = float(sandstorm["duration"])
				range_factor = float(sandstorm["factor"])
				hud.flash("Sandstorm! Tower range reduced")
	for i in range(decals.size() - 1, -1, -1):
		decals[i]["age"] += delta
		if decals[i]["age"] >= DECAL_LIFE:
			decals.remove_at(i)
	for i in range(pools.size() - 1, -1, -1):
		var p: Dictionary = pools[i]
		p["time"] -= delta
		if p["time"] <= 0.0:
			pools.remove_at(i)
			continue
		var hit := {"damage": p["dps"] * delta, "type": p["type"], "max_pct": float(p.get("pct", 0.0)) * delta, "soft": true}
		if p["shred"] > 0.0:
			hit["shred"] = p["shred"]
		for e in enemies_near(p["pos"], p["radius"]):
			if not e.flying and e.hittable_by_area():
				apply_hit(e, hit)
	if Engine.get_process_frames() % 3 == 0:
		ground_layer.queue_redraw()
	if aiming_nuke or selected_pad >= 0:
		overlay.queue_redraw()


func _update_buffs() -> void:
	var towers := tower_layer.get_children()
	for t in towers:
		t.reset_buffs()
		t.node_bonus = NODE_BONUS if power_pads.has(t.pad_index) else 1.0
	for a in towers:
		if a.kind() != "aura" or a.disabled_time > 0.0:
			continue
		var r: float = a.range_px()
		for t in towers:
			if t == a or t.kind() == "aura" or t.position.distance_to(a.position) > r:
				continue
			t.damage_mult = maxf(t.damage_mult, float(a.stat("damage_mult", 1.0)))
			t.rate_mult = maxf(t.rate_mult, float(a.stat("rate_mult", 1.0)))
			t.range_mult = maxf(t.range_mult, float(a.stat("range_mult", 1.0)))
			t.crit_bonus = maxf(t.crit_bonus, float(a.stat("crit_chance", 0.0)))


func ice_factor(pos: Vector2) -> float:
	for z in ice_zones:
		if pos.distance_to(Vector2(z[0], z[1])) <= float(z[2]):
			return 1.4
	return 1.0


# ---------------------------------------------------------------- queries used by enemies and towers

func enemies_near(pos: Vector2, radius: float) -> Array[Enemy]:
	var out: Array[Enemy] = []
	for n in get_tree().get_nodes_in_group("enemies"):
		var e := n as Enemy
		if e and e.alive and e.position.distance_to(pos) <= radius + e.radius:
			out.append(e)
	return out


func towers_near(pos: Vector2, radius: float) -> Array[Tower]:
	var out: Array[Tower] = []
	for t in tower_layer.get_children():
		if t.position.distance_to(pos) <= radius:
			out.append(t)
	return out


func nearest_tower(pos: Vector2, radius: float) -> Tower:
	var best: Tower = null
	var best_d := radius
	for t in tower_layer.get_children():
		var d: float = t.position.distance_to(pos)
		if d <= best_d and t.disabled_time <= 0.0:
			best_d = d
			best = t
	return best


## Closest point on a ground path to pos, as [curve, path index, progress].
func ground_spot_near(pos: Vector2) -> Array:
	var best: Array = []
	var best_d := INF
	for i in paths.size():
		var off := paths[i].get_closest_offset(pos)
		var d := paths[i].sample_baked(off).distance_to(pos)
		if d < best_d:
			best_d = d
			best = [paths[i], i, off]
	return best


# ---------------------------------------------------------------- combat

func apply_hit(e: Enemy, hit: Dictionary) -> void:
	if not e.alive:
		return
	var dmg: float = hit["damage"]
	if not e.is_boss:
		dmg += e.max_hp * float(hit.get("max_pct", 0.0))
	if e.is_boss and hit.get("boss_pct", 0.0) > 0.0:
		dmg += e.max_hp * float(hit["boss_pct"])
	elif not e.is_boss and hit.get("execute", 0.0) > 0.0 and e.hp_ratio() <= float(hit["execute"]):
		dmg = e.hp + e.shield + 1.0
		flash_text(e.center(), "EXECUTED!", Color(1.0, 0.25, 0.2), 30)
	if hit.get("crit_chance", 0.0) > 0.0 and randf() < float(hit["crit_chance"]):
		dmg *= float(hit.get("crit_mult", 2.0))
		flash_text(e.center() + Vector2(0, -10), "CRIT!", Color(1.0, 0.9, 0.3), 28)
	if hit.get("stun", 0.0) > 0.0:
		e.apply_stun(float(hit["stun"]))
	if hit.get("shred", 0.0) > 0.0:
		e.apply_shred(float(hit["shred"]), 4.0)
	if hit.get("burn_dps", 0.0) > 0.0:
		e.apply_burn(float(hit["burn_dps"]), float(hit["burn_duration"]), hit.get("spread", false))
	if hit.get("poison_dps", 0.0) > 0.0:
		e.apply_poison(float(hit["poison_dps"]), float(hit["poison_duration"]), int(hit.get("max_stacks", 5)), hit.get("spread", false))
	e.take_damage(dmg, String(hit["type"]), hit)


func damage_area(pos: Vector2, radius: float, hit: Dictionary, air: bool, ground: bool) -> void:
	for e in enemies_near(pos, radius):
		if not e.hittable_by_area() or (e.flying and not air) or (not e.flying and not ground):
			continue
		apply_hit(e, hit)


func spawn_projectile(tower: Tower, target: Enemy, volley_index: int, with_pool: bool) -> void:
	var style := String(tower.stat("style", "bolt"))
	if style == "nuke":
		_launch_warhead(tower, target, volley_index)
		return
	var p := Projectile.new()
	p.game = self
	p.target = target
	p.target_pos = target.position
	p.speed = float(tower.stat("projectile_speed", 500.0))
	p.hit = tower.make_hit(tower.damage())
	p.hits_air = tower.hits_air()
	p.hits_ground = tower.hits_ground()
	p.splash = float(tower.stat("splash", 0.0))
	p.pierce = int(tower.stat("pierce", 0))
	p.bomblets = int(tower.stat("bomblets", 0))
	p.bomblet_damage = float(tower.stat("bomblet_damage", 0.0)) * tower.damage_mult * tower.node_bonus
	p.bomblet_splash = float(tower.stat("bomblet_splash", 0.0))
	p.color = Color(tower.def["color"])
	p.size = 0.85 + 0.09 * tower.level_number()
	p.style = "pierce" if p.pierce > 0 else style
	if with_pool:
		p.pool = {"dps": float(tower.stat("pool_dps")) * tower.damage_mult * tower.node_bonus, "radius": float(tower.stat("pool_radius", 40.0)),
				"duration": float(tower.stat("pool_duration", 3.0)), "type": String(tower.def["damage_type"]), "shred": float(tower.stat("shred", 0.0))}
	p.position = tower.muzzle(tower.shot_index + volley_index)
	var dir := (target.center() - p.position).normalized()
	if p.pierce > 0:  # a long barrel can reach past a close target: keep the spear flying outward
		var pivot: Vector2 = tower.position + tower.pivot()
		dir = (target.center() - pivot).normalized()
		p.position = pivot + dir * minf(pivot.distance_to(p.position), maxf(pivot.distance_to(target.center()) - 20.0, 0.0))
	if style == "missile":
		dir = dir.rotated((volley_index % 2 * 2 - 1) * (0.6 + 0.15 * volley_index))
	p.direction = dir
	p.travel_left = tower.range_px() * 1.4
	projectile_layer.add_child(p)


## A silo missile: climbs out of the tower, then dives on the target.
func _launch_warhead(tower: Tower, target: Enemy, volley_index: int) -> void:
	var n := Nuke.new()
	n.game = self
	n.shot = "warhead_big" if tower.state.ends_with("b") else "warhead"
	n.rise = Nuke.RISE
	n.wait = 0.16 * volley_index
	n.start = tower.muzzle(volley_index)
	n.spot = target.position
	if volley_index > 0:  # extra warheads spread along the enemy column
		var spread := float(tower.stat("spread_px", 0.0))
		n.spot += Vector2.from_angle(randf() * TAU) * spread * randf_range(0.5, 1.0)
	else:
		n.target = target
	n.radius = float(tower.stat("splash"))
	n.hits_air = tower.hits_air()
	n.big = bool(tower.stat("big", false))
	n.hit = tower.make_hit(tower.damage())
	n.pool = {"dps": float(tower.stat("pool_dps", 0.0)) * tower.damage_mult * tower.node_bonus, "radius": n.radius * 0.55, "duration": float(tower.stat("pool_duration", 3.0))}
	fx_layer.add_child(n)
	spawn_fx("smoke", n.start + Vector2(-14, 16), 1.1)
	spawn_fx("smoke", n.start + Vector2(14, 18), 1.1)


func spawn_pool(pos: Vector2, radius: float, dps: float, duration: float, dtype: String, pct: float = 0.0, shred: float = 0.0) -> void:
	pools.append({"pos": pos, "radius": radius, "dps": dps, "time": duration, "max_time": duration, "type": dtype, "pct": pct, "shred": shred, "seed": randf() * 5.0})


# ---------------------------------------------------------------- effects

func spawn_fx(sheet: String, pos: Vector2, size: float = 1.0, on_ground: bool = false, tint: Color = Color.WHITE, delay: float = 0.0) -> Fx:
	var fx := Fx.make_sheet(sheet, pos, size, tint, delay)
	(ground_fx if on_ground or fx_layer.get_child_count() > 160 else fx_layer).add_child(fx)
	return fx


func spawn_explosion(pos: Vector2, radius: float) -> void:
	spawn_fx("boom", pos + Vector2(0, -radius * 0.15), radius / 44.0)
	add_decal("decal_splat", pos, radius / 38.0, Color("17141a"))
	if radius >= 45.0:
		shake = maxf(shake, radius * 0.045)
		spawn_word("boom" if radius < 80.0 else "krak", pos + Vector2(randf_range(-24, 24), -radius * 0.75), radius * 1.7, 0.3)


func spawn_ring(pos: Vector2, radius: float, c: Color) -> void:
	fx_layer.add_child(Fx.make_ring(pos, radius, c))


func spawn_rift_fx(pos: Vector2) -> void:
	spawn_fx("warp", pos + Vector2(0, -12), 0.9)


func flash_text(pos: Vector2, text: String, c: Color, font_size: int = 24) -> void:
	if fx_layer.get_child_count() < 140:
		fx_layer.add_child(Fx.make_text(pos, text, c, font_size))


## Comic sound lettering. `chance` and a short cooldown keep the page readable.
func spawn_word(word: String, pos: Vector2, width: float, chance: float = 1.0) -> void:
	if chance < 1.0:
		if word_time > 0.0 or randf() > chance:
			return
		word_time = 1.1
	pos.x = clampf(pos.x, width * 0.5, DESIGN_SIZE.x - width * 0.5)
	fx_layer.add_child(Fx.make_word(word, Vector2(pos.x, maxf(pos.y, 90.0)), width))


func add_decal(sheet: String, pos: Vector2, size: float, tint: Color = Color.WHITE) -> void:
	if decals.size() >= MAX_DECALS:
		decals.pop_front()
	decals.append({"sheet": sheet, "frame": randi() % int(Comic.sheets[sheet]["frames"]), "pos": pos, "size": Vector2(size * (1.0 if randf() < 0.5 else -1.0), size), "tint": tint, "age": 0.0})


func tower_landed(t: Tower) -> void:
	spawn_fx("dust", t.position + Vector2(0, 8), 0.95, true)
	spawn_word("thud", t.position + Vector2(0, -70), 110.0, 0.5)
	shake = maxf(shake, 2.5)


func _update_shake(delta: float) -> void:
	shake = maxf(shake - delta * (10.0 + shake * 3.0), 0.0)
	world.position = base_offset + Vector2(randf_range(-1, 1), randf_range(-1, 1)) * shake * world.scale.x


# ---------------------------------------------------------------- nuclear weapons

func _charge_nuke(kill_gold: int) -> void:
	var was := nuke_charge
	nuke_charge = minf(nuke_charge + kill_gold / nuke_need, 1.0)
	if was < 1.0 and nuke_charge >= 1.0:
		hud.nuke_ready()


func toggle_nuke_aim() -> void:
	if game_over or (not aiming_nuke and nuke_charge < 1.0):
		return
	if get_tree().paused and not aiming_nuke:
		hud.flash("Resume the battle to aim the nuke")
		return
	aiming_nuke = not aiming_nuke
	aim_down = false
	if aiming_nuke:
		deselect()
	changed.emit()


func launch_strike(pos: Vector2) -> void:
	if nuke_charge < 1.0 or game_over:
		return
	nuke_charge = 0.0
	aiming_nuke = false
	aim_down = false
	var n := Nuke.new()
	n.game = self
	n.shot = "warhead_big"
	n.big = true
	n.wait = 0.55
	n.spot = pos.clamp(Vector2(20, 70), DESIGN_SIZE - Vector2(20, 20))
	n.radius = STRIKE_RADIUS
	n.hit = {"damage": 40.0 * hp_mult_now(), "type": "nuke", "max_pct": STRIKE_PCT, "boss_pct": STRIKE_BOSS_PCT, "stun": 1.0}
	n.pool = {"dps": 0.0, "pct": 0.05, "radius": 95.0, "duration": 6.0}
	fx_layer.add_child(n)
	changed.emit()


func nuke_blast(pos: Vector2, radius: float, hit: Dictionary, pool: Dictionary, big: bool, air: bool = true) -> void:
	damage_area(pos, radius, hit, air, true)
	var cloud := Fx.make_sheet("mushroom", pos, radius / (125.0 if big else 105.0))
	cloud.fade_from = 0.72
	cloud.speed = 1.0 if big else 1.35
	fx_layer.add_child(cloud)
	spawn_fx("dust", pos, radius / 62.0, true)
	spawn_ring(pos, radius * 1.15, Color("fff0b0"))
	add_decal("decal_crater", pos, radius / (95.0 if big else 80.0))
	if not pool.is_empty() and float(pool["duration"]) > 0.0:
		spawn_pool(pos, float(pool["radius"]), float(pool["dps"]), float(pool["duration"]), "nuke", float(pool.get("pct", 0.0)))
	shake = maxf(shake, 22.0 if big else 8.0)
	if big:
		if elapsed - last_flash > 8.0 or hit.get("max_pct", 0.0) > 0.0:  # spare the eyes when silos keep firing
			last_flash = elapsed
			screen_fx.flash()
		spawn_word("kaboom", pos + Vector2(0, -radius * 0.55), 400.0)
	else:
		spawn_word("boom", pos + Vector2(0, -radius * 0.7), 190.0, 0.7)


# ---------------------------------------------------------------- building

func tower_at(pad: int) -> Tower:
	return pad_towers[pad] if pad >= 0 else null


func build(pad: int, tower_id: String) -> bool:
	var cost := int(Data.towers[tower_id]["states"]["1"]["cost"])
	if game_over or pad_towers[pad] != null or gold < cost or not tower_id in available_towers:
		return false
	var t := Tower.new()
	t.setup(tower_id, self, pad, wave_index)
	t.position = pads[pad]
	var near := ground_spot_near(t.position)
	t.aim = (near[0].sample_baked(near[2]) - t.position).angle()
	tower_layer.add_child(t)
	_update_buffs()  # before the menu shows the numbers
	pad_towers[pad] = t
	gold -= cost
	changed.emit()
	return true


func upgrade(pad: int, new_state: String) -> bool:
	var t := tower_at(pad)
	if t == null or game_over or not new_state in t.next_states():
		return false
	var cost := t.upgrade_cost(new_state)
	if gold < cost:
		return false
	gold -= cost
	t.upgrade(new_state)
	spawn_ring(t.position + Vector2(0, -16), 74.0, Comic.GOLD if t.level_number() < 4 else Color(t.def["color"]))
	spawn_fx("dust", t.position + Vector2(0, 8), 0.8, true)
	flash_text(t.position + Vector2(0, t.top_y() - 8.0), "LEVEL %d!" % t.level_number(), Comic.GOLD, 32)
	shake = maxf(shake, 1.0 + t.level_number())
	changed.emit()
	return true


func sell_value(t: Tower) -> int:
	return t.spent if t.built_wave == wave_index else int(t.spent * 0.7)


func sell(pad: int) -> void:
	var t := tower_at(pad)
	if t == null or game_over:
		return
	gold += sell_value(t)
	pad_towers[pad] = null
	tower_layer.remove_child(t)
	t.queue_free()
	spawn_fx("smoke", t.position + Vector2(0, -12), 1.5)
	spawn_fx("dust", t.position + Vector2(0, 8), 0.8, true)
	deselect()


func select_pad(pad: int) -> void:
	selected_pad = pad
	overlay.queue_redraw()
	changed.emit()


func deselect() -> void:
	select_pad(-1)


func _unhandled_input(event: InputEvent) -> void:
	if game_over:
		return
	if aiming_nuke:
		_aim_input(event)
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var p := world.get_local_mouse_position()
		var hit := -1
		for i in pads.size():
			if pads[i].distance_to(p) <= PAD_RADIUS + 10.0:
				hit = i
				break
		select_pad(hit if hit != selected_pad else -1)
		get_viewport().set_input_as_handled()


## Press and drag places the target, letting go drops the bomb.
func _aim_input(event: InputEvent) -> void:
	if event is InputEventMouse:
		aim_pos = world.get_local_mouse_position()
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			aim_down = true
		elif aim_down:
			if event.canceled or hud.nuke_button.get_global_rect().has_point(event.position):  # slid onto CANCEL
				toggle_nuke_aim()
			else:
				launch_strike(aim_pos)
		get_viewport().set_input_as_handled()


# ---------------------------------------------------------------- drawing

func _draw_map() -> void:
	world.draw_rect(Rect2(-2400, -1600, 6080, 3920), Comic.INK)
	world.draw_texture_rect(map_texture, MAP_RECT, false)


func _draw_ground_fx() -> void:
	for r in rifts:
		for end in [[r["path"], r["at"]], [r["to_path"], r["to"]]]:
			var c := paths[int(end[0])]
			var pos := c.sample_baked(float(end[1]) * c.get_baked_length())
			Comic.draw_frame(ground_layer, "portal", Comic.frame_at("portal", elapsed), pos, Vector2(1.25, 1.05))
	for d in decals:
		var fade := 1.0 - smoothstep(DECAL_LIFE * 0.6, DECAL_LIFE, d["age"])
		var grow: float = minf(1.0, 0.5 + d["age"] * 6.0)
		Comic.draw_frame(ground_layer, d["sheet"], d["frame"], d["pos"], d["size"] * grow, 0.0, Color(d["tint"], 0.9 * fade))
	for p in pools:
		var sheet: String = POOL_SHEETS.get(p["type"], "pool_acid")
		var lived: float = p["max_time"] - p["time"]
		var grow := ease(clampf(lived / 0.3, 0.0, 1.0), 0.4) * smoothstep(0.0, 0.5, p["time"])
		grow *= 1.0 + 0.12 * exp(-lived * 7.0) * sin(lived * 30.0)
		var size: float = p["radius"] / 46.0 * grow
		Comic.draw_frame(ground_layer, sheet, Comic.frame_at(sheet, elapsed + p["seed"]), p["pos"], Vector2(size, size))


func _draw_overlay() -> void:
	if aiming_nuke:
		_draw_strike_aim()
		return
	if selected_pad < 0:
		return
	var p := pads[selected_pad]
	overlay.draw_arc(p, PAD_RADIUS + 9, 0, TAU, 40, Comic.INK, 8.0)
	overlay.draw_arc(p, PAD_RADIUS + 9, 0, TAU, 40, Comic.GOLD, 4.0)
	var t := tower_at(selected_pad)
	if t:
		_draw_range(p, t.range_px(), Comic.PAPER)
		var mr := float(t.stat("min_range", 0.0))
		if mr > 0.0:
			_draw_range(p, mr, Color("ff5236"))


## Slowly turning dashed circle.
func _draw_range(p: Vector2, r: float, c: Color) -> void:
	overlay.draw_circle(p, r, Color(c, 0.08))
	var n := maxi(8, int(r / 9.0))
	for i in n:
		var a := TAU * i / n + elapsed * 0.12
		overlay.draw_arc(p, r, a, a + TAU / n * 0.6, 6, Comic.INK, 7.0)
		overlay.draw_arc(p, r, a + 0.01, a + TAU / n * 0.6 - 0.01, 6, c, 3.0)


func _draw_strike_aim() -> void:
	overlay.draw_rect(Rect2(-600, -400, 2480, 1520), Color(Comic.INK, 0.35))
	var t := Time.get_ticks_msec() / 1000.0
	var r := STRIKE_RADIUS * (1.0 + 0.02 * sin(t * 6.0))
	overlay.draw_circle(aim_pos, r, Color(Comic.NUKE, 0.2))
	for i in 12:
		var a := TAU * i / 12.0 + t * 0.7
		overlay.draw_arc(aim_pos, r, a, a + 0.36, 10, Comic.INK, 12.0)
		overlay.draw_arc(aim_pos, r, a + 0.02, a + 0.34, 10, Comic.NUKE, 7.0)
	for i in 4:
		var d := Vector2.from_angle(TAU * i / 4.0)
		overlay.draw_line(aim_pos + d * (r - 34.0), aim_pos + d * (r + 26.0), Comic.INK, 11.0)
		overlay.draw_line(aim_pos + d * (r - 31.0), aim_pos + d * (r + 23.0), Color("ff4a2e"), 5.0)
	var s := 74.0
	overlay.draw_texture_rect(Comic.icon("nuke"), Rect2(aim_pos - Vector2(s, s) * 0.5, Vector2(s, s)), false)
