shader_type canvas_item;
// The camera of a phone of 2006: few pixels, few colours, blocks, bright greyish shadows, white that runs down.
render_mode unshaded;

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
uniform float amount : hint_range(0, 1) = 0.0;

float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }

void fragment() {
	vec2 n = vec2(floor(208.0 * SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x), 208.0);
	vec2 u = SCREEN_UV * n;
	vec2 f = fract(u - 0.5);
	vec2 st = (floor(u - 0.5) + 0.5 + smoothstep(vec2(0.15), vec2(0.85), f)) / n;
	vec3 c = textureLod(screen, st, 0.0).rgb;
	vec3 r = textureLod(screen, st + vec2(1.6 / n.x, 0.0), 0.0).rgb, l = textureLod(screen, st - vec2(1.6 / n.x, 0.0), 0.0).rgb;
	float y = dot(c, vec3(0.30, 0.59, 0.11));
	y += (y - dot(r + l, vec3(0.15, 0.295, 0.055))) * 0.75; // hard edges of a cheap lens
	vec2 b = (floor(SCREEN_UV * n / 8.0) + 0.5) * 8.0 / n;
	vec3 k = mix(textureLod(screen, b, 0.0).rgb, (r + l) * 0.5, 0.55);
	vec3 chroma = k - dot(k, vec3(0.30, 0.59, 0.11));
	vec2 cell = floor(SCREEN_UV * n);
	float g = hash(cell + floor(TIME * 15.0) * 7.31) - 0.5, g2 = hash(floor(cell / 2.0) + floor(TIME * 15.0) * 3.7) - 0.5;
	y = 0.085 + 0.95 * pow(clamp(y, 0.0, 1.0), 0.90) + (g * 0.055 + g2 * 0.05) * (1.0 - y);
	vec3 o = y * vec3(1.0, 1.01, 0.965) + chroma * 0.72 + vec3(g2, -g2 * 0.6, -g2) * 0.02;
	vec2 q = SCREEN_UV - 0.5;
	o *= 1.0 - dot(q, q) * 0.42;
	COLOR = vec4(mix(textureLod(screen, SCREEN_UV, 0.0).rgb, o, amount), 1.0);
}
