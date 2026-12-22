shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, shadows_disabled, depth_draw_never;
uniform float alarm = 0.0;
void fragment() {
	vec3 c = mix(vec3(1.0, 0.80, 0.18), vec3(1.0, 0.12, 0.06), smoothstep(0.0, 0.7, alarm));
	float side = smoothstep(0.0, 0.10, UV.x) * smoothstep(1.0, 0.90, UV.x);
	ALBEDO = c * 1.3;
	ALPHA = (0.55 + 0.25 * alarm) * (1.0 - UV.y * 0.6) * mix(0.5, 1.0, side) * smoothstep(0.02, 0.10, UV.y);
}
