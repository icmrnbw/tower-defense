class_name Ambience
extends Node2D
## Weather and small life drawn over the battlefield, one mood per world:
## fog and crows, blowing sand, snow, acid rain, void ash with watching eyes.

const W := 1680.0
const H := 840.0
const ORIGIN := Vector2(-200, -60)

var game: Node
var world := 1
var t := 0.0
var bits: Array = []
var storm := 0.0


func setup(game_ref: Node, world_number: int) -> void:
	game = game_ref
	world = world_number
	var rng := RandomNumberGenerator.new()
	rng.seed = world * 77
	for i in [0, 14, 46, 60, 54, 44][world]:
		bits.append({"x": rng.randf(), "y": rng.randf(), "s": rng.randf_range(0.6, 1.4), "p": rng.randf() * TAU})


func _process(delta: float) -> void:
	t += delta
	storm = move_toward(storm, 1.0 if game.sandstorm_active > 0.0 else 0.0, delta * 1.5)
	if Engine.get_process_frames() % 2 == 0:
		queue_redraw()


func _place(b: Dictionary, vx: float, vy: float) -> Vector2:
	var s: float = b["s"]
	return ORIGIN + Vector2(fposmod(b["x"] * W + vx * t * s, W), fposmod(b["y"] * H + vy * t * s, H))


func _draw() -> void:
	match world:
		1: _vale()
		2: _dunes()
		3: _snow()
		4: _acid_rain()
		5: _void()


func _vale() -> void:
	for i in 5:  # low fog banks
		var b: Dictionary = bits[i]
		var p := _place(b, 16.0, 0.0)
		for k in 4:
			draw_set_transform(p + Vector2((k - 1.5) * 90.0, sin(k * 2.0 + b["p"]) * 14.0), 0.0, Vector2(1.0, 0.22))
			draw_circle(Vector2.ZERO, 95.0 + 25.0 * sin(k + b["p"]), Color(0.78, 0.8, 0.72, 0.035))
	draw_set_transform(Vector2.ZERO)
	for i in range(5, 11):  # crows
		var b: Dictionary = bits[i]
		var p := _place(b, 70.0, -6.0)
		var flap := sin(t * 9.0 + b["p"]) * 0.8 if fmod(t * 0.4 + b["p"], 2.0) < 1.3 else 0.35
		var s: float = 9.0 * b["s"]
		var body := Color(Comic.INK, 0.95)
		draw_circle(p + Vector2(10, 46), s * 0.5, Color(Comic.INK, 0.18))
		for side in [-1.0, 1.0]:
			var tip := p + Vector2(side * s * 1.5, -flap * s)
			draw_colored_polygon(PackedVector2Array([p + Vector2(side * s * 0.1, -s * 0.2), p + Vector2(side * s * 0.8, -flap * s * 0.9 - s * 0.25), tip, p + Vector2(side * s * 0.7, -flap * s * 0.3 + s * 0.2), p + Vector2(0, s * 0.3)]), body)
		draw_circle(p + Vector2(s * 0.25, 0), s * 0.28, body)


func _dunes() -> void:
	var power := 1.0 + 3.0 * storm
	if storm > 0.0:
		draw_rect(Rect2(ORIGIN, Vector2(W, H)), Color(0.55, 0.36, 0.16, 0.34 * storm))
	for b in bits:
		var p := _place(b, 230.0 * power, 14.0)
		var l: float = 26.0 * b["s"] * power
		draw_line(p, p + Vector2(l, sin(t + b["p"]) * 3.0), Color(0.95, 0.82, 0.56, 0.22 + 0.3 * storm), 2.0)
		if storm > 0.3:
			draw_line(p + Vector2(0, 40), p + Vector2(l * 1.6, 44), Color(Comic.INK, 0.35 * storm), 3.0)


func _snow() -> void:
	for b in bits:
		var p := _place(b, 26.0, 62.0) + Vector2(sin(t * 1.4 + b["p"]) * 12.0, 0)
		var r: float = 2.6 * b["s"]
		draw_circle(p, r + 1.2, Color(Comic.INK, 0.35))
		draw_circle(p, r, Color(0.95, 0.98, 1.0, 0.85))


func _acid_rain() -> void:
	for b in bits:
		var p := _place(b, -60.0, 620.0)
		var l: float = 20.0 * b["s"]
		draw_line(p, p + Vector2(-l * 0.1, l), Color(0.62, 0.85, 0.2, 0.32), 2.0)
	for i in 6:  # sparks from broken cables
		var k := fmod(t * 0.7 + i * 0.37, 2.4)
		if k < 0.25:
			var at := ORIGIN + Vector2(bits[i]["x"] * W, bits[i]["y"] * H)
			for q in 5:
				var d := Vector2.from_angle(q * 1.3 + i) * (8.0 + 90.0 * k)
				draw_line(at + d, at + d * 1.25 + Vector2(0, 60.0 * k * k), Color(1.0, 0.85, 0.35, 1.0 - k * 4.0), 2.5)


func _void() -> void:
	for b in bits:
		var p := _place(b, 8.0, -34.0) + Vector2(sin(t * 0.9 + b["p"]) * 16.0, 0)
		var r: float = 2.4 * b["s"]
		draw_colored_polygon(PackedVector2Array([p + Vector2(0, -r * 1.6), p + Vector2(r, 0), p + Vector2(0, r * 1.6), p + Vector2(-r, 0)]), Color(0.72, 0.42, 1.0, 0.55 + 0.35 * sin(t * 3.0 + b["p"])))
	for i in 7:  # eyes that open in the dark along the edges
		var b: Dictionary = bits[i]
		var open := clampf(sin(t * 0.5 + b["p"] * 3.0) * 2.0 - 0.6, 0.0, 1.0)
		if open <= 0.02:
			continue
		var at := Vector2(-150.0 + b["x"] * 1580.0, 48.0 if i % 2 == 0 else 708.0)
		var look := Vector2(sin(t * 0.8 + b["p"]) * 3.0, 0)
		for side in [-1.0, 1.0]:
			draw_set_transform(at + Vector2(side * 11.0, 0), side * 0.25, Vector2(1.0, 0.62 * open))
			draw_circle(Vector2.ZERO, 8.5, Comic.INK)
			draw_circle(Vector2.ZERO, 6.0, Color(0.95, 0.78, 0.25))
			draw_circle(look, 2.4, Comic.INK)
	draw_set_transform(Vector2.ZERO)
