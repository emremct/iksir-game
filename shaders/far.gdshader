shader_type spatial;
// town on the horizon, tinted by the air in between
render_mode unshaded, cull_back, shadows_disabled;
uniform float expo = 0.6;
uniform vec3 air = vec3(0.62, 0.76, 0.95);
varying vec3 wpos;
varying vec3 wnrm;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wnrm = MODEL_NORMAL_MATRIX * NORMAL; }
void fragment() {
	vec3 n = normalize(wnrm);
	vec3 c = COLOR.rgb * COLOR.rgb * (vec3(2.7, 2.35, 1.8) * clamp(dot(n, normalize(vec3(0.627, 0.541, 0.561))), 0.0, 1.0) + vec3(0.62, 0.80, 1.05) * (0.7 + 0.3 * n.y));
	float d = 1.0 - exp(-max(length(wpos - CAMERA_POSITION_WORLD) - 30.0, 0.0) * 0.0052);
	ALBEDO = mix(c * expo, air, d);
}
