class_name Projectile
extends Node2D
## A shot fired by a tower. Homing shots follow their target, piercing shots fly straight,
## shells and acid globs fly in a visible arc over the battlefield.

const SPRITES := {"pierce": "spear", "bolt": "bolt", "bullet": "bullet", "shell": "shell", "howitzer": "howitzer",
		"rail": "rail", "missile": "missile", "heavy": "heavy", "glob": "glob", "spore": "spore"}
const ARC := {"shell": 0.28, "howitzer": 0.42, "glob": 0.34, "spore": 0.34}  # height as part of the distance

var game: Node
var target: Enemy
var target_pos := Vector2.ZERO
var speed := 500.0
var hit: Dictionary = {}
var hits_air := true
var hits_ground := true
var splash := 0.0
var pierce := 0
var bomblets := 0
var bomblet_damage := 0.0
var bomblet_splash := 0.0
var pool: Dictionary = {}
var color := Color.YELLOW
var style := "bolt"
var size := 1.0
var direction := Vector2.RIGHT
var travel_left := 0.0
var age := 0.0
var _hit: Dictionary = {}
var _total := 1.0
var _arc := 0.0
var _smoke := 0.0
var _heading := 0.0
var _lift := 0.0


func _ready() -> void:
	_total = maxf(position.distance_to(target_pos), 1.0)
	_arc = float(ARC.get(style, 0.0)) * _total
	_heading = direction.angle()


func _process(delta: float) -> void:
	age += delta
	queue_redraw()
	if pierce > 0:
		_process_pierce(delta)
		return
	if is_instance_valid(target) and target.alive:
		target_pos = target.position if _arc > 0.0 else target.center()
	var to := target_pos - position
	var step := speed * delta
	if to.length() <= step + 2.0:
		position = target_pos
		_impact()
		return
	if style in ["missile", "heavy"]:
		# missiles start off-axis and curve onto the target
		direction = direction.lerp(to.normalized(), minf(1.0, delta * (4.0 + age * 10.0))).normalized()
		_smoke -= delta
		if _smoke <= 0.0:
			_smoke = 0.045
			game.spawn_fx("smoke", position - direction * 14.0, 0.75 if style == "heavy" else 0.4)
	else:
		direction = to.normalized()
	position += direction * step
	_heading = direction.angle()
	if _arc > 0.0:
		var k := clampf(1.0 - to.length() / _total, 0.0, 1.0)
		var before := _lift
		_lift = 4.0 * _arc * k * (1.0 - k)
		_heading = (direction * step - Vector2(0, _lift - before)).angle()


func _process_pierce(delta: float) -> void:
	var step := speed * delta
	var from := position
	position += direction * step
	_heading = direction.angle()
	travel_left -= step
	for e in game.enemies_near((from + position) * 0.5, 60.0 + step * 0.5):
		if not e.targetable() or _hit.has(e.get_instance_id()):
			continue
		if (e.flying and not hits_air) or (not e.flying and not hits_ground):
			continue
		var c: Vector2 = e.center()  # the whole step counts: at x3 speed a spear covers 50 px per frame
		if Geometry2D.get_closest_point_to_segment(c, from, position).distance_to(c) <= e.radius + 14.0:
			_hit[e.get_instance_id()] = true
			game.spawn_fx("hit", e.center(), 0.9)
			game.apply_hit(e, hit)
			pierce -= 1
			if pierce <= 0:
				queue_free()
				return
	if travel_left <= 0.0:
		queue_free()


func _impact() -> void:
	if splash > 0.0:
		hit["blast"] = style in ["shell", "howitzer", "missile", "heavy"]
		game.damage_area(target_pos, splash, hit, hits_air, hits_ground)
		if style in ["glob", "spore"]:
			game.spawn_fx("acid_splash", target_pos, splash / 42.0)
			if pool.is_empty():
				game.add_decal("decal_splat", target_pos, splash / 40.0, Color("7fae12"))
			game.spawn_word("splat", target_pos + Vector2(0, -34), 84.0, 0.10)
		else:
			game.spawn_explosion(target_pos, splash)
			var small := hit.duplicate()
			small["damage"] = bomblet_damage
			for i in bomblets:
				var off := Vector2.from_angle(randf() * TAU) * randf_range(splash * 0.5, splash * 1.3)
				game.damage_area(target_pos + off, bomblet_splash, small, hits_air, hits_ground)
				game.spawn_fx("boom", target_pos + off, bomblet_splash / 56.0, false, Color.WHITE, 0.06 + 0.05 * i)
	elif is_instance_valid(target) and target.alive:
		game.apply_hit(target, hit)
		game.spawn_fx("hit", target_pos, 1.15 if style == "rail" else 0.6)
	if not pool.is_empty():
		game.spawn_pool(target_pos, float(pool.get("radius", 40.0)), pool["dps"], pool["duration"], pool["type"], 0.0, pool["shred"])
	queue_free()


func _draw() -> void:
	if _arc > 0.0:  # shadow on the ground while the shot is in the air
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.5))
		draw_circle(Vector2.ZERO, 7.0 * size, Color(Comic.INK, 0.4))
		draw_set_transform(Vector2.ZERO)
	var at := Vector2(0, -_lift)
	if style in ["bolt", "bullet", "pierce"]:
		var back := Vector2.from_angle(_heading) * -minf(age * speed * 0.4, 46.0 if style == "pierce" else 26.0)
		draw_line(at + back * 0.4, at + back, Color(Comic.INK, 0.55), 5.0)
		draw_line(at + back * 0.4, at + back, Color(color, 0.9), 2.2)
	Comic.draw_shot(self, SPRITES.get(style, "bolt"), at, _heading, Vector2.ONE * size)
	if style in ["missile", "heavy"]:
		Comic.draw_frame(self, "flame", int(age * 26.0) % 10, at - Vector2.from_angle(_heading) * (16.0 if style == "missile" else 28.0) * size,
				Vector2(0.35, 0.5) * (1.0 if style == "missile" else 1.7), _heading - PI / 2.0)
