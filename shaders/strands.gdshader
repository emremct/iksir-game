shader_type spatial;
// Hair made of locks of strands. r = light and dark, g = which strand, a = cover.
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_opaque;
uniform vec3 light_direct = vec3(0.3);
uniform vec3 light_soft = vec3(0.3);
uniform vec3 key_dir = vec3(0.3, 0.9, 0.3);
uniform float expo = 1.8;
uniform float vanish = 0.0;
uniform vec3 glint = vec3(0.0);
uniform sampler2D tex : hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D cut_tex : hint_default_white, filter_linear_mipmap_anisotropic; // the ready-made cut under the locks
varying flat int kind;
varying vec3 wpos;
varying vec3 wnrm;
void vertex() {
	kind = int(CUSTOM0.x + 0.5);
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = MODEL_NORMAL_MATRIX * NORMAL;
}
void fragment() {
	vec4 t = texture(tex, UV), c = texture(cut_tex, UV);
	if (kind == 1) t = vec4(c.r, 0.55, 0.5, c.a);
	float far = length(CAMERA_POSITION_WORLD - wpos);
	if (vanish > 0.35) discard;
	vec3 base = COLOR.rgb * COLOR.rgb;
	base = mix(vec3(dot(base, vec3(0.35, 0.5, 0.15))), base, 0.72);
	float ao = 0.45 + 0.55 * COLOR.a, id = t.g;
	vec3 n = normalize(wnrm), v = normalize(CAMERA_POSITION_WORLD - wpos);
	// the way the strand runs, from how the texture lies in the world
	vec3 dx = dFdx(wpos), dy = dFdy(wpos);
	float ux = dFdx(UV.x), uy = dFdy(UV.x);
	vec3 s = normalize(dx * uy - dy * ux + vec3(0.0, 1e-9, 0.0));
	s = normalize(s * sign(s.y + 1e-6) + vec3(0.0, 1e-5, 0.0));
	if (kind == 1) s = normalize(vec3(0.0, 1.0, 0.0) - n * n.y + vec3(0.0, 0.0, 1e-3)); // the ready-made cut: strands run down the head
	base *= (0.7 + 1.5 * t.r * t.r) * (0.7 + 0.7 * id) * 1.35;
	float nl = dot(n, key_dir), nv = clamp(dot(n, v), 0.0, 1.0);
	vec3 key = light_direct / max(key_dir.y, 0.4);
	vec3 soft = light_soft * mix(vec3(0.5), vec3(1.2), n.y * 0.5 + 0.5);
	vec3 col = base * (soft * ao + key * clamp((nl + 0.35) / 1.5, 0.0, 1.0) * ao);
	vec3 h = normalize(key_dir + v);
	float sh1 = dot(normalize(s + n * (0.10 + 0.12 * (id - 0.5))), h), sh2 = dot(normalize(s - n * (0.12 + 0.2 * (id - 0.5))), h);
	float k1 = pow(sqrt(max(0.0, 1.0 - sh1 * sh1)), 110.0), k2 = pow(sqrt(max(0.0, 1.0 - sh2 * sh2)), 22.0);
	float face = clamp(nl * 1.4 + 0.35, 0.0, 1.0) * ao * (0.35 + 0.9 * t.r);
	col += key * face * (k1 * 0.12 + k2 * (kind == 1 ? 1.2 : 2.2) * base);
	vec3 up = normalize(vec3(0.0, 1.0, 0.0) + v);
	float s3 = dot(normalize(s + n * 0.15 * (id - 0.5)), up);
	col += light_soft * pow(sqrt(max(0.0, 1.0 - s3 * s3)), 26.0) * ao * (0.07 + base * 2.2) * (0.4 + 0.8 * t.r);
	ALBEDO = col * expo + glint * 0.6;
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = mix(0.42, 0.25, clamp(far * 0.2, 0.0, 1.0));
}
