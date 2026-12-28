class_name Tower
extends Node2D
## A tower on a build pad. Stats come from data/towers.json; each upgrade swaps the state.

const NEXT_STATES := {"1": ["2"], "2": ["3"], "3": ["4a", "4b"], "4a": ["5a"], "4b": ["5b"]}
const TARGET_MODES := ["first", "last", "strong", "weak", "closest"]
const DETECT_RADIUS := 85.0
const LAND_TIME := 0.16  # a new tower drops onto its pad, then hits the ground

var tower_id := ""
var def: Dictionary = {}
var state := "1"
var stats: Dictionary = {}
var game: Node
var pad_index := -1
var spent := 0
var built_wave := -1
var target_mode := "first"
var cooldown := 0.0
var aim := -PI / 2.0
var anim := 0.0
var recoil := 0.0
var rig: TowerRig
var shot_age := 99.0
var shot_index := 0
var spin_boost := 0.0   # seconds of extra spinning gained by firing
var born := 0.0
var landed := false
var upgrade_age := 99.0

# set by the game every frame
var damage_mult := 1.0
var rate_mult := 1.0
var range_mult := 1.0
var crit_bonus := 0.0
var node_bonus := 1.0

var disabled_time := 0.0
var disabled_color := Color.WHITE
var fire_time := 0.0
var pool_timer := 0.0
var beam_target: Enemy
var locked: Enemy  # aimed towers stay on one target until it dies or leaves range
var beam_time := 0.0
var beam_end := Vector2.ZERO
var lightning: Array = []


func setup(id: String, game_ref: Node, pad: int, wave: int) -> void:
	tower_id = id
	def = Data.towers[id]
	game = game_ref
	pad_index = pad
	built_wave = wave
	_set_state("1")
	spent = int(stats["cost"])


func _set_state(s: String) -> void:
	state = s
	stats = def["states"][s]
	rig = TowerRig.get_rig(tower_id, s)
	queue_redraw()


func stat(key: String, fallback: Variant = 0.0) -> Variant:
	if stats.has(key):
		return stats[key]
	return def.get(key, fallback)


func kind() -> String:
	return def["kind"]


func level_number() -> int:
	return int(state.substr(0, 1))


func next_states() -> Array:
	return NEXT_STATES.get(state, [])


func upgrade_cost(s: String) -> int:
	return int(def["states"][s]["cost"])


func upgrade(s: String) -> void:
	spent += upgrade_cost(s)
	_set_state(s)
	upgrade_age = 0.0


func range_px() -> float:
	return float(stat("range")) * range_mult * game.range_factor


func damage() -> float:
	return float(stat("damage", 0.0)) * damage_mult * node_bonus


func rate() -> float:
	return float(stat("rate", 1.0)) * rate_mult


func hits_air() -> bool:
	return bool(stat("hits_air", false))


func hits_ground() -> bool:
	return bool(stat("hits_ground", true))


func cycle_target_mode() -> void:
	target_mode = TARGET_MODES[(TARGET_MODES.find(target_mode) + 1) % TARGET_MODES.size()]
	locked = null
	beam_target = null


func disable(duration: float, c: Color) -> void:
	disabled_time = maxf(disabled_time, duration)
	disabled_color = c


func reset_buffs() -> void:
	damage_mult = 1.0
	rate_mult = 1.0
	range_mult = 1.0
	crit_bonus = 0.0


## Everything a hit does, handed to game.apply_hit().
func make_hit(dmg: float) -> Dictionary:
	var crit := float(stat("crit_chance", 0.0)) + crit_bonus
	return {
		"damage": dmg,
		"type": def["damage_type"],
		"armor_pierce": float(stat("armor_pierce", 0.0)),
		"crit_chance": crit,
		"crit_mult": float(stat("crit_mult", 2.0)),
		"execute": float(stat("execute", 0.0)),
		"boss_pct": float(stat("boss_pct", 0.0)),
		"stun": float(stat("stun", 0.0)),
		"shield_break": bool(stat("shield_break", false)),
		"burn_dps": float(stat("burn_dps", 0.0)) * damage_mult * node_bonus,
		"burn_duration": float(stat("burn_duration", 0.0)),
		"poison_dps": float(stat("poison_dps", 0.0)) * damage_mult * node_bonus,
		"poison_duration": float(stat("poison_duration", 0.0)),
		"max_stacks": int(stat("max_stacks", 5)),
		"shred": float(stat("shred", 0.0)),
		"spread": bool(stat("spread", false)),
	}


# ---------------------------------------------------------------- update

func _process(delta: float) -> void:
	anim += delta
	born += delta
	upgrade_age += delta
	shot_age += delta
	if shot_age < 0.5:
		spin_boost += delta
	recoil = maxf(recoil - delta * 4.0, 0.0)
	fire_time = maxf(fire_time - delta, 0.0)
	if not landed and born >= LAND_TIME:
		landed = true
		game.tower_landed(self)
	if not lightning.is_empty():
		lightning[0] -= delta
		if lightning[0] <= 0.0:
			lightning.clear()
	if born < 1.0 or shot_age < 0.25 or upgrade_age < 1.0 or (Engine.get_process_frames() + pad_index) % 2 == 0:
		queue_redraw()  # idle machinery is animated on twos, like a cartoon
	if disabled_time > 0.0:
		disabled_time -= delta
		beam_target = null
		return
	cooldown -= delta
	pool_timer -= delta
	# every tower spots stealthed enemies up close; revealers see their whole range
	for e in game.enemies_near(position, range_px() if bool(stat("reveals", false)) else DETECT_RADIUS):
		e.reveal()
	match kind():
		"aura": return
		"pulse": _process_pulse()
		"beam": _process_beam(delta)
		_:
			var target := locked if is_instance_valid(locked) and _can_hit(locked) else _find_target()
			locked = target
			if target == null:
				return
			aim = lerp_angle(aim, _aim_at(target), minf(1.0, delta * 14.0))
			if cooldown > 0.0:
				return
			cooldown = 1.0 / rate()
			match kind():
				"projectile": _fire_projectiles(target)
				"chain": _fire_chain(target)
				"cone": _fire_cone(target)


func _can_hit(e: Enemy) -> bool:
	if not e.targetable():
		return false
	if e.flying and not hits_air():
		return false
	if not e.flying and not hits_ground():
		return false
	var d := position.distance_to(e.position)
	return d <= range_px() + e.radius and d >= float(stat("min_range", 0.0))


func _enemies_in_range() -> Array[Enemy]:
	var out: Array[Enemy] = []
	for n in get_tree().get_nodes_in_group("enemies"):
		var e := n as Enemy
		if e and _can_hit(e):
			out.append(e)
	return out


func _score(e: Enemy) -> float:
	match target_mode:
		"last": return -e.progress_ratio()
		"strong": return e.hp + e.shield
		"weak": return -(e.hp + e.shield)
		"closest": return -position.distance_to(e.position)
	return e.progress_ratio()


func _sorted_targets() -> Array[Enemy]:
	var list := _enemies_in_range()
	list.sort_custom(func(a, b): return _score(a) > _score(b))
	return list


func _find_target() -> Enemy:
	var best: Enemy = null
	var best_score := -INF
	for e in _enemies_in_range():
		var s := _score(e)
		if s > best_score:
			best_score = s
			best = e
	return best


func _fire_projectiles(target: Enemy) -> void:
	var volley := int(stat("volley", 1))
	var targets: Array = [target]
	if volley > 1:  # the locked target first, the rest of the volley on the next best ones
		var others := _sorted_targets()
		others.erase(target)
		targets.append_array(others)
	var spawn_pool := float(stat("pool_dps", 0.0)) > 0.0 and pool_timer <= 0.0
	if spawn_pool:
		pool_timer = float(stat("pool_interval", 1.0))
	for i in volley:
		var t: Enemy = targets[i % targets.size()]
		game.spawn_projectile(self, t, i, spawn_pool and i == 0)
	_muzzle_fx()
	_shot()


func _shot() -> void:
	recoil = 1.0
	shot_age = 0.0
	shot_index += 1


func _aim_at(target: Enemy) -> float:
	return (target.center() - position - pivot()).angle()


## The point the gun turns around, relative to the tower.
func pivot() -> Vector2:
	return rig.turret.pivot if rig and rig.turret else Vector2(0, -24)


func _muzzle_fx() -> void:
	var style := String(stat("style", "bolt"))
	if style in ["shell", "howitzer", "missile", "heavy", "rail", "bullet"]:
		var fx := game.spawn_fx("muzzle", muzzle(), 0.8 if style in ["missile", "bullet"] else 1.25) as Fx
		fx.rotation = aim
		if style != "bullet":
			game.spawn_fx("smoke", muzzle() + Vector2.from_angle(aim) * 10.0, 0.7 if style == "missile" else 0.95)


func _process_pulse() -> void:
	if cooldown > 0.0:
		return
	var targets := _enemies_in_range()
	if targets.is_empty():
		return
	cooldown = 1.0 / rate()
	_shot()
	game.spawn_fx("frost", position + Vector2(0, 6), range_px() / 62.0, true)
	game.spawn_ring(position, range_px(), Color(def["color"]))
	var freeze_chance := float(stat("freeze_chance", 0.0))
	var hit := make_hit(damage())
	for e in targets:
		e.apply_slow(float(stat("slow", 0.0)), float(stat("slow_duration", 1.0)))
		if freeze_chance > 0.0 and randf() < freeze_chance:
			e.apply_freeze(float(stat("freeze_duration", 1.0)), float(stat("shatter", 0.0)))
		game.apply_hit(e, hit)


func _fire_chain(target: Enemy) -> void:
	var points := PackedVector2Array([muzzle() - position])
	var hit := make_hit(damage())
	var current := target
	var hit_set := {}
	for i in int(stat("chains", 1)) + 1:
		hit_set[current.get_instance_id()] = true
		points.append(current.center() - position)
		game.spawn_fx("zap", current.center(), 0.4 + current.radius / 45.0)
		game.apply_hit(current, hit)
		hit["damage"] *= float(def.get("chain_falloff", 0.8))
		var next: Enemy = null
		var best := float(def.get("chain_range", 90.0))
		for e in game.enemies_near(current.position, best):
			if e.targetable() and not hit_set.has(e.get_instance_id()) and (hits_air() or not e.flying):
				var d: float = e.position.distance_to(current.position)
				if d < best:
					best = d
					next = e
		if next == null:
			break
		current = next
	lightning = [0.18, points]
	_shot()


func _fire_cone(target: Enemy) -> void:
	fire_time = 0.35
	_shot()
	var toward := (target.position - position).angle()  # on the ground, like the other enemies below
	var half := float(stat("cone", 0.6)) * 0.5
	var hit := make_hit(damage())
	for e in _enemies_in_range():
		var dir := e.position - position
		if absf(angle_difference(toward, dir.angle())) <= half + atan2(e.radius, maxf(dir.length(), 1.0)):
			game.apply_hit(e, hit)
	if float(stat("pool_dps", 0.0)) > 0.0 and pool_timer <= 0.0:
		pool_timer = float(stat("pool_interval", 1.5))
		game.spawn_pool(target.position, 38.0, float(stat("pool_dps")) * damage_mult * node_bonus, float(stat("pool_duration", 3.0)), "fire")


func _process_beam(delta: float) -> void:
	var target := beam_target if is_instance_valid(beam_target) and _can_hit(beam_target) else null
	if target == null:
		beam_time = 0.0
		target = _find_target()
		beam_target = target
	if target == null:
		return
	beam_time += delta
	spin_boost += delta
	aim = (target.position - position).angle()
	shot_age = 0.0
	var ramp := clampf(beam_time / float(stat("ramp", 3.0)), 0.0, 1.0)
	var dps := lerpf(float(stat("dps_min")), float(stat("dps_max")), ramp * ramp) * damage_mult * node_bonus
	var hit := make_hit(dps * delta)
	hit["crit_chance"] = 0.0
	hit["soft"] = true
	if bool(stat("line", false)):
		var dir := Vector2.from_angle(aim)
		beam_end = position + dir * range_px()
		for e in game.enemies_near(position, range_px() + 30.0):
			if not e.targetable() or (e.flying and not hits_air()):
				continue
			var rel: Vector2 = e.position - position
			var along: float = rel.dot(dir)
			if along > 0.0 and absf(rel.cross(dir)) <= e.radius + 10.0:
				game.apply_hit(e, hit)
	else:
		beam_end = target.center()
		game.apply_hit(target, hit)


# ---------------------------------------------------------------- drawing

## 0 = string at rest (just fired), 1 = fully drawn and loaded.
func _draw_amount() -> float:
	var cd := 1.0 / maxf(rate(), 0.01)
	var start := minf(0.12, cd * 0.2)
	var finish := maxf(start + 0.12, cd * 0.8)
	return smoothstep(start, finish, shot_age)


func _pose() -> Dictionary:
	return {
		"aim": aim, "recoil": recoil, "t": anim, "shot_age": shot_age, "spin_boost": spin_boost, "fire": exp(-shot_age * 9.0),
		"reload": clampf(1.0 - cooldown * rate(), 0.0, 1.0) if kind() != "aura" else 1.0,
		"pull": _draw_amount(),
	}


## Where the next shot leaves the tower, in game coordinates.
func muzzle(i: int = -1) -> Vector2:
	if rig == null:
		return position + Vector2(0, -30)
	return position + rig.muzzle(_pose(), i if i >= 0 else shot_index)


func top_y() -> float:
	return rig.top if rig else -60.0


func _draw() -> void:
	if born < LAND_TIME:  # shadow of the falling tower
		var k := born / LAND_TIME
		draw_set_transform(Vector2(0, 4), 0.0, Vector2(1.0, 0.45))
		draw_circle(Vector2.ZERO, 40.0 * k, Color(Comic.INK, 0.6 * k))
		draw_set_transform(Vector2.ZERO)
	if rig:
		rig.draw(self, _body_transform(), _pose(), _body_tint())
	if born < LAND_TIME:
		return
	if kind() == "beam" and is_instance_valid(beam_target) and disabled_time <= 0.0:
		_draw_beam()
	if kind() == "cone" and fire_time > 0.0:
		_draw_flames()
	if not lightning.is_empty():
		Comic.draw_bolt(self, lightning[1], Color(def["color"]).lightened(0.25), 4.0 + 3.0 * float(lightning[0]) / 0.18)
	if disabled_time > 0.0:
		_draw_disabled()
	_draw_pips(level_number())


func _body_transform() -> Transform2D:
	if born < LAND_TIME:
		var k := born / LAND_TIME
		return Transform2D(0.0, Vector2(0.86, 1.25), 0.0, Vector2(0, -230.0 * (1.0 - k * k)))
	var squash := 0.0
	var settle := born - LAND_TIME
	if settle < 0.6:
		squash = 0.26 * exp(-settle * 9.0) * cos(settle * 26.0)
	if upgrade_age < 0.7:
		squash -= 0.22 * exp(-upgrade_age * 7.0) * cos(upgrade_age * 22.0)
	return Transform2D(0.0, Vector2(1.0 + squash, 1.0 - squash), 0.0, Vector2.ZERO)


func _body_tint() -> Color:
	if disabled_time > 0.0:
		return Color(0.45, 0.45, 0.5).lerp(disabled_color, 0.35)
	if upgrade_age < 0.35:
		var k := 1.0 + 5.0 * (1.0 - upgrade_age / 0.35)
		return Color(k, k, k * 0.9)
	return Color.WHITE


func _draw_disabled() -> void:
	# prison bars of ink: frozen or knocked out
	for i in 3:
		var a := anim * 3.0 + TAU * i / 3.0
		var at := Vector2(cos(a) * 26.0, top_y() * 0.55 + sin(a) * 8.0)
		Comic.draw_frame(self, "zap", int(anim * 20.0 + i * 2) % 6, at, Vector2.ONE * 0.45, 0.0, disabled_color)
	var left := clampf(disabled_time / 4.0, 0.0, 1.0)
	draw_arc(Vector2(0, 4), 34.0, -PI / 2.0, -PI / 2.0 + TAU * left, 32, Comic.INK, 7.0)
	draw_arc(Vector2(0, 4), 34.0, -PI / 2.0, -PI / 2.0 + TAU * left, 32, disabled_color, 3.5)


## Jets of drawn fire: tongues grow with distance and wander inside the cone.
func _draw_flames() -> void:
	var from := muzzle(0) - position
	var half := float(stat("cone", 0.6)) * 0.5
	var reach := range_px() - 14.0
	var strength := clampf(fire_time / 0.2, 0.0, 1.0)
	for i in range(8, -1, -1):
		var k := fmod(i / 9.0 + anim * 2.6, 1.0)
		var a := aim + sin(i * 2.4 + floorf(i / 9.0 + anim * 2.6) * 1.7) * half * 0.8 * k
		var at := from + Vector2.from_angle(a) * (6.0 + reach * k)
		var size := (0.35 + 1.05 * k) * (1.0 - 0.45 * smoothstep(0.75, 1.0, k)) * strength
		Comic.draw_frame(self, "flame", (i * 3 + int(anim * 16.0)) % 10, at, Vector2(size, size * 1.15), a + PI / 2.0)


func _draw_beam() -> void:
	var from := muzzle(0) - position
	var to := beam_end - position
	var ramp := clampf(beam_time / float(stat("ramp", 3.0)), 0.0, 1.0)
	var w := (3.0 + ramp * 8.0) * (1.0 + 0.12 * sin(anim * 40.0))
	var core := Color("c46bff") if state.ends_with("b") else Color("ffe27a") if state.ends_with("a") else Color("ff5a6a")
	draw_line(from, to, Comic.INK, w + 7.0)
	draw_line(from, to, core.darkened(0.25), w + 2.0)
	draw_line(from, to, core.lightened(0.35), w * 0.7)
	draw_line(from, to, Color.WHITE, w * 0.3)
	Comic.draw_frame(self, "hit", int(anim * 22.0) % 3, from, Vector2.ONE * (0.35 + 0.3 * ramp), anim * 3.0, core.lightened(0.5))
	Comic.draw_frame(self, "hit", int(anim * 22.0) % 3, to, Vector2.ONE * (0.6 + 0.8 * ramp), anim * 5.0, core.lightened(0.4))


## Level studs on the front of the pad.
func _draw_pips(lvl: int) -> void:
	for i in lvl:
		var p := Vector2((i - (lvl - 1) / 2.0) * 11.0, 27.0)
		var r := 5.6
		draw_colored_polygon(PackedVector2Array([p + Vector2(0, -r - 2), p + Vector2(r + 2, 0), p + Vector2(0, r + 2), p + Vector2(-r - 2, 0)]), Comic.INK)
		draw_colored_polygon(PackedVector2Array([p + Vector2(0, -r + 1), p + Vector2(r - 1, 0), p + Vector2(0, r - 1), p + Vector2(-r + 1, 0)]),
				Comic.GOLD if lvl < 4 else Comic.TOXIC if state.ends_with("a") else Color("ff5236"))
