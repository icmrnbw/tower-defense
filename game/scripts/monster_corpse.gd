class_name MonsterCorpse
extends Node2D
## A dying monster. How it dies depends on what killed it: acid melts it, fire chars it,
## explosions tear the drawing apart, frost shatters it, lightning burns it to a silhouette.

const LIFE := {"physical": 0.7, "blast": 0.75, "nuke": 0.9, "poison": 0.9, "fire": 0.95, "energy": 0.65, "frost": 0.7}

var rig: MonsterRig
var style := "biped"
var cause := "physical"
var flying := false
var flip := 1.0
var unit := 1.0
var feet := Vector2.ZERO
var phase := 0.0
var t := 0.0
var life := 0.7
var trail := PackedVector2Array()


func setup(e: Enemy) -> void:
	rig = e.rig
	style = rig.style
	flying = e.flying
	flip = e.flip
	unit = e.rig_scale()
	feet = e.feet()
	phase = e.walk_phase
	position = e.position
	z_index = e.z_index
	cause = e.last_type if LIFE.has(e.last_type) else "physical"
	if e.freeze_time > 0.0:
		cause = "frost"
	life = LIFE[cause]
	if style == "worm":
		trail = e.worm_trail()


func _process(delta: float) -> void:
	t += delta
	if t >= life:
		queue_free()
	queue_redraw()


func _draw() -> void:
	var k := clampf(t / life, 0.0, 1.0)
	var alpha := 1.0 - smoothstep(0.6, 1.0, k)
	var stand := Transform2D(0.0, Vector2(flip, 1.0) * unit, 0.0, feet)
	rig.trail = trail
	match cause:
		"blast", "nuke":
			var ink := Color(Comic.INK, 1.0) if cause == "nuke" or t < 0.05 else Color(Comic.INK, 0.55)
			rig.draw_exploded(self, stand, phase, 0.0, ease(k, 0.75), Color(1, 1, 1, alpha), ink)
		"frost":
			var chill := Color(0.68, 0.92, 1.0, 0.75)
			if t < 0.1:
				rig.draw(self, stand, phase, 0.0, 0.0, Color.WHITE, Color(1, 1, 1, 0.95))
			else:
				rig.draw_exploded(self, stand, phase, 0.0, (k - 0.14) / 0.86 * 0.8, Color(1, 1, 1, alpha), chill)
		"poison":
			# melts into its own puddle
			var sink := smoothstep(0.1, 1.0, k)
			var xf := Transform2D(0.0, Vector2(flip * (1.0 + 0.45 * sink), 1.0 - 0.9 * sink) * unit, 0.05 * sin(t * 24.0) * (1.0 - k), feet)
			rig.draw(self, xf, phase, 0.0, 0.0, Color(1, 1, 1, alpha), Color(0.6, 0.86, 0.1, 0.35 + 0.6 * sink))
			for i in 5:
				var q := fmod(k * 2.0 + i * 0.2, 1.0)
				var p := feet + Vector2((i - 2) * 6.0, -rig.height * unit * (1.0 - sink) * (0.5 + 0.5 * q))
				draw_circle(p, 4.5 * (1.0 - q) + 1.0, Color(Comic.INK, alpha))
				draw_circle(p, 3.0 * (1.0 - q), Color(Comic.TOXIC, alpha))
		"fire":
			# chars black, then crumbles to ash
			var fall := smoothstep(0.45, 1.0, k)
			var xf := Transform2D(0.0, Vector2(flip * (1.0 + 0.15 * fall), 1.0 - 0.85 * fall) * unit, 0.12 * fall * flip, feet)
			rig.draw(self, xf, phase, 0.0, 0.0, Color(1, 1, 1, alpha), Color(0.06, 0.04, 0.05, minf(1.0, k * 3.5)))
			if k < 0.6:
				for i in 3:
					Comic.draw_frame(self, "flame", (int(t * 16.0) + i * 3) % 10, feet + Vector2((i - 1) * rig.height * unit * 0.2, -3),
							Vector2.ONE * rig.height * unit / 62.0 * (1.0 - k))
		"energy":
			var white := int(t * 28.0) % 2 == 0 and t < 0.3
			rig.draw(self, _topple(maxf(0.0, t - 0.25)), phase, 0.0, 0.0, Color(1, 1, 1, alpha), Color(0.85, 0.92, 1.0, 1.0) if white else Color(Comic.INK, 0.95))
		_:
			var flash := Color(1, 1, 1, 0.9 * (1.0 - clampf(t / 0.12, 0.0, 1.0)))
			rig.draw(self, _topple(t), phase, t, 0.0, Color(1, 1, 1, alpha), flash)


## Knocked over: fliers tumble out of the sky, walkers are thrown on their backs.
func _topple(time: float) -> Transform2D:
	var fall := ease(clampf(time / 0.3, 0.0, 1.0), 0.4)
	var push := Vector2(-flip * 16.0 * fall, -14.0 * sin(clampf(time / 0.3, 0.0, 1.0) * PI))
	if flying:
		return Transform2D(-flip * fall * 1.6, Vector2(flip, 1.0) * unit, 0.0, feet + push + Vector2(0, 70.0 * time * time))
	if style == "float":
		return Transform2D(0.0, Vector2(flip * (1.0 - 0.6 * fall), 1.0 + 0.5 * fall) * unit, 0.0, feet - Vector2(0, 26.0 * fall))
	if style == "worm":
		return Transform2D(0.0, Vector2(flip, 1.0 - 0.7 * fall) * unit, 0.0, feet)
	return Transform2D(-flip * fall * 1.4, Vector2(flip, 1.0) * unit, 0.0, feet + push)
