shader_type spatial;
render_mode unshaded, blend_mix, cull_back, shadows_disabled, depth_draw_never;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float cell = 0.0;
uniform float cells = 6.0;
uniform float glow = 0.0;
uniform float dim = 1.0;
void fragment() {
	float a = texture(tex, vec2((cell + UV.x) / cells, UV.y)).a;
	vec2 p = UV - 0.5;
	float halo = glow * exp(-dot(p, p) * 9.0) * 0.55;
	vec3 c = mix(vec3(0.62, 0.62, 0.58), vec3(1.2, 2.2, 1.1), glow);
	ALBEDO = mix(vec3(0.5, 1.6, 0.8), c, clamp(a * 1.5, 0.0, 1.0));
	ALPHA = clamp(max(a * dim, halo), 0.0, 1.0);
}
