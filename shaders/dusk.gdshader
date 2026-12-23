shader_type spatial;
// The glow of the evening, laid over Sky3D's sky and clouds.
render_mode unshaded, cull_front, blend_add, shadows_disabled, depth_draw_never;
uniform vec3 sun_dir = vec3(-0.93, 0.02, 0.34);
varying vec3 dir;
void vertex() { dir = VERTEX; }
void fragment() {
	vec3 d = normalize(dir);
	float h = clamp(d.y, 0.0, 1.0), s = clamp(dot(normalize(vec3(d.x, 0.0, d.z)), normalize(vec3(sun_dir.x, 0.0, sun_dir.z))) * 0.5 + 0.5, 0.0, 1.0);
	vec3 low = mix(vec3(0.62, 0.30, 0.42), vec3(1.05, 0.46, 0.20), s * s);
	vec3 mid = mix(vec3(0.24, 0.20, 0.46), vec3(0.62, 0.30, 0.42), s * s);
	vec3 top = vec3(0.085, 0.12, 0.34);
	vec3 c = mix(low, mid, smoothstep(0.0, 0.22, h));
	c = mix(c, top, smoothstep(0.12, 0.75, h));
	ALBEDO = c * (d.y < 0.0 ? 0.35 : 0.80);
}
