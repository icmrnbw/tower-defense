extends Control
## World map as a comic page: every level is a panel, every world an issue cover to flip to.
## Levels unlock by clearing the previous one.

const PANEL := Vector2(224, 194)
const GAP := Vector2(22, 24)
const COLS := 5

var world_index := 0
var tabs: HBoxContainer
var page: Control
var stars_label: Label
var cover: TextureRect
var _t := 0.0


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	theme = Comic.theme()
	cover = TextureRect.new()
	cover.set_anchors_preset(Control.PRESET_FULL_RECT)
	cover.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	cover.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	cover.modulate = Color(0.34, 0.32, 0.36)
	add_child(cover)
	add_child(ScreenFx.new())

	var layer := CanvasLayer.new()
	layer.layer = 1
	add_child(layer)
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.theme = theme
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(root)

	var logo := Comic.image(Comic.tex("res://art/ui/logo.png"), 0)
	logo.custom_minimum_size = Vector2(440, 176)
	var side := Comic.notch(get_viewport_rect().size)
	logo.position = Vector2(12 + side.x, 2)
	logo.size = logo.custom_minimum_size
	root.add_child(logo)

	var tag := PanelContainer.new()
	tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tag.add_theme_stylebox_override("panel", Comic.box("panel", Vector2(12, 5)))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	tag.add_child(row)
	row.add_child(Comic.image(Comic.icon("star"), 38))
	stars_label = Comic.label("", 30, Comic.GOLD, true)
	row.add_child(stars_label)
	root.add_child(tag)
	tag.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 14)
	tag.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	tag.offset_left -= side.y
	tag.offset_right -= side.y

	tabs = HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 18)
	root.add_child(tabs)
	tabs.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP, Control.PRESET_MODE_MINSIZE)
	tabs.offset_top = 184
	tabs.grow_horizontal = Control.GROW_DIRECTION_BOTH

	page = Control.new()
	page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.custom_minimum_size = Vector2(PANEL.x * COLS + GAP.x * (COLS - 1), PANEL.y * 2 + GAP.y)
	root.add_child(page)
	page.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP, Control.PRESET_MODE_MINSIZE)
	page.offset_top = 268
	page.grow_horizontal = Control.GROW_DIRECTION_BOTH

	# open on the world of the furthest unlocked level
	for i in Data.levels.size():
		if Data.is_unlocked(i):
			world_index = int(Data.levels[i]["world"]) - 1
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--world="):
			world_index = int(arg.get_slice("=", 1)) - 1
	_refresh()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--shots="):
			_screenshot(arg.get_slice("=", 1))


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		get_tree().quit()


## Screenshot mode for docs: `-- --shots=DIR` saves the world map and quits.
func _screenshot(dir: String) -> void:
	await get_tree().create_timer(1.4).timeout
	get_viewport().get_texture().get_image().save_png(dir.path_join("menu_%d.png" % (world_index + 1)))
	get_tree().quit()


func _refresh() -> void:
	stars_label.text = "%d / %d" % [Data.total_stars(), Data.levels.size() * 3]
	cover.texture = load("res://art/maps/level_%02d.webp" % (world_index * 10 + 10))
	for c in tabs.get_children():
		c.queue_free()
	for i in Data.worlds.size():
		var b := Button.new()
		b.text = "%d. %s" % [i + 1, Data.worlds[i]["name"]]
		b.custom_minimum_size = Vector2(206, 54)
		b.disabled = not Data.is_unlocked(i * 10)
		if b.disabled:
			b.icon = Comic.icon("lock")
			b.expand_icon = true
			b.add_theme_constant_override("icon_max_width", 24)
		if i == world_index:
			Comic.style_button(b, "btn_hot")
		b.pressed.connect(func():
			world_index = i
			_refresh())
		tabs.add_child(b)
	for c in page.get_children():
		page.remove_child(c)
		c.queue_free()
	for i in Data.levels.size():
		if int(Data.levels[i]["world"]) != world_index + 1:
			continue
		var k := i % 10
		var p := LevelPanel.new()
		p.setup(i)
		p.position = Vector2(k % COLS, k / COLS) * (PANEL + GAP)
		p.size = PANEL
		p.pivot_offset = PANEL * 0.5
		p.chosen.connect(_open_level)
		page.add_child(p)
		p.scale = Vector2.ZERO
		var tw := p.create_tween()
		tw.tween_interval(0.03 * k)
		tw.tween_property(p, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _open_level(id: String) -> void:
	Data.current_level = id
	get_tree().change_scene_to_file("res://scenes/main.tscn")


## One panel of the page: a slanted ink frame around a picture of the battlefield.
class LevelPanel extends Control:
	signal chosen(id: String)

	var entry: Dictionary
	var picture: Texture2D
	var boss: Texture2D
	var open := false
	var stars := 0
	var next := false
	var quad := PackedVector2Array()
	var _t := 0.0

	func setup(i: int) -> void:
		entry = Data.levels[i]
		open = Data.is_unlocked(i)
		stars = Data.stars(entry["id"])
		next = open and stars == 0
		picture = Comic.tex("res://art/maps/thumbs/%s.webp" % entry["id"])
		if entry.has("boss"):
			boss = Comic.tex("res://art/portraits/%s.png" % Data.enemies[entry["boss"]]["art"])
		# hand-cut corners: every panel leans a little differently
		var rng := RandomNumberGenerator.new()
		rng.seed = i * 31 + 5
		var w := PANEL.x
		var h := PANEL.y
		for c in [Vector2(0, 0), Vector2(w, 0), Vector2(w, h), Vector2(0, h)]:
			quad.append(c + Vector2(rng.randf_range(-4, 4), rng.randf_range(-5, 5)))

	func _process(delta: float) -> void:
		_t += delta
		if next:
			queue_redraw()

	func _gui_input(event: InputEvent) -> void:
		if open and event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
			scale = Vector2(0.95, 0.95) if event.pressed else Vector2.ONE
			if not event.pressed and Rect2(Vector2.ZERO, size).has_point(event.position):
				chosen.emit(entry["id"])

	func _grown(by: float) -> PackedVector2Array:
		var mid := size * 0.5
		var out := PackedVector2Array()
		for q in quad:
			out.append(q + Vector2(signf(q.x - mid.x), signf(q.y - mid.y)) * by)
		return out

	func _draw() -> void:
		var frame := Comic.PAPER if open else Color("5b5560")
		if next:
			frame = Comic.PAPER.lerp(Comic.NUKE, 0.5 + 0.5 * sin(_t * 5.0))
		draw_colored_polygon(Transform2D(0.0, Vector2(6, 8)) * _grown(6.0), Color(Comic.INK, 0.8))
		draw_colored_polygon(_grown(7.0), Comic.INK)
		draw_colored_polygon(_grown(4.0), frame)
		draw_colored_polygon(_grown(0.5), Comic.INK)
		var uv := PackedVector2Array([Vector2(0.12, 0.03), Vector2(0.88, 0.03), Vector2(0.88, 0.97), Vector2(0.12, 0.97)])
		var tint := Color.WHITE if open else Color(0.24, 0.22, 0.27)
		draw_polygon(_grown(-3.0), PackedColorArray([tint, tint, tint, tint]), uv, picture)
		if boss:
			var s := size.y * 1.02
			draw_texture_rect(boss, Rect2(size.x - s + 4.0, size.y - s, s, s), false, Color.WHITE if open else Color(0.05, 0.04, 0.06))
		# caption box with the issue number
		var number := str(int(entry["number"]))
		var bw := 30.0 + 13.0 * number.length()
		draw_colored_polygon(PackedVector2Array([Vector2(-7, -9), Vector2(bw + 4, -11), Vector2(bw + 1, 27), Vector2(-9, 29)]), Comic.INK)
		draw_colored_polygon(PackedVector2Array([Vector2(-3, -5), Vector2(bw, -7), Vector2(bw - 3, 23), Vector2(-5, 25)]), Color("ffd75e") if open else Color("6d6672"))
		draw_string(Comic.title_font, Vector2(0, 20), number, HORIZONTAL_ALIGNMENT_CENTER, bw - 4, 28, Comic.INK)
		if open:
			var font := Comic.body_font
			var title := String(entry["name"])
			var tw := font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x
			draw_string_outline(font, Vector2(8, size.y - 9), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, 8, Comic.INK)
			draw_string(font, Vector2(8, size.y - 9), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Comic.PAPER)
			for k in 3:
				draw_texture_rect(Comic.icon("star" if k < stars else "star_empty"), Rect2(6 + k * 32.0, size.y - 62.0, 34, 34), false)
		else:
			draw_texture_rect(Comic.icon("lock"), Rect2(size * 0.5 - Vector2(27, 27), Vector2(54, 54)), false)
