class_name TowerRig
extends RefCounted
## One tower state made of animated layers: art/towers/<id>/<state>.png + .json
## (built by art/src/build_towers.py, where every animation option is documented).

class Layer:
	var name := ""
	var parent: Layer
	var pivot := Vector2.ZERO
	var dest := Rect2()
	var src := Rect2()
	var anim: Dictionary = {}
	var still := false     # no animation of its own
	var aims := false
	var recoil := 0.0
	# current pose
	var xf := Transform2D()
	var alpha := 1.0
	var behind := false

static var _cache: Dictionary = {}

var tex: Texture2D
var layers: Array[Layer] = []   # draw order
var solve: Array[Layer] = []    # parents before children
var muzzles: Array[Vector2] = []
var bow: Dictionary = {}
var top := -60.0
var turret: Layer               # the aiming layer, if any


static func get_rig(tower_id: String, state: String) -> TowerRig:
	var key := tower_id + ":" + state
	if _cache.has(key):
		return _cache[key]
	var rig: TowerRig = null
	var path := "res://art/towers/%s/%s" % [tower_id, state]
	if ResourceLoader.exists(path + ".png"):
		rig = TowerRig.new()
		rig._load(Data.load_json(path + ".json"), load(path + ".png"))
	_cache[key] = rig
	return rig


func _load(meta: Dictionary, texture: Texture2D) -> void:
	tex = texture
	top = float(meta.get("top", -60.0))
	bow = meta.get("bow", {})
	for m in meta.get("muzzles", [[0, -30]]):
		muzzles.append(Vector2(m[0], m[1]))
	var by_name := {}
	for m in meta["layers"]:
		var l := Layer.new()
		var r: Array = m["rect"]
		l.name = m["name"]
		l.anim = m["anim"]
		l.still = l.anim.is_empty()
		l.aims = l.anim.get("aim", false)
		l.recoil = float(l.anim.get("recoil", 0.0))
		l.pivot = Vector2(m["pivot"][0], m["pivot"][1])
		l.dest = Rect2(m["origin"][0], m["origin"][1], m["size"][0], m["size"][1])
		l.src = Rect2(r[0], r[1], r[2], r[3])
		layers.append(l)
		by_name[l.name] = l
		if l.aims and turret == null:
			turret = l
	for i in layers.size():
		var up: Variant = meta["layers"][i]["parent"]
		layers[i].parent = by_name.get(up) if up != null else null
	while solve.size() < layers.size():
		for l in layers:
			if not l in solve and (l.parent == null or l.parent in solve):
				solve.append(l)


## p: aim (radians), recoil 0..1, t, shot_age, reload 0..1, spin_boost (seconds of extra spinning), pull.
func pose(p: Dictionary) -> void:
	for l in solve:
		if l.still:
			l.xf = l.parent.xf if l.parent else Transform2D()
			l.alpha = l.parent.alpha if l.parent else 1.0
		else:
			_pose_layer(l, p)


func _pose_layer(l: Layer, p: Dictionary) -> void:
	var a := l.anim
	var t: float = p["t"]
	var rot := 0.0
	var off := Vector2.ZERO
	var sc := Vector2.ONE
	l.alpha = 1.0
	l.behind = false
	if l.aims:
		var dir := Vector2.from_angle(p["aim"])
		rot = p["aim"]
		if dir.x < 0.0:
			sc.y = -1.0
		off -= dir * l.recoil * float(p["recoil"]) * float(p["recoil"])
	if a.has("spin"):
		rot += float(a["spin"]) * (t + (float(a.get("spin_fire", 1.0)) - 1.0) * float(p["spin_boost"]))
	if a.has("bob"):
		off.y += float(a["bob"]) * sin(t * float(a.get("bob_speed", 2.0)) + float(a.get("bob_phase", 0.0)))
	if a.has("sway"):
		rot += float(a["sway"]) * sin(t * float(a.get("sway_speed", 2.0)) + float(a.get("sway_phase", 0.0)))
	if a.has("pulse"):
		sc *= 1.0 + float(a["pulse"]) * sin(t * float(a.get("pulse_speed", 3.0)))
	if a.has("glow"):
		l.alpha = maxf(lerpf(float(a["glow"]), 1.0, 0.5 + 0.5 * sin(t * float(a.get("glow_speed", 3.0)))), minf(1.0, float(p["fire"]) * 2.0))
	if a.has("orbit"):
		var q := t * float(a.get("orbit_speed", 1.0)) + float(a.get("orbit_phase", 0.0))
		off += Vector2(cos(q) * float(a["orbit"][0]), sin(q) * float(a["orbit"][1]))
		l.behind = sin(q) < 0.0
	if a.has("fire_move"):
		off += Vector2(a["fire_move"][0], a["fire_move"][1]) * float(p["fire"])
	if a.has("fire_scale"):
		sc *= lerpf(1.0, float(a["fire_scale"]), float(p["fire"]))
	if a.has("reload"):
		var k := clampf((float(p["reload"]) - 0.3) / 0.6, 0.0, 1.0)
		l.alpha = 1.0 if k > 0.0 else 0.0
		off += Vector2(a["reload"][0], a["reload"][1]) * (1.0 - ease(k, 0.35))
	if a.get("nock", false):
		l.alpha = 1.0 if float(p["pull"]) > 0.0 else 0.0
		off.x += (float(bow["rest"]) - float(bow["drawn"])) * (1.0 - float(p["pull"]))
	l.xf = Transform2D(rot, sc, 0.0, l.pivot + off).translated_local(-l.pivot)
	if l.parent:
		l.xf = l.parent.xf * l.xf
		l.alpha *= l.parent.alpha


func draw(ci: CanvasItem, base: Transform2D, p: Dictionary, tint: Color = Color.WHITE) -> void:
	pose(p)
	for l in layers:
		if l.behind:
			_quad(ci, base, l, tint)
	for l in layers:
		if not l.behind:
			_quad(ci, base, l, tint)
			if l == turret and not bow.is_empty():
				_draw_bow(ci, base * l.xf, l.pivot.y, p)
	ci.draw_set_transform(Vector2.ZERO)


func _quad(ci: CanvasItem, base: Transform2D, l: Layer, tint: Color) -> void:
	if l.alpha <= 0.01:
		return
	tint.a *= l.alpha
	ci.draw_set_transform_matrix(base * l.xf)
	ci.draw_texture_rect_region(tex, l.dest, l.src, tint)


## Where shot number i leaves the tower, relative to the pad centre.
func muzzle(p: Dictionary, i: int = 0) -> Vector2:
	var m: Vector2 = muzzles[i % muzzles.size()]
	if turret == null:
		return m
	pose(p)
	return turret.xf * m


## The crossbow's limbs and string, bent by how far the string is pulled (0 rest, 1 drawn).
func _draw_bow(ci: CanvasItem, xf: Transform2D, y: float, p: Dictionary) -> void:
	var pull: float = p["pull"]
	var age: float = p["shot_age"]
	var x := float(bow["x"])
	var span := float(bow["span"]) * (1.0 - 0.17 * pull)
	var tip_x := x - float(bow["sweep"]) - 5.0 * pull
	var nock_x := lerpf(minf(float(bow["rest"]), tip_x + 1.0), float(bow["drawn"]), pull)
	if age < 0.3:  # the string thrums after release
		nock_x += sin(age * 95.0) * 5.0 * exp(-age * 16.0)
	var w := float(bow["w"])
	var cols: Array = bow["colors"]
	ci.draw_set_transform_matrix(xf)
	var nock := Vector2(nock_x, y)
	for side in [-1.0, 1.0]:
		ci.draw_line(Vector2(tip_x, y + span * side), nock, Comic.INK, 3.0)
	for side in [-1.0, 1.0]:
		ci.draw_line(Vector2(tip_x, y + span * side), nock, Color("efe6d0"), 1.3)
	for side in [-1.0, 1.0]:
		var a := Vector2(tip_x, y + span * side)
		var c := Vector2(x + 6.0 + 4.0 * pull, y + span * 0.5 * side)
		var b := Vector2(x, y)
		var pts := PackedVector2Array()
		for i in 11:
			var t := i / 10.0
			pts.append(a.lerp(c, t).lerp(c.lerp(b, t), t))
		ci.draw_polyline(pts, Comic.INK, w + 3.6)
		ci.draw_polyline(pts, Color(cols[1]), w)
		var lit := PackedVector2Array()
		for q in pts:
			lit.append(q + Vector2(-w * 0.2, -w * 0.2))
		ci.draw_polyline(lit, Color(cols[0]), w * 0.3)
		ci.draw_circle(a, 3.4, Comic.INK)
		ci.draw_circle(a, 2.0, Color("d9a521"))
