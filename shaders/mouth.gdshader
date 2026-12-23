shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, depth_draw_never;
uniform vec3 light_direct = vec3(0.3);
uniform vec3 light_soft = vec3(0.3);
uniform float expo = 1.8;
uniform float vanish = 0.0;
uniform float smile = 0.25;
uniform float open = 0.0;
uniform float wide = 0.52;
uniform float full = 0.0; // painted lips
uniform vec3 lip : source_color = vec3(0.55, 0.26, 0.20);
void fragment() {
	vec2 p = (UV - 0.5) * vec2(2.0, -2.0);
	float x = p.x / (wide * (1.0 - open * 0.22));
	float mid = smile * (x * x - 0.35) * 0.42;
	float half_h = (0.035 + open * 0.42) * sqrt(max(0.0, 1.0 - x * x));
	float y = p.y - mid + open * 0.10;
	float w = 0.03;
	float ins = (1.0 - smoothstep(half_h - w, half_h + w, abs(y))) * step(abs(x), 1.0);
	float rim = (1.0 - smoothstep(half_h + 0.05 + full, half_h + 0.12 + full, abs(y))) * (1.0 - smoothstep(0.94, 1.08, abs(x)));
	vec3 inner = vec3(0.09, 0.012, 0.012);
	inner = mix(inner, vec3(0.80, 0.78, 0.72), smoothstep(half_h - 0.17, half_h - 0.13, y) * step(0.18, open) * (1.0 - smoothstep(0.75, 0.9, abs(x))));
	inner = mix(inner, vec3(0.52, 0.14, 0.13), smoothstep(-half_h + 0.20, -half_h + 0.10, y) * step(0.12, open));
	vec3 c = mix(lip, inner, ins * smoothstep(0.02, 0.14, open));
	c = mix(c, lip * 0.35, ins * (1.0 - smoothstep(0.02, 0.14, open)));
	ALPHA = rim * (vanish > 0.4 ? 0.0 : 1.0);
	ALBEDO = c * (light_soft * 1.1 + light_direct * 0.6) * expo;
}
