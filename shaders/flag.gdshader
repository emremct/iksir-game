shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap;
varying float fold;
void vertex() {
	float k = UV.x, t = TIME * 4.2 - k * 7.0 + UV.y * 1.2;
	VERTEX.z += sin(t) * 0.20 * k + sin(t * 0.43 + 1.0) * 0.25 * k;
	VERTEX.y -= k * k * 0.18 + cos(t) * 0.03 * k;
	fold = cos(t) * k;
}
void fragment() {
	vec3 c = texture(tex, vec2(mix(0.002, 0.373, UV.x), mix(0.002, 0.248, UV.y))).rgb;
	ALBEDO = c * (vec3(1.55, 1.45, 1.3) + 0.55 * fold) * 0.62;
}
