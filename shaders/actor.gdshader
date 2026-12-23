shader_type spatial;
// People and things that move. The light at their feet is read from baked maps by Look.gd and handed over here.
// UV.x says what a surface is made of, UV2 is the place in the cloth or along the hair, in metres.
render_mode unshaded, cull_back, shadows_disabled;
uniform vec3 light_direct = vec3(0.3);
uniform vec3 light_soft = vec3(0.3);
uniform vec3 key_dir = vec3(0.3, 0.9, 0.3);
uniform float expo = 1.8;
uniform float vanish = 0.0;
uniform float shoe_top = 0.135;
uniform vec3 glint = vec3(0.0);
uniform float use_tex = 0.0;
uniform float fine = 0.0; // 1 for the cast: cloth, hair and skin have detail
uniform sampler2D tex : source_color, hint_default_white, filter_linear_mipmap;
uniform sampler2D detail : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D fair : hint_default_black, filter_linear_mipmap, repeat_enable;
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
float is(float k, float a) { return 1.0 - step(0.012, abs(k - a)); }
float band(float x, float a, float w) { return smoothstep(w + fwidth(x), w, abs(x - a)); }
void fragment() {
	float kind = UV.x, ao = COLOR.a;
	bool hair_ = kind > 0.4 && kind < 0.6;
	vec3 base = pow(COLOR.rgb, vec3(hair_ && fine > 0.5 ? 1.42 : 1.5));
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
	vec3 n = normalize(wnrm);
	vec3 v = normalize(CAMERA_POSITION_WORLD - wpos);
	if (!FRONT_FACING) n = -n;
	float skin = step(kind, 0.2), cloth = step(0.2, kind) * step(kind, 0.4), hair = step(0.4, kind) * step(kind, 0.6), shoe = step(0.6, kind) * step(kind, 0.72), tooth = is(kind, 0.76), metal = step(0.8, kind);
	float lip = is(kind, 0.16), strand = 0.5, sheen = 0.0;
	if (kind < 0.2 && use_tex < 0.5) base = mix(vec3(dot(base, vec3(0.35, 0.5, 0.15))), base, fine > 0.5 ? 0.80 : 0.74) * (expo < 1.0 ? 1.14 : 1.34) + 0.012;
	if (fine > 0.5) {
		vec2 u = vec2(UV2.x, 1.0 - UV2.y);
		float bump = 0.0, amt = 0.0;
		if (cloth > 0.5) {
			vec4 a = texture(detail, u * 2.1), b = texture(detail, u * 9.0);
			float knit = max(is(kind, 0.33), is(kind, 0.36));
			if (knit > 0.5) {
				vec4 s = texture(detail, u * vec2(6.5, 6.5));
				bump = s.a * 0.9 + a.g * 0.25;
				amt = 0.0016;
				base *= 0.66 + 0.50 * s.a;
				if (is(kind, 0.36) > 0.5) {
					float row = u.y / 0.115; // the patterned band is 11.5 cm high
					float p = texture(fair, vec2(u.x / 0.138, -row + 0.5)).r * step(abs(row), 0.5);
					vec3 wool = mix(vec3(0.60, 0.61, 0.62), vec3(0.17, 0.24, 0.36), smoothstep(0.55, 0.80, p));
					base = mix(base, wool * (0.60 + 0.55 * s.a), smoothstep(0.12, 0.34, p));
				}
			} else {
				bump = a.g + 0.12 * b.r;
				amt = is(kind, 0.26) > 0.5 ? 0.0032 : 0.0044;
				base *= 0.90 + 0.20 * b.r;
				base *= 0.93 + 0.12 * a.g;
				if (is(kind, 0.26) > 0.5) base *= 0.80 + 0.42 * texture(detail, u * 23.0).b;
			}
			if (is(kind, 0.22) > 0.5 && abs(u.x) < 0.3) { // the button placket and the breast pocket
				float line = band(abs(u.x), 0.0145, 0.0006) + band(abs(u.x), 0.0175, 0.0004) * 0.5;
				vec2 q = vec2(u.x - 0.078, u.y - 0.275);
				float box = max(abs(q.x) - 0.040, abs(q.y) - 0.046);
				line = max(line, band(box, 0.0, 0.0007)) + band(q.y, 0.030, 0.0006) * step(abs(q.x), 0.040);
				base *= 1.0 - 0.28 * clamp(line, 0.0, 1.0);
				vec2 k = vec2(u.x, mod(u.y + 0.035, 0.082) - 0.041);
				float r = length(k);
				base = mix(base, vec3(0.70, 0.69, 0.66), smoothstep(0.0058, 0.0050, r));
				base *= 1.0 - 0.45 * band(r, 0.0060, 0.0006) - 0.6 * smoothstep(0.0011, 0.0006, length(abs(k) - vec2(0.0015)));
			}
			if (is(kind, 0.39) > 0.5) { // the checked tie of the school
				vec2 q = u / 0.030;
				float cx = band(fract(q.x + 0.5), 0.5, 0.17), cy = band(fract(q.y), 0.5, 0.17);
				float tx = band(fract(q.x + 0.08), 0.5, 0.035), ty = band(fract(q.y + 0.46), 0.5, 0.035);
				base *= 1.0 - 0.36 * cx - 0.36 * cy;
				base = mix(base, vec3(0.62, 0.66, 0.74), 0.55 * max(tx, ty));
				float tw = 0.5 + 0.5 * sin((u.x + u.y) * 5200.0);
				base *= mix(1.0, 0.86 + 0.28 * tw, clamp(1.0 - fwidth(u.x + u.y) * 1400.0, 0.0, 1.0));
				sheen = 0.10;
			}
		} else if (hair > 0.5) {
			strand = texture(detail, u * vec2(7.0, 1.6)).b;
			bump = strand;
			amt = 0.0010;
			base *= 0.45 + 1.15 * strand;
		} else if (skin > 0.5) {
			float p = texture(detail, vec2(wpos.x + wpos.z, wpos.y) * 0.0 + u * 14.0).g;
			bump = p;
			amt = 0.00035;
			base *= 0.96 + 0.08 * p;
		}
		if (amt > 0.0) { // a normal from the height of the detail
			vec3 dx = dFdx(wpos), dy = dFdy(wpos);
			vec3 r1 = cross(dy, n), r2 = cross(n, dx);
			float det = dot(dx, r1);
			vec3 g = sign(det) * (dFdx(bump) * r1 + dFdy(bump) * r2) * amt;
			vec3 nn = normalize(abs(det) * n - g);
			n = normalize(mix(n, nn, clamp(1.6 - length(CAMERA_POSITION_WORLD - wpos) * 0.16, 0.0, 1.0)));
		}
	}
	float nv = clamp(dot(n, v), 0.0, 1.0);
	float nl = dot(n, key_dir);
	float wrap = mix(0.18, 0.42, skin);
	float d = clamp((nl + wrap) / (1.0 + wrap), 0.0, 1.0);
	vec3 soft = light_soft * mix(vec3(0.62, 0.60, 0.58), vec3(1.22), n.y * 0.5 + 0.5);
	vec3 key = light_direct / max(key_dir.y, 0.4);
	// skin lets some light through: the edge of the shade is red
	vec3 dif = mix(vec3(d), vec3(pow(d, 0.72), pow(d, 1.05), pow(d, 1.25)), skin);
	vec3 aos = mix(vec3(ao), vec3(pow(ao, 0.62), ao, pow(ao, 1.12)), skin);
	vec3 col = base * (soft * aos + key * dif * mix(vec3(1.0), aos, 0.55) + light_soft * 0.30 * nv * aos);
	vec3 h2 = normalize(key_dir + v);
	float nh = clamp(dot(n, h2), 0.0, 1.0);
	vec3 lit = key * 0.9 * smoothstep(-0.1, 0.25, nl) + light_soft * 0.6;
	float gloss = skin * (0.07 + 0.22 * lip) + shoe * 0.26 + metal * 0.9 + cloth * (0.02 + sheen) + tooth * 0.35;
	float power = skin * (18.0 + 30.0 * lip) + shoe * 48.0 + metal * 90.0 + cloth * 9.0 + tooth * 60.0 + hair;
	col += lit * pow(nh, power) * gloss * ao;
	if (hair > 0.5) { // two soft bands of light across the strands
		float t = dot(n, normalize(h2 + vec3(0.0, 0.18, 0.0)));
		float s1 = pow(clamp(t, 0.0, 1.0), 26.0) * (fine > 0.5 ? smoothstep(0.35, 0.8, strand) : 0.4);
		float s2 = pow(clamp(dot(n, normalize(h2 - vec3(0.0, 0.22, 0.0))), 0.0, 1.0), 10.0) * strand;
		col += lit * (s1 * 0.17 + s2 * 0.9 * (base + 0.02)) * ao;
	}
	float rim = pow(1.0 - nv, 3.0) * (0.5 + 0.5 * n.y);
	col += light_soft * rim * mix(0.30, 0.7, cloth) * mix(vec3(0.6), base + 0.25, 0.6) * ao * mix(1.0, 0.55, hair);
	col += metal * light_soft * pow(1.0 - nv, 2.0) * 0.8;
	ALBEDO = col * expo + edge + glint * (0.35 + 0.65 * pow(1.0 - nv, 2.0));
}
