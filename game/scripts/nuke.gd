class_name Nuke
extends Node2D
## A nuclear warhead in flight. Silo missiles climb out of their tower first; the player's
## strike simply falls. Both mark the ground, whistle down and hand over to game.nuke_blast().

const RISE := 0.7
const FALL := 0.45

var game: Node
var shot := "warhead"
var start := Vector2.ZERO    # silo mouth, only for silo missiles
var spot := Vector2.ZERO     # ground zero
var target: Enemy            # silo missiles follow it until the final dive
var radius := 90.0
var hit: Dictionary = {}
var pool: Dictionary = {}
var big := false
var hits_air := true
var rise := 0.0
var wait := 0.0
var age := 0.0
var _smoke := 0.0


func _ready() -> void:
	z_index = 20


func _process(delta: float) -> void:
	age += delta
	if age < rise + wait and is_instance_valid(target) and target.alive:
		spot = spot.lerp(target.position, minf(1.0, delta * 8.0))
	if rise > 0.0 and age < rise:
		_smoke -= delta
		if _smoke <= 0.0:
			_smoke = 0.05
			game.spawn_fx("smoke", _rising() + Vector2(randf_range(-4, 4), 18), 0.8 * radius / 100.0 + 0.3)
	if age >= rise + wait + FALL:
		game.nuke_blast(spot, radius, hit, pool, big, hits_air)
		queue_free()
	queue_redraw()


func _rising() -> Vector2:
	var k := age / rise
	return start + Vector2(sin(age * 30.0) * 1.5, -900.0 * k * k)


func _draw() -> void:
	_draw_marker()
	if rise > 0.0 and age < rise:
		Comic.draw_shot(self, shot, _rising(), -PI / 2.0)
		Comic.draw_frame(self, "flame", int(age * 24.0) % 10, _rising() + Vector2(0, 20), Vector2(0.8, 1.1), PI)
	var dive := (age - rise - wait) / FALL
	if dive > 0.0:
		var h := 760.0 * (1.0 - dive * dive)
		var from := spot + Vector2(-h * 0.22, -h)
		var ang := Vector2(0.22, 1.0).angle()
		for i in 3:  # speed lines behind the falling bomb
			var off := Vector2((i - 1) * 9.0, -30.0 - (i % 2) * 16.0)
			draw_line(from + off, from + off + Vector2(-0.22, -1.0) * 90.0, Color(Comic.INK, 0.8), 4.0)
		Comic.draw_shot(self, shot, from, ang, Vector2.ONE * (1.5 if big else 1.0))


## The target painted on the ground: a closing ring with a radiation sign.
func _draw_marker() -> void:
	var total := rise + wait + FALL
	var k := clampf(age / total, 0.0, 1.0)
	var r := radius * lerpf(1.25, 0.9, k)
	var blink := 1.0 if fmod(age * (3.0 + 7.0 * k), 1.0) < 0.6 else 0.45
	draw_set_transform(spot, 0.0, Vector2(1.0, 0.82))
	draw_circle(Vector2.ZERO, r, Color(Comic.NUKE, 0.10 + 0.12 * k))
	for i in 8:
		var a := TAU * i / 8.0 + age * 1.6
		draw_arc(Vector2.ZERO, r, a, a + 0.5, 10, Comic.INK, 9.0)
		draw_arc(Vector2.ZERO, r, a + 0.02, a + 0.48, 10, Color(Comic.NUKE, blink), 5.0)
	draw_set_transform(Vector2.ZERO)
	var s := minf(radius * 0.5, 46.0) * (1.0 + 0.1 * sin(age * 18.0))
	draw_texture_rect(Comic.icon("nuke"), Rect2(spot - Vector2(s, s) * 0.5, Vector2(s, s)), false, Color(1, 1, 1, blink))
