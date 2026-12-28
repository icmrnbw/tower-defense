class_name MonsterRig
extends RefCounted
## A rigged monster from art/monsters/<id>.png + .json (made by art/src/build_monsters.py).
## Parts are textured quads with a pivot and a parent; poses are procedural (sine loops),
## so one atlas per monster type and no animation files. Every part also has a white
## silhouette copy in the atlas, drawn on top for hit flashes and status tints.
## Posing runs for every monster on screen, so parts are plain typed objects with their
## animation numbers unpacked once at load time.

enum Move { NONE, SWING, KNEE, FLAP, BOB, SPIN, DRIFT, ORBIT, GLOW }

const MOVES := {"swing": Move.SWING, "knee": Move.KNEE, "flap": Move.FLAP, "bob": Move.BOB, "spin": Move.SPIN,
		"drift": Move.DRIFT, "orbit": Move.ORBIT, "glow": Move.GLOW}

class Part:
	var name := ""
	var parent: Part
	var pivot := Vector2.ZERO
	var dest := Rect2()
	var src := Rect2()
	var sil := Rect2()
	var move := Move.NONE
	var base := 0.0
	var amp := 0.0
	var amp_y := 0.0
	var freq := 1.0
	var phase := 0.0
	var speed := 1.0
	var squash := 1.0
	var casts := false
	var cast := 0.0
	# current pose
	var xf := Transform2D()
	var alpha := 1.0

static var _cache: Dictionary = {}

var id := ""
var tex: Texture2D
var style := "biped"
var height := 100.0
var fit := 3.0
var stride := 40.0
var flap_speed := 12.0
var motion: Dictionary = {}
var extra: Dictionary = {}
var parts: Array[Part] = []        # draw order (by z)
var solve_order: Array[Part] = []  # parents before children
var index: Dictionary = {}         # name -> Part


static func get_rig(rig_id: String) -> MonsterRig:
	if _cache.has(rig_id):
		return _cache[rig_id]
	var rig: MonsterRig = null
	var path := "res://art/monsters/%s" % rig_id
	if ResourceLoader.exists(path + ".png"):
		rig = MonsterRig.new()
		rig._load(rig_id, Data.load_json(path + ".json"), load(path + ".png"))
	_cache[rig_id] = rig
	return rig


func _load(rig_id: String, meta: Dictionary, texture: Texture2D) -> void:
	id = rig_id
	tex = texture
	style = meta.get("style", "biped")
	height = float(meta.get("height", 100.0))
	fit = float(meta.get("fit", 3.0))
	motion = meta.get("motion", {})
	stride = float(motion.get("stride", 40.0))
	flap_speed = float(motion.get("flap_speed", 12.0))
	extra = meta
	for m in meta["parts"]:
		var p := Part.new()
		var r: Array = m["rect"]
		var s: Array = m["sil"]
		p.name = m["name"]
		p.pivot = Vector2(m["pivot"][0], m["pivot"][1])
		p.dest = Rect2(m["origin"][0], m["origin"][1], m["size"][0], m["size"][1])
		p.src = Rect2(r[0], r[1], r[2], r[3])
		p.sil = Rect2(s[0], s[1], s[2], s[3])
		_read_anim(p, m["anim"])
		parts.append(p)
		index[p.name] = p
	for i in parts.size():
		var up: Variant = meta["parts"][i]["parent"]
		parts[i].parent = index.get(up) if up != null else null
	while solve_order.size() < parts.size():
		for p in parts:
			if not p in solve_order and (p.parent == null or p.parent in solve_order):
				solve_order.append(p)


func _read_anim(p: Part, a: Dictionary) -> void:
	p.move = MOVES.get(String(a.get("type", "")), Move.NONE)
	p.base = float(a.get("base", 0.0))
	p.phase = float(a.get("phase", 0.0))
	p.freq = float(a.get("freq", 1.0))
	p.speed = float(a.get("speed", {Move.DRIFT: 2.0, Move.GLOW: 3.0}.get(p.move, 1.0)))
	p.squash = float(a.get("squash", 1.0))
	p.casts = a.has("cast")
	p.cast = float(a.get("cast", 0.0))
	if p.move == Move.ORBIT:
		p.amp = float(a["amp"][0])
		p.amp_y = float(a["amp"][1])
	elif p.move == Move.SPIN:
		p.amp = float(a.get("rate", 1.0))
	else:
		p.amp = float(a.get("amp", 0.0))


## Screen pixels per art unit for an enemy of this radius.
func unit_scale(radius: float) -> float:
	return radius * fit / height


## Works out the local transform of every part for walk phase `ph`, time `t` and cast amount `cast`.
func pose(ph: float, t: float, cast: float) -> void:
	for p in solve_order:
		var rot := 0.0
		var off := p.pivot
		p.alpha = 1.0
		match p.move:
			Move.SWING:
				rot = p.base + p.amp * sin(p.freq * ph + p.phase)
			Move.KNEE:
				rot = p.base + p.amp * maxf(0.0, cos(ph + p.phase))
			Move.DRIFT:
				rot = p.base + p.amp * sin(t * p.speed + p.phase)
			Move.BOB:
				off.y += p.amp * sin(p.freq * ph + p.phase)
			Move.SPIN:
				rot = ph * p.amp
			Move.ORBIT:
				var q := t * p.speed + p.phase
				off += Vector2(cos(q) * p.amp, sin(q) * p.amp_y)
			Move.GLOW:
				p.alpha = lerpf(p.amp, 1.0, 0.5 + 0.5 * sin(t * p.speed + p.phase))
			Move.FLAP:
				var f := sin(t * flap_speed + p.phase)
				p.xf = Transform2D(p.base + p.amp * f, Vector2(1.0, 1.0 - 0.18 * absf(f) * p.squash), 0.0, off).translated_local(-p.pivot)
				if p.parent:
					p.xf = p.parent.xf * p.xf
				continue
		if p.casts:
			rot = lerpf(rot, p.cast, cast)
		p.xf = Transform2D(rot, off).translated_local(-p.pivot)
		if p.parent:
			p.xf = p.parent.xf * p.xf


## Root motion (offset in art units, rotation) for the current phase.
func root_motion(ph: float, t: float) -> Transform2D:
	var y := -absf(sin(ph)) * float(motion.get("bob", 0.0))
	y += sin(t * float(motion.get("hover_speed", 2.0))) * float(motion.get("hover", 0.0))
	return Transform2D(sin(ph) * float(motion.get("pitch", 0.0)), Vector2(0, y))


## Draws the monster. `base` maps art units (feet at origin, facing +x) to the canvas item.
func draw(ci: CanvasItem, base: Transform2D, ph: float, t: float, cast: float,
		modulate: Color = Color.WHITE, overlay: Color = Color(1, 1, 1, 0)) -> void:
	pose(ph, t, cast)
	if style == "worm":
		_draw_worm(ci, base, ph, modulate, overlay)
		return
	var root := base * root_motion(ph, t)
	for p in parts:
		ci.draw_set_transform_matrix(base if p.name == "shadow" else root * p.xf)
		_quad(ci, p, modulate, overlay)
	ci.draw_set_transform(Vector2.ZERO)


## Death by explosion: the drawn parts fly apart. `k` runs from 0 (whole) to 1 (gone).
func draw_exploded(ci: CanvasItem, base: Transform2D, ph: float, t: float, k: float,
		modulate: Color = Color.WHITE, overlay: Color = Color(1, 1, 1, 0)) -> void:
	pose(ph, t, 0.0)
	for i in parts.size():
		var p := parts[i]
		if p.name == "shadow":
			continue
		var is_seg := style == "worm" and p.name == "seg"
		for c in (int(extra.get("segments", 5)) if is_seg else 1):
			var mid := p.dest.get_center()
			var spin := float((i * 7 + c * 5) % 11 - 5) * 0.55
			var dir := Vector2(float((i * 5 + c * 3) % 9 - 4) / 4.0, -0.4 - float((i * 3 + c) % 5) * 0.22)
			var fly := dir * height * 1.1 * ease(k, 0.5) + Vector2(0, height * 1.5 * k * k)
			if is_seg:
				fly.x -= (c + 1) * float(extra.get("spacing", 20.0))
			ci.draw_set_transform_matrix(base * Transform2D(0.0, fly) * p.xf
					* Transform2D(spin * k, Vector2.ONE * (1.0 - 0.25 * k), 0.0, mid).translated_local(-mid))
			_quad(ci, p, modulate, overlay)
	ci.draw_set_transform(Vector2.ZERO)


func _quad(ci: CanvasItem, p: Part, modulate: Color, overlay: Color) -> void:
	modulate.a *= p.alpha
	ci.draw_texture_rect_region(tex, p.dest, p.src, modulate)
	if overlay.a > 0.01 and p.name != "shadow":
		overlay.a *= modulate.a
		ci.draw_texture_rect_region(tex, p.dest, p.sil, overlay)


## Worms: a head, a repeated body segment and a tail laid along a travelling wave.
func _draw_worm(ci: CanvasItem, base: Transform2D, ph: float, modulate: Color, overlay: Color) -> void:
	var n := int(extra.get("segments", 5))
	var spacing := float(extra.get("spacing", 20.0))
	var wave := float(extra.get("wave", 6.0))
	var taper := float(extra.get("taper", 0.06))
	var at := PackedVector2Array()
	for i in n + 2:
		at.append(Vector2(-i * spacing, -absf(sin(ph - i * 0.9)) * wave - sin(ph - i * 0.9) * wave * 0.3))
	if index.has("shadow"):
		for i in range(n + 1, -1, -1):
			ci.draw_set_transform_matrix(base * Transform2D(0.0, Vector2.ONE * (1.0 - taper * i), 0.0, Vector2(-i * spacing, 0)))
			_quad(ci, index["shadow"], modulate, overlay)
	if index.has("tail"):
		ci.draw_set_transform_matrix(base * Transform2D(sin(ph - n) * 0.3, Vector2.ONE * (1.0 - taper * n), 0.0, at[n + 1]))
		_quad(ci, index["tail"], modulate, overlay)
	for i in range(n, 0, -1):
		var tilt := (at[i - 1].y - at[i].y) / spacing * 0.6
		ci.draw_set_transform_matrix(base * Transform2D(-tilt, Vector2.ONE * (1.0 - taper * i), 0.0, at[i]))
		_quad(ci, index["seg"], modulate, overlay)
	for p in parts:
		if p.name in ["shadow", "seg", "tail"]:
			continue
		ci.draw_set_transform_matrix(base * Transform2D(0.0, at[0]) * p.xf)
		_quad(ci, p, modulate, overlay)
	ci.draw_set_transform(Vector2.ZERO)
