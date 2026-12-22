shader_type spatial;
// People and things that move. The light at their feet is read from baked maps by Look.gd and handed over here.
render_mode unshaded, cull_back, shadows_disabled;
uniform vec3 light_direct = vec3(0.3);
uniform vec3 light_soft = vec3(0.3);
uniform vec3 key_dir = vec3(0.3, 0.9, 0.3);
uniform float expo = 1.8;
uniform float vanish = 0.0;
uniform float shoe_top = 0.135;
uniform vec3 glint = vec3(0.0);
uniform float use_tex = 0.0;
uniform sampler2D tex : source_color, hint_default_white, filter_linear_mipmap;
varying vec3 wpos;
varying vec3 wnrm;
void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = MODEL_NORMAL_MATRIX * NORMAL;
}
float hash(vec3 p) { p = fract(p * 0.3183 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float noise(vec3 x) {
	vec3 i = floor(x), f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void fragment() {
	vec3 base = pow(COLOR.rgb, vec3(1.5));
	float kind = UV.x, ao = COLOR.a;
	vec3 edge = vec3(0.0);
	if (use_tex > 0.5) {
		base = texture(tex, UV).rgb;
		kind = 0.3;
		ao = 1.0;
	} else if (vanish > 0.0) {
		float h = (1.0 - UV.y) * 2.0;
		bool shoe = h < shoe_top && (kind > 0.6 || base.r > 0.25);
		if (!shoe) {
			float k = noise(wpos * 26.0) * 0.55 + h * 0.28 - (vanish * 1.25 - 0.12);
			if (k < 0.0) discard;
			edge = vec3(0.25, 1.0, 0.7) * 3.0 * smoothstep(0.09, 0.0, k);
		}
	}
	if (kind < 0.2 && use_tex < 0.5) base = mix(vec3(dot(base, vec3(0.35, 0.5, 0.15))), base, 0.80) * 1.25 + 0.012;
	vec3 n = normalize(wnrm);
	vec3 v = normalize(CAMERA_POSITION_WORLD - wpos);
	float nv = clamp(dot(n, v), 0.0, 1.0);
	float skin = step(kind, 0.2), cloth = step(0.2, kind) * step(kind, 0.4), hair = step(0.4, kind) * step(kind, 0.6), shoe = step(0.6, kind) * step(kind, 0.8), metal = step(0.8, kind);
	float nl = dot(n, key_dir);
	float wrap = mix(0.18, 0.45, skin);
	float d = clamp((nl + wrap) / (1.0 + wrap), 0.0, 1.0);
	vec3 soft = light_soft * mix(vec3(0.62, 0.60, 0.58), vec3(1.22), n.y * 0.5 + 0.5);
	vec3 key = light_direct / max(key_dir.y, 0.4);
	vec3 dif = mix(vec3(d), vec3(pow(d, 0.75), d, pow(d, 1.2)), skin);
	vec3 col = base * (soft * ao + key * dif * mix(1.0, ao, 0.5) + light_soft * 0.35 * nv * ao);
	vec3 h2 = normalize(key_dir + v);
	float gloss = skin * 0.10 + hair * 0.10 + shoe * 0.30 + metal * 0.9 + cloth * 0.03;
	float power = skin * 22.0 + hair * 16.0 + shoe * 60.0 + metal * 90.0 + cloth * 8.0;
	col += (key * 0.9 + light_soft * 0.6) * pow(clamp(dot(n, h2), 0.0, 1.0), power) * gloss * ao;
	float rim = pow(1.0 - nv, 3.0) * (0.5 + 0.5 * n.y);
	col += light_soft * rim * mix(0.35, 0.8, cloth) * mix(vec3(0.6), base + 0.25, 0.6) * ao;
	col += metal * light_soft * pow(1.0 - nv, 2.0) * 0.8;
	ALBEDO = col * expo + edge + glint * (0.35 + 0.65 * pow(1.0 - nv, 2.0));
}
