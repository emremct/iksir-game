shader_type spatial;
// The Golden Horn at dusk: small waves that mirror the sky and the low sun.
render_mode unshaded, cull_back, shadows_disabled;
uniform vec3 deep = vec3(0.035, 0.055, 0.10);
uniform vec3 low = vec3(1.0, 0.56, 0.36);
uniform vec3 high = vec3(0.30, 0.34, 0.62);
uniform vec3 sun_dir = vec3(-0.80, 0.18, 0.52);
varying vec3 wpos;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = wpos.xz;
	float t = TIME, far = length(wpos - CAMERA_POSITION_WORLD), k = 1.0 / (1.0 + far * 0.018);
	vec2 g = vec2(0.0);
	g += vec2(0.7, 0.3) * cos(dot(p, vec2(0.7, 0.3)) * 1.3 + t * 1.1) * 0.10;
	g += vec2(-0.4, 0.9) * cos(dot(p, vec2(-0.4, 0.9)) * 2.3 - t * 1.6) * 0.08;
	g += vec2(0.9, -0.6) * cos(dot(p, vec2(0.9, -0.6)) * 4.1 + t * 2.3) * 0.07;
	g += vec2(0.2, 1.0) * cos(dot(p, vec2(0.2, 1.0)) * 7.3 + t * 3.1) * 0.06;
	vec3 n = normalize(vec3(-g.x * k, 1.0, -g.y * k));
	vec3 v = normalize(CAMERA_POSITION_WORLD - wpos);
	vec3 r = reflect(-v, n);
	float f = 0.04 + 0.96 * pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 4.0);
	vec3 sky = mix(low, high, pow(clamp(r.y, 0.0, 1.0), 0.45));
	float s = pow(clamp(dot(r, normalize(sun_dir)), 0.0, 1.0), 260.0);
	ALBEDO = mix(deep, sky * 0.85, f) + vec3(1.6, 0.95, 0.5) * s;
}
