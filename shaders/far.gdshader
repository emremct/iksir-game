shader_type spatial;
// town on the horizon, tinted by the air in between
render_mode unshaded, cull_back, shadows_disabled;
uniform float expo = 0.6;
uniform vec3 air = vec3(0.62, 0.76, 0.95);
uniform vec3 sun_dir = vec3(0.627, 0.541, 0.561);
uniform vec3 sun_col = vec3(2.7, 2.35, 1.8);
uniform vec3 sky_col = vec3(0.62, 0.80, 1.05);
uniform float haze = 0.0052;
varying vec3 wpos;
varying vec3 wnrm;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wnrm = MODEL_NORMAL_MATRIX * NORMAL; }
void fragment() {
	vec3 n = normalize(wnrm);
	vec3 c = COLOR.rgb * COLOR.rgb * (sun_col * clamp(dot(n, normalize(sun_dir)), 0.0, 1.0) + sky_col * (0.7 + 0.3 * n.y));
	float d = 1.0 - exp(-max(length(wpos - CAMERA_POSITION_WORLD) - 30.0, 0.0) * haze);
	ALBEDO = mix(c * expo, air, d);
}
