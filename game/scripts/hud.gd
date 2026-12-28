class_name Hud
extends CanvasLayer
## Touch-first HUD drawn as comic panels: top bar, build menu, upgrade menu, nuke button,
## boss introduction, captions and the end page.

const TARGET_LABELS := {"first": "First", "last": "Last", "strong": "Strongest", "weak": "Weakest", "closest": "Closest"}

var game: Node
var root: Control
var gold_label: Label
var lives_label: Label
var lives_tag: Control
var wave_label: Label
var wave_button: Button
var speed_button: Button
var pause_button: Button
var nuke_button: NukeButton
var build_menu: PanelContainer
var upgrade_menu: PanelContainer
var caption: PanelContainer
var caption_label: Label
var caption_time := 0.0
var boss_bar: BossBar
var pain: ColorRect
var end_panel: Control

var _menu_key := ""
var _cost_buttons: Array = []  # [Button, cost]


func setup(game_ref: Node) -> void:
	game = game_ref
	layer = 2
	process_mode = Node.PROCESS_MODE_ALWAYS
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = Comic.theme()
	add_child(root)
	pain = ColorRect.new()
	pain.set_anchors_preset(Control.PRESET_FULL_RECT)
	pain.color = Color(0.6, 0.02, 0.04, 0.0)
	pain.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(pain)
	_build_top_bar()

	nuke_button = NukeButton.new()
	nuke_button.game = game
	nuke_button.pressed.connect(func(): game.toggle_nuke_aim())
	root.add_child(nuke_button)
	place_nuke_button.call_deferred()

	boss_bar = BossBar.new()
	boss_bar.game = game
	root.add_child(boss_bar)
	build_menu = _panel()
	upgrade_menu = _panel()

	caption = PanelContainer.new()
	caption.add_theme_stylebox_override("panel", Comic.box("paper", Vector2(20, 8)))
	caption.mouse_filter = Control.MOUSE_FILTER_IGNORE
	caption_label = Comic.label("", 28, Comic.INK, true)
	caption_label.add_theme_constant_override("outline_size", 0)
	caption.add_child(caption_label)
	caption.visible = false
	root.add_child(caption)
	game.changed.connect(refresh)
	_level_intro()


## The Back button of the phone: closes what is open, then pauses. Never leaves a battle by accident.
func _notification(what: int) -> void:
	if what != NOTIFICATION_WM_GO_BACK_REQUEST or game == null:
		return
	if game.aiming_nuke:
		game.toggle_nuke_aim()
	elif end_panel:
		game.go_to_menu()
	elif game.selected_pad >= 0:
		game.deselect()
	else:
		_on_pause()


## Bottom left, unless a build pad lies under it on this map and screen.
func place_nuke_button() -> void:
	var view := root.get_viewport_rect().size
	var s := nuke_button.size
	var side := Comic.notch(view)
	var left := 10.0 + side.x
	var right := view.x - s.x - 10.0 - side.y
	var low := view.y - s.y - 10.0
	var spots := [Vector2(left, low), Vector2(right, low), Vector2(left, 74), Vector2(right, 74), Vector2(left, view.y * 0.5)]
	for at in spots:
		var free := true
		for p in game.pads:
			if Rect2(at, s).grow(24.0).has_point(game.base_offset + p * game.world.scale.x):
				free = false
		if free:
			nuke_button.position = at
			return
	nuke_button.position = spots[0]


func _panel() -> PanelContainer:
	var p := PanelContainer.new()
	p.visible = false
	root.add_child(p)
	return p


func _button(text: String, cb: Callable, min_w: float = 110.0, kind: String = "btn", icon_name: String = "") -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(min_w, 50)
	if kind != "btn":
		Comic.style_button(b, kind)
	if icon_name != "":
		b.icon = Comic.icon(icon_name)
		b.expand_icon = true
		b.add_theme_constant_override("icon_max_width", 30)
	b.pressed.connect(cb)
	return b


## A button whose face is built from other controls.
func _card(kind: String, min_size: Vector2, cb: Callable) -> Array:
	var b := Button.new()
	b.custom_minimum_size = min_size
	Comic.style_button(b, kind)
	b.pressed.connect(cb)
	var pad := MarginContainer.new()
	pad.set_anchors_preset(Control.PRESET_FULL_RECT)
	pad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for side in {"left": 5, "top": 5, "right": 9, "bottom": 9}:
		pad.add_theme_constant_override("margin_" + side, {"left": 5, "top": 5, "right": 9, "bottom": 9}[side])
	b.add_child(pad)
	var col := VBoxContainer.new()
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", -2)
	pad.add_child(col)
	return [b, col]


func _centered(l: Label) -> Label:
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return l


func _price(cost: int, size: int = 22) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 3)
	row.add_child(Comic.image(Comic.icon("gold"), size + 2))
	row.add_child(Comic.label(str(cost), size, Comic.GOLD, true))
	return row


# ---------------------------------------------------------------- top bar

func _tag(icon_name: String, color: Color, min_w: float) -> Array:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Comic.box("panel", Vector2(10, 3)))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.custom_minimum_size = Vector2(min_w, 50)
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 6)
	p.add_child(row)
	row.add_child(Comic.image(Comic.icon(icon_name), 34))
	var l := Comic.label("", 28, color, true)
	row.add_child(l)
	return [p, l]


func _build_top_bar() -> void:
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE, Control.PRESET_MODE_MINSIZE, 12)
	row.add_theme_constant_override("separation", 16)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(row)
	var side := Comic.notch(root.get_viewport_rect().size)
	row.offset_left += side.x
	row.offset_right -= side.y
	row.add_child(_button("", func(): game.go_to_menu(), 62, "btn", "map"))
	var gold := _tag("gold", Comic.GOLD, 124)
	gold_label = gold[1]
	var lives := _tag("lives", Color("ff6a5c"), 96)
	lives_label = lives[1]
	lives_tag = lives[0]
	var wave := _tag("wave", Comic.PAPER, 120)
	wave_label = wave[1]
	for t in [gold, lives, wave]:
		row.add_child(t[0])
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	spacer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(spacer)
	wave_button = _button("Start", func(): game.call_next_wave(), 250, "btn_hot")
	speed_button = _button("x1", _on_speed, 76, "btn", "fast")
	pause_button = _button("", _on_pause, 62, "btn", "pause")
	for b in [wave_button, speed_button, pause_button]:
		row.add_child(b)


func _on_speed() -> void:
	game.set_speed(game.speed % 3 + 1)
	speed_button.text = "x%d" % game.speed


func _on_pause() -> void:
	get_tree().paused = not get_tree().paused
	pause_button.icon = Comic.icon("play" if get_tree().paused else "pause")
	if get_tree().paused:
		flash("Meanwhile... nothing moves.")


# ---------------------------------------------------------------- captions

## A paper caption box, like the narrator's voice in a comic.
func flash(text: String) -> void:
	if text == "":
		return
	caption_label.text = text
	caption.visible = true
	caption.reset_size()
	caption.position = Vector2((root.get_viewport_rect().size.x - caption.size.x) * 0.5, 82)
	caption.pivot_offset = caption.size * 0.5
	caption.rotation = randf_range(-0.02, 0.02)
	caption.scale = Vector2(1.25, 0.6)
	create_tween().tween_property(caption, "scale", Vector2.ONE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	caption.modulate.a = 1.0
	caption_time = 2.0


func nuke_ready() -> void:
	flash("The nuke is ready.")


func hurt(amount: int) -> void:
	pain.color.a = minf(0.2 + 0.06 * amount, 0.55)
	create_tween().tween_property(pain, "color:a", 0.0, 0.45)
	lives_tag.pivot_offset = lives_tag.size * 0.5
	lives_tag.scale = Vector2(1.35, 1.35)
	create_tween().tween_property(lives_tag, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## Opening caption with the issue number and, when a tower is new, its card.
func _level_intro() -> void:
	flash("Issue %d: %s" % [game.level_number, game.level.get("name", "")])
	caption_time = 3.2
	var fresh := []
	for id in game.available_towers:
		if int(Data.towers[id].get("unlock", 1)) == game.level_number and game.level_number > 1:
			fresh.append(id)
	if fresh.is_empty():
		return
	var id: String = fresh[0]
	var card := PanelContainer.new()
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(card)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	card.add_child(row)
	row.add_child(Comic.image(Comic.tower_icon(id, "1"), 112))
	var col := VBoxContainer.new()
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 0)
	row.add_child(col)
	col.add_child(Comic.label("NEW WEAPON", 22, Comic.TOXIC, true))
	col.add_child(Comic.label(Data.towers[id]["name"], 36, Comic.PAPER, true))
	var about := Comic.label(Data.towers[id].get("desc", ""), 17, Comic.BONE)
	col.add_child(about)
	card.reset_size()
	var view := root.get_viewport_rect().size
	var at := Vector2((view.x - card.size.x) * 0.5, 150)
	card.position = at + Vector2(0, -60)
	card.modulate.a = 0.0
	var tw := create_tween()
	tw.tween_property(card, "modulate:a", 1.0, 0.15)
	tw.parallel().tween_property(card, "position", at, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(3.4)
	tw.tween_property(card, "modulate:a", 0.0, 0.3)
	tw.tween_callback(card.queue_free)


func boss_intro(enemy_id: String) -> void:
	var intro := BossIntro.new()
	intro.setup(enemy_id)
	root.add_child(intro)
	root.move_child(intro, 1)


# ---------------------------------------------------------------- per-frame

func tick() -> void:
	_update_wave_button()


func _process(delta: float) -> void:
	if caption_time > 0.0:
		caption_time -= delta / maxf(Engine.time_scale, 0.01)
		caption.modulate.a = clampf(caption_time / 0.35, 0.0, 1.0)
		caption.visible = caption_time > 0.0


func _update_wave_button() -> void:
	var waves: int = game.level["waves"].size()
	if game.wave_index < 0:
		wave_button.text = "START BATTLE"
		wave_button.disabled = false
	elif game.can_call_wave():
		wave_button.text = "NEXT WAVE  +%d  (%d)" % [game.early_bonus(), ceili(game.countdown)]
		wave_button.disabled = false
	elif game.wave_index >= waves - 1:
		wave_button.text = "FINAL WAVE"
		wave_button.disabled = true
	else:
		wave_button.text = "THEY ARE COMING..."
		wave_button.disabled = true


func refresh() -> void:
	gold_label.text = str(game.gold)
	lives_label.text = str(game.lives)
	wave_label.text = "%d/%d" % [maxi(game.wave_index + 1, 0), game.wave_count()]
	var pad: int = game.selected_pad
	var t: Tower = game.tower_at(pad)
	var key := "" if pad < 0 else "%d:%s:%s:%d" % [pad, t.state if t else "-", t.target_mode if t else "", game.sell_value(t) if t else 0]
	if key != _menu_key:
		_menu_key = key
		_rebuild_menus(pad, t)
	for entry in _cost_buttons:
		entry[0].disabled = game.gold < entry[1]
		entry[0].get_child(0).modulate = Color(1, 1, 1, 1) if game.gold >= entry[1] else Color(0.55, 0.52, 0.56, 0.75)
	game.overlay.queue_redraw()


# ---------------------------------------------------------------- menus

func _clear(panel: PanelContainer) -> void:
	for c in panel.get_children():
		panel.remove_child(c)
		c.queue_free()


func _rebuild_menus(pad: int, t: Tower) -> void:
	_cost_buttons.clear()
	_clear(build_menu)
	_clear(upgrade_menu)
	build_menu.visible = pad >= 0 and t == null
	upgrade_menu.visible = pad >= 0 and t != null
	if pad < 0:
		return
	if t == null:
		_fill_build_menu(pad)
		_place(build_menu, pad)
	else:
		_fill_upgrade_menu(pad, t)
		_place(upgrade_menu, pad)


func _fill_build_menu(pad: int) -> void:
	var grid := GridContainer.new()
	var n: int = game.available_towers.size()
	grid.columns = n if n <= 6 else ceili(n / 2.0)
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 14)
	build_menu.add_child(grid)
	for id in game.available_towers:
		var cost := int(Data.towers[id]["states"]["1"]["cost"])
		var card := _card("panel_light", Vector2(112, 128), func(): game.build(pad, id))
		card[1].add_child(Comic.image(Comic.tower_icon(id, "1"), 76))
		card[1].add_child(_centered(Comic.label(Data.towers[id]["name"], 15)))
		card[1].add_child(_price(cost, 20))
		grid.add_child(card[0])
		_cost_buttons.append([card[0], cost])


func _fill_upgrade_menu(pad: int, t: Tower) -> void:
	var nexts := t.next_states()
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 18)
	upgrade_menu.add_child(row)

	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 2)
	row.add_child(left)
	left.add_child(Comic.image(Comic.tower_icon(t.tower_id, t.state), 104))
	left.add_child(LevelStuds.make(t))

	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 6)
	row.add_child(col)
	col.add_child(Comic.label(t.stats["label"], 26, Comic.GOLD, true))
	var rows := GridContainer.new()
	rows.columns = 2
	rows.add_theme_constant_override("h_separation", 14)
	rows.add_theme_constant_override("v_separation", 0)
	col.add_child(rows)
	for s in _stat_rows(t, nexts[0] if nexts.size() == 1 else ""):
		rows.add_child(s)
	var actions := HBoxContainer.new()
	actions.add_theme_constant_override("separation", 14)
	col.add_child(actions)
	if t.kind() not in ["aura", "pulse"]:
		var aim := _button(TARGET_LABELS[t.target_mode], func():
			t.cycle_target_mode()
			refresh(), 134, "btn", "target")
		aim.add_theme_font_size_override("font_size", 19)
		actions.add_child(aim)
		var gap := Control.new()  # keeps SELL away from the button that is tapped again and again
		gap.custom_minimum_size.x = 14
		actions.add_child(gap)
	var sell := _button("+%d" % game.sell_value(t), func(): game.sell(pad), 100, "btn", "sell")
	sell.add_theme_font_size_override("font_size", 19)
	actions.add_child(sell)

	if nexts.is_empty():
		var maxed := Comic.label("MAX\nLEVEL", 34, Comic.TOXIC, true)
		maxed.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		row.add_child(_centered(maxed))
	for s in nexts:
		var st: Dictionary = t.def["states"][s]
		var cost := int(st["cost"])
		var kind := "btn_gold" if nexts.size() == 1 else "btn_toxic" if s.ends_with("a") else "btn_hot"
		var card := _card(kind, Vector2(134, 172), func(): game.upgrade(pad, s))
		card[1].add_child(_centered(Comic.label("UPGRADE" if nexts.size() == 1 else String(st.get("branch", "")).to_upper(), 21, Comic.PAPER, true)))
		card[1].add_child(Comic.image(Comic.tower_icon(t.tower_id, s), 84))
		if nexts.size() == 2:
			var about := _centered(Comic.label(st.get("desc", ""), 13))
			about.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			about.add_theme_constant_override("line_spacing", -4)
			card[1].add_child(about)
		card[1].add_child(_price(cost))
		row.add_child(card[0])
		_cost_buttons.append([card[0], cost])


## One line per number that matters: icon, value now and, in green, the value after the upgrade.
func _stat_rows(t: Tower, next: String) -> Array:
	var now: Dictionary = t.stats
	var then: Dictionary = t.def["states"][next] if next != "" else {}
	var dmg := t.damage_mult * t.node_bonus
	var out := []
	var add := func(icon_name: String, key: String, fmt: String, mult: float = 1.0) -> void:
		var a := float(now.get(key, 0.0)) * mult
		var b := float(then.get(key, 0.0)) * mult if next != "" else a
		if a <= 0.0 and b <= 0.0:
			return
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 5)
		line.add_child(Comic.image(Comic.icon(icon_name), 28))
		line.add_child(Comic.label(fmt % a, 18))
		if next != "" and not is_equal_approx(a, b):
			line.add_child(Comic.label("> " + fmt % b, 18, Comic.TOXIC))
		out.append(line)
	add.call("damage", "damage", "%d", dmg)
	add.call("damage", "dps_max", "%d/s", dmg)
	add.call("buff", "damage_mult", "x%.2f")
	add.call("rate", "rate", "%.1f/s", t.rate_mult)
	add.call("rate", "rate_mult", "x%.2f")
	add.call("range", "range", "%d", t.range_mult * game.range_factor)
	add.call("splash", "splash", "%d")
	add.call("chain", "chains", "%d")
	add.call("slow", "slow", "%d%%", 100.0)
	add.call("burn", "burn_dps", "%d/s", dmg)
	add.call("acid", "poison_dps", "%d/s", dmg)
	add.call("rad" if t.def["damage_type"] == "nuke" else "burn" if t.def["damage_type"] == "fire" else "acid", "pool_dps", "%d/s", dmg)
	add.call("gold", "gold_mult", "x%.1f")
	if t.hits_air() and t.kind() != "aura":
		var line := HBoxContainer.new()
		line.add_child(Comic.image(Comic.icon("air"), 28))
		line.add_child(Comic.label("hits air" if t.hits_ground() else "air only", 16, Comic.BONE))
		out.append(line)
	return out


func _place(panel: PanelContainer, pad: int) -> void:
	panel.reset_size()
	var screen: Vector2 = game.base_offset + game.pads[pad] * game.world.scale.x
	var view := root.get_viewport_rect().size
	var k: float = game.world.scale.y
	var pos := screen + Vector2(-panel.size.x * 0.5, 50.0 * k)
	if pos.y + panel.size.y > view.y - 6:
		pos.y = screen.y - (96.0 if game.tower_at(pad) else 44.0) * k - panel.size.y
	if pos.y < 64.0:  # no room above or below: sit beside the pad
		pos.y = clampf(screen.y - panel.size.y * 0.5, 66.0, view.y - panel.size.y - 6.0)
		pos.x = screen.x + 60.0 * k if screen.x < view.x * 0.5 else screen.x - 60.0 * k - panel.size.x
	pos.x = clampf(pos.x, 6, view.x - panel.size.x - 6)
	panel.position = pos
	panel.pivot_offset = screen - pos
	panel.scale = Vector2(0.6, 0.6)
	create_tween().tween_property(panel, "scale", Vector2.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


# ---------------------------------------------------------------- end screen

func show_end(victory: bool, stars: int) -> void:
	build_menu.visible = false
	upgrade_menu.visible = false
	nuke_button.visible = false
	var shade := ColorRect.new()
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.color = Color(Comic.INK, 0.0)
	root.add_child(shade)
	create_tween().tween_property(shade, "color:a", 0.72, 0.4)
	end_panel = PanelContainer.new()
	root.add_child(end_panel)
	var col := VBoxContainer.new()
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 8)
	end_panel.add_child(col)
	col.add_child(_centered(Comic.label("THE LINE HOLDS!" if victory else "THE END...", 66, Comic.GOLD if victory else Color("e0302e"), true)))
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_child(row)
	if victory:
		for i in 3:
			var star := Comic.image(Comic.icon("star" if i < stars else "star_empty"), 104)
			star.pivot_offset = Vector2(52, 52)
			star.scale = Vector2.ZERO
			row.add_child(star)
			var tw := create_tween()
			tw.tween_interval(0.35 + 0.28 * i)
			tw.tween_property(star, "scale", Vector2.ONE, 0.32).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	else:
		row.add_child(Comic.image(Comic.tex("res://art/words/doom.png"), 210))
	var note := "Lives left: %d" % game.lives if victory else "Overrun in wave %d of %d" % [game.wave_index + 1, game.wave_count()]
	col.add_child(_centered(Comic.label(note, 26)))
	var buttons := HBoxContainer.new()
	buttons.alignment = BoxContainer.ALIGNMENT_CENTER
	buttons.add_theme_constant_override("separation", 18)
	col.add_child(buttons)
	buttons.add_child(_button("Map", func(): game.go_to_menu(), 140, "btn", "map"))
	buttons.add_child(_button("Retry", func(): game.restart(), 150, "btn" if victory else "btn_hot"))
	var next_id := Data.next_level_id(Data.current_level)
	if victory and next_id != "":
		buttons.add_child(_button("Next issue", func(): game.go_to_level(next_id), 200, "btn_toxic", "play"))
	end_panel.reset_size()
	end_panel.pivot_offset = end_panel.size * 0.5
	end_panel.position = (root.get_viewport_rect().size - end_panel.size) * 0.5
	end_panel.rotation = -0.02
	end_panel.scale = Vector2(1.6, 1.6)
	end_panel.modulate.a = 0.0
	var pop := create_tween()
	pop.tween_property(end_panel, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pop.parallel().tween_property(end_panel, "modulate:a", 1.0, 0.15)


# ---------------------------------------------------------------- small drawn widgets

## Diamond studs showing the tower level, five in all.
class LevelStuds extends Control:
	var level := 1
	var color := Comic.GOLD

	static func make(t: Tower) -> LevelStuds:
		var s := LevelStuds.new()
		s.level = t.level_number()
		s.color = Comic.GOLD if s.level < 4 else Comic.TOXIC if t.state.ends_with("a") else Color("ff5236")
		s.custom_minimum_size = Vector2(104, 24)
		return s

	func _draw() -> void:
		for i in 5:
			var p := Vector2(14 + i * 19.0, 12)
			for q in [[10.0, Comic.INK], [6.5, color if i < level else Color("3a363f")]]:
				var r: float = q[0]
				draw_colored_polygon(PackedVector2Array([p + Vector2(0, -r), p + Vector2(r, 0), p + Vector2(0, r), p + Vector2(-r, 0)]), q[1])


## Health of the living boss, across the top of the page.
class BossBar extends Control:
	var game: Node
	var boss: Enemy
	var shown := 1.0

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	func _process(delta: float) -> void:
		if not is_instance_valid(boss) or not boss.alive:
			boss = null
			for e in get_tree().get_nodes_in_group("enemies"):
				if e.is_boss and e.alive:
					boss = e
					shown = 1.0
					break
		visible = boss != null
		if boss:
			shown = lerpf(shown, boss.hp_ratio(), minf(1.0, delta * 5.0))
			queue_redraw()

	func _draw() -> void:
		if boss == null:
			return
		var w := 460.0
		var at := Vector2((size.x - w) * 0.5, 96)
		draw_colored_polygon(PackedVector2Array([at + Vector2(-9, -6), at + Vector2(w + 12, -9), at + Vector2(w + 6, 25), at + Vector2(-13, 23)]), Comic.INK)
		draw_rect(Rect2(at, Vector2(w, 16)), Color("3b1214"))
		draw_rect(Rect2(at, Vector2(w * shown, 16)), Color("f3d9a0"))
		draw_rect(Rect2(at, Vector2(w * boss.hp_ratio(), 16)), Color("c81f24"))
		draw_rect(Rect2(at, Vector2(w * boss.hp_ratio(), 5)), Color("ff6a5c"))
		for i in range(1, 10):
			draw_line(at + Vector2(w * i / 10.0, 0), at + Vector2(w * i / 10.0 - 3, 16), Color(Comic.INK, 0.7), 2.0)
		if boss.shield > 0.0:
			draw_rect(Rect2(at + Vector2(0, 17), Vector2(w * clampf(boss.shield / maxf(boss.max_shield, boss.max_hp * 0.15), 0.0, 1.0), 4)), Color("7fc8ff"))
		Comic.draw_text(self, String(boss.def["name"]).to_upper(), at + Vector2(w * 0.5, 1), 26, Comic.PAPER, 9)


## A torn panel with the boss portrait slides across the page when it arrives.
class BossIntro extends Control:
	const LIFE := 2.6
	var t := 0.0
	var boss_name := ""
	var portrait: Texture2D

	func setup(enemy_id: String) -> void:
		var def: Dictionary = Data.enemies[enemy_id]
		boss_name = String(def["name"]).to_upper()
		portrait = Comic.tex("res://art/portraits/%s.png" % def.get("art", enemy_id))
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_FULL_RECT)

	func _process(delta: float) -> void:
		t += delta / maxf(Engine.time_scale, 0.01)
		if t >= LIFE:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var into := ease(clampf(t / 0.25, 0.0, 1.0), 0.3)
		var out := smoothstep(LIFE - 0.3, LIFE, t)
		var mid := size.y * 0.5
		var h := 130.0 * into * (1.0 - out)
		if h < 2.0:
			return
		var lean := h / 130.0  # the band closes flat instead of twisting inside out
		draw_colored_polygon(PackedVector2Array([Vector2(-10, mid - h - 22 * lean), Vector2(size.x + 10, mid - h + 26 * lean), Vector2(size.x + 10, mid + h - 12 * lean), Vector2(-10, mid + h + 24 * lean)]), Comic.INK)
		draw_colored_polygon(PackedVector2Array([Vector2(-10, mid - h - 6 * lean), Vector2(size.x + 10, mid - h + 40 * lean), Vector2(size.x + 10, mid + h - 26 * lean), Vector2(-10, mid + h + 8 * lean)]), Color("7c0f14"))
		var c := Vector2(size.x * 0.73, mid)
		for i in 30:  # speed lines bursting from behind the portrait
			var a := TAU * i / 30.0 + 0.1 * sin(i * 7.0)
			var d := Vector2.from_angle(a)
			var far := minf(1500.0, (h - 8.0) / maxf(absf(d.y), 0.02))
			if far > 150.0:
				draw_colored_polygon(PackedVector2Array([c + d * 120.0, c + d.rotated(0.03) * far, c + d.rotated(-0.03) * far]), Color(Comic.INK, 0.65))
		if portrait:
			var s := 330.0 * (1.0 + 0.05 * t)
			var x := lerpf(size.x + 300.0, c.x, into) - 14.0 * t
			var box := Rect2(x - s * 0.5, mid - s * 0.5, s, s)
			draw_texture_rect(portrait, box, false, Color(1, 1, 1, 1.0 - out))
		var tx := lerpf(-400.0, size.x * 0.30, into) + 12.0 * t
		Comic.draw_text(self, "HERE COMES", Vector2(tx, mid - 34), 34, Comic.BONE, 10)
		var font_size := 74 if boss_name.length() < 16 else 54
		Comic.draw_text(self, boss_name, Vector2(tx, mid + 36), font_size, Comic.GOLD, 18)
