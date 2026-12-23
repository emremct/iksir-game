shader_type canvas_item;
// An old print over the picture: warm haze in the shadows, darker corners, fine grain. Does not read the screen, so it costs next to nothing.
render_mode unshaded, blend_premul_alpha;

uniform float amount = 1.0;
uniform vec3 haze : source_color = vec3(0.62, 0.44, 0.24);

float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }

void fragment() {
	vec2 q = UV - 0.5;
	float corner = smoothstep(0.42, 1.10, dot(q, q) * 2.4);
	float g = hash(floor(FRAGCOORD.xy / 1.5) + fract(TIME * 7.0) * 91.0) - 0.5;
	float veil = 0.085;
	float a = 1.0 - (1.0 - veil) * (1.0 - corner * 0.40);
	vec3 c = haze * veil * 0.95 * (1.0 - corner * 0.5) + vec3(0.03, 0.015, 0.02) * corner;
	COLOR = vec4((c + max(g, 0.0) * 0.022) * amount, clamp(a + max(-g, 0.0) * 0.045, 0.0, 1.0) * amount);
}
