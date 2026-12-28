class_name Fx
extends Node2D
## One short-lived drawn effect: a hand-inked animation sheet, a shock ring,
## a floating number or a comic sound word (BOOM, SPLAT...).

var kind := "sheet"
var sheet := "boom"
var radius := 20.0
var color := Color.WHITE
var text := ""
var life := 0.35
var age := 0.0
var size := 1.0
var speed := 1.0
var delay := 0.0
var fade_from := 1.0  # part of the life after which the effect fades out


static func make_sheet(sheet_name: String, pos: Vector2, scale_by: float = 1.0, tint: Color = Color.WHITE, wait: float = 0.0) -> Fx:
	var fx := Fx.new()
	fx.sheet = sheet_name
	fx.position = pos
	fx.size = scale_by
	fx.color = tint
	fx.delay = wait
	fx.visible = wait <= 0.0
	fx.life = Comic.duration(sheet_name)
	return fx


static func make_ring(pos: Vector2, r: float, c: Color, duration: float = 0.45) -> Fx:
	var fx := Fx.new()
	fx.kind = "ring"
	fx.position = pos
	fx.radius = r
	fx.color = c
	fx.life = duration
	return fx


static func make_text(pos: Vector2, words: String, c: Color, font_size: int = 24) -> Fx:
	var fx := Fx.new()
	fx.kind = "text"
	fx.position = pos
	fx.text = words
	fx.radius = font_size
	fx.color = c
	fx.life = 0.8
	return fx


## A lettered sound effect from art/words, `width` pixels wide.
static func make_word(word: String, pos: Vector2, width: float, wait: float = 0.0) -> Fx:
	var fx := Fx.new()
	fx.kind = "word"
	fx.sheet = word
	fx.position = pos
	fx.radius = width
	fx.rotation = randf_range(-0.16, 0.16)
	fx.life = 0.75
	fx.delay = wait
	fx.visible = wait <= 0.0
	return fx


func _process(delta: float) -> void:
	if delay > 0.0:
		delay -= delta
		visible = false
		return
	visible = true
	age += delta * speed
	if kind == "text":
		position.y -= delta * 60.0 * maxf(0.0, 1.0 - age / life)
	if age >= life:
		queue_free()
	queue_redraw()


func _draw() -> void:
	var t := clampf(age / life, 0.0, 1.0)
	var alpha := 1.0 - smoothstep(fade_from, 1.0, t) if fade_from < 1.0 else 1.0
	match kind:
		"sheet":
			Comic.draw_frame(self, sheet, Comic.frame_at(sheet, age), Vector2.ZERO, Vector2(size, size), 0.0, Color(color, color.a * alpha))
		"ring":
			var r := radius * (0.25 + 0.75 * ease(t, 0.35))
			var w := 9.0 * (1.0 - t)
			draw_arc(Vector2.ZERO, r, 0, TAU, 56, Color(Comic.INK, 1.0 - t * t), w + 5.0)
			draw_arc(Vector2.ZERO, r, 0, TAU, 56, Color(color, 1.0 - t * t), w)
			for i in 12:  # speed dashes flying ahead of the ring
				var d := Vector2.from_angle(TAU * i / 12.0 + radius)
				draw_line(d * (r + 6.0), d * (r + 6.0 + 14.0 * (1.0 - t)), Color(Comic.INK, 0.8 * (1.0 - t)), 3.0)
		"text":
			var pop := 1.0 + 0.6 * exp(-age * 14.0)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2(pop, pop))
			Comic.draw_text(self, text, Vector2.ZERO, int(radius), Color(color, 1.0 - smoothstep(0.6, 1.0, t)), 8)
			draw_set_transform(Vector2.ZERO)
		"word":
			var tex := Comic.tex("res://art/words/%s.png" % sheet)
			var k := 1.0 + 0.9 * exp(-age * 16.0) - 0.35 * exp(-age * 30.0)
			var w := radius * k
			var h := w * tex.get_height() / tex.get_width()
			draw_texture_rect(tex, Rect2(-w * 0.5, -h * 0.5, w, h), false, Color(1, 1, 1, 1.0 - smoothstep(0.7, 1.0, t)))
