shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap;
uniform vec3 tint = vec3(1.0);
uniform float expo = 0.6;
uniform float sway = 1.0;
varying float shade;
varying float top;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float t = TIME * 1.3 + w.x * 0.35 + w.z * 0.3;
	VERTEX += (vec3(sin(t), 0.3 * sin(t * 1.7), cos(t * 0.8)) * 0.035 + vec3(sin(t * 4.1 + VERTEX.y * 5.0), 0.0, cos(t * 3.7 + VERTEX.x * 5.0)) * 0.012) * sway * clamp(VERTEX.y * 0.5, 0.0, 1.0);
	shade = COLOR.r * COLOR.r;
	top = COLOR.g * COLOR.g;
}
void fragment() {
	vec4 c = texture(tex, UV);
	float a = c.a * 1.25;
	if (a < 0.45) discard;
	vec3 sun = vec3(1.75, 1.6, 0.95) * smoothstep(0.25, 1.0, shade) * mix(0.35, 1.0, top);
	vec3 amb = vec3(0.55, 0.75, 1.0) * (0.22 + 0.78 * shade);
	ALBEDO = c.rgb * tint * (sun + amb) * expo * 1.25;
}
