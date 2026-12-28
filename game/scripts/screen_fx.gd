class_name ScreenFx
extends CanvasLayer
## Full-screen ink: a permanent vignette with halftone corners, and the two-tone
## "negative" panel that a nuclear blast burns into the page.

const PAGE := """shader_type canvas_item;
uniform float aspect = 1.78;
void fragment() {
	vec2 p = UV - 0.5;
	float d = length(p * vec2(1.0, 0.82));
	float v = smoothstep(0.40, 0.74, d);
	vec2 g = fract(mat2(vec2(0.7071, 0.7071), vec2(-0.7071, 0.7071)) * FRAGCOORD.xy / 7.0) - 0.5;
	float dots = step(length(g), v * 0.62);
	COLOR = vec4(0.043, 0.039, 0.055, clamp(v * 0.45 + dots * v * 0.55, 0.0, 0.9));
}"""

const BLAST := """shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, filter_linear;
uniform float amount = 0.0;
uniform float invert = 0.0;
uniform float white = 0.0;
void fragment() {
	vec3 c = textureLod(screen, SCREEN_UV, 0.0).rgb;
	float l = dot(c, vec3(0.30, 0.59, 0.11));
	vec2 g = fract(mat2(vec2(0.7071, 0.7071), vec2(-0.7071, 0.7071)) * FRAGCOORD.xy / 6.0) - 0.5;
	float tone = smoothstep(0.02, -0.02, length(g) * 0.5 + 0.05 - l);
	tone = mix(tone, 1.0 - tone, invert);
	vec3 two = mix(vec3(0.043, 0.039, 0.055), vec3(1.0, 0.86, 0.42), tone);
	COLOR = vec4(mix(mix(c, two, amount), vec3(1.0, 0.98, 0.9), white), 1.0);
}"""

var _blast: ColorRect
var _age := 99.0


func _ready() -> void:
	layer = 0
	_rect(PAGE)
	_blast = _rect(BLAST)
	_blast.visible = false


func _rect(code: String) -> ColorRect:
	var r := ColorRect.new()
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var shader := Shader.new()
	shader.code = code
	var m := ShaderMaterial.new()
	m.shader = shader
	r.material = m
	add_child(r)
	return r


## One white frame, a short two-tone negative, then back to colour.
func flash() -> void:
	_age = 0.0
	_blast.visible = true
	_update()


func _process(delta: float) -> void:
	if not _blast.visible:
		return
	_age += delta / maxf(Engine.time_scale, 0.01)
	_update()
	if _age > 0.75:
		_blast.visible = false


func _update() -> void:
	var m := _blast.material as ShaderMaterial
	m.set_shader_parameter("white", 1.0 - smoothstep(0.04, 0.16, _age))
	m.set_shader_parameter("invert", 1.0 if _age < 0.26 else 0.0)
	m.set_shader_parameter("amount", 1.0 - smoothstep(0.4, 0.75, _age))
