class_name NukeButton
extends Control
## The big red-hot button for the player's nuclear strike, with a charge dial around it.

signal pressed

var game: Node
var t := 0.0
var _down := false


func _ready() -> void:
	custom_minimum_size = Vector2(112, 112)
	size = custom_minimum_size


func _process(delta: float) -> void:
	t += delta / maxf(Engine.time_scale, 0.01)
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_down = event.pressed
		if event.pressed:
			pressed.emit()
		accept_event()


func _draw() -> void:
	var c := size * 0.5
	var full: bool = game.nuke_charge >= 1.0
	var beat := 0.5 + 0.5 * sin(t * 6.0)
	var r := 47.0
	if full:
		var pts := PackedVector2Array()
		for i in 24:  # spiky glow when it is ready to drop
			pts.append(c + Vector2.from_angle(TAU * i / 24.0 + t * 0.5) * (r + (15.0 + 5.0 * beat if i % 2 == 0 else 5.0)))
		draw_colored_polygon(pts, Color("d8262c").lerp(Comic.NUKE, beat))
	draw_circle(c + Vector2(3, 5), r + 5.0, Color(Comic.INK, 0.6))
	draw_circle(c, r + 5.0, Comic.INK)
	draw_circle(c, r, Color("26232b"))
	for i in 20:
		if (i + 0.5) / 20.0 <= game.nuke_charge:
			var a := -PI / 2.0 + TAU * i / 20.0
			draw_arc(c, r - 4.0, a + 0.04, a + TAU / 20.0 - 0.04, 5, Comic.NUKE if full else Color("c8551c"), 7.0)
	draw_circle(c, r - 10.0, Color("6d1216") if game.aiming_nuke else Color("151318"))
	var s := 82.0 * (1.0 + (0.06 * beat if full else 0.0)) * (0.92 if _down else 1.0)
	draw_texture_rect(Comic.tex("res://art/ui/bomb.png"), Rect2(c - Vector2(s, s) * 0.5, Vector2(s, s)), false,
			Color.WHITE if full else Color(0.42, 0.4, 0.44))
	var label := "CANCEL" if game.aiming_nuke else "NUKE!" if full else "%d%%" % int(game.nuke_charge * 100.0)
	Comic.draw_text(self, label, Vector2(c.x, size.y - 1.0), 26, Comic.NUKE if full else Comic.BONE, 9)
