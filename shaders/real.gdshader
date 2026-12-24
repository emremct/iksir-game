shader_type spatial;
// Realistic people: skin, cloth, wool, tie, shoes, teeth and small things. The light at their feet comes from baked maps, as in actor.gdshader.
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 light_direct = vec3(0.3);
uniform vec3 light_soft = vec3(0.3);
uniform vec3 key_dir = vec3(0.3, 0.9, 0.3);
uniform float expo = 1.8;
uniform float vanish = 0.0;
uniform vec3 glint = vec3(0.0);
varying flat int kind; // 0 skin 1 shirt 2 trousers 3 wool 4 tie 5 shoe 6 tooth 7 thing
uniform vec3 hair_color = vec3(0.02);
uniform vec3 tint = vec3(1.0);
uniform vec3 vest = vec3(0.03); // a V-neck pullover over the shirt
uniform sampler2D tex : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D shoe_tex : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D teeth_tex : source_color, hint_default_white, filter_linear_mipmap;
uniform sampler2D folds : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D detail : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D fair : hint_default_black, filter_linear_mipmap, repeat_enable;
varying vec3 wpos;
varying vec3 wnrm;
void vertex() {
	kind = int(CUSTOM0.x + 0.5);
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = MODEL_NORMAL_MATRIX * NORMAL;
}
float hash(vec3 p) { p = fract(p * 0.3183 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float noise(vec3 x) {
	vec3 i = floor(x), f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float band(float x, float a, float w) { return smoothstep(w + fwidth(x), w, abs(x - a)); }
float ggx(float nh, float a) { float d = nh * nh * (a * a - 1.0) + 1.0; return a * a / (3.1416 * d * d); }
void fragment() {
	vec3 edge = vec3(0.0);
	if (vanish > 0.0 && kind != 5) {
		float k = noise(wpos * 26.0) * 0.55 + (wpos.y - NODE_POSITION_WORLD.y) * 0.28 - (vanish * 1.25 - 0.12);
		if (k < 0.0) discard;
		edge = vec3(0.25, 1.0, 0.7) * 3.0 * smoothstep(0.09, 0.0, k);
	}
	vec3 base = COLOR.rgb * COLOR.rgb;
	float ao = COLOR.a;
	vec2 u = vec2(UV2.x, 1.0 - UV2.y);
	vec3 n = normalize(wnrm), v = normalize(CAMERA_POSITION_WORLD - wpos);
	if (!FRONT_FACING) {
		n = -n;
		if (kind == 1) ao = max(ao, 0.7); // the turned-up cuff shows its inside
	}
	float near = clamp(1.5 - length(CAMERA_POSITION_WORLD - wpos) * 0.22, 0.0, 1.0);
	float bump = 0.0, amt = 0.0, rough = 0.85, f0 = 0.035, fuzz = 0.0;
	vec3 sss = vec3(0.0);
	vec3 dpx = dFdx(wpos), dpy = dFdy(wpos);
	if (kind == 0) {
		float scalp = COLOR.r, ear = COLOR.g;
		base = texture(tex, UV).rgb;
		base = pow(base, vec3(1.12)) * vec3(1.10, 1.09, 1.10);
		base.r = min(base.r, base.g * 2.0 + 0.02);
		float l = dot(base, vec3(0.3, 0.6, 0.1));
		base = mix(vec3(l), base, 0.86);
		bump = l * 1.5 + texture(detail, UV * 38.0).g * 0.10;
		amt = 0.0011;
		base = mix(base, hair_color * 1.2, smoothstep(0.25, 0.85, scalp) * 0.92);
		rough = mix(0.46, 0.8, smoothstep(0.3, 0.8, scalp));
		f0 = 0.032;
		if (COLOR.b > 0.3) { // a T-shirt under the shirt
			base = vec3(0.42, 0.035, 0.04) * (0.85 + 0.3 * texture(detail, UV * 60.0).b);
			scalp = 1.0;
			amt = 0.0;
			rough = 0.9;
		}
		sss = vec3(1.0, 0.34, 0.20) * (0.55 + 0.6 * ear) * (1.0 - scalp);
	} else if (kind <= 3 || kind == 9) {
		bool wool_ = false;
		if (kind == 9) {
			float e = u.x * sign(u.x) - (u.y - 0.115) * 0.43;
			wool_ = e > 0.0 || base.r < 0.6;
			if (wool_) base = vest * (0.72 + 0.5 * texture(detail, UV * 26.0).b) * (1.0 - 0.35 * band(e, 0.014, 0.0012));
			else ao *= 0.7 + 0.3 * smoothstep(0.0, -0.012, e);
		}
		vec3 m = texture(folds, UV).xyz * 2.0 - 1.0;
		vec2 du = dFdx(UV), dv = dFdy(UV);
		vec3 q0 = cross(dpy, n), q1 = cross(n, dpx);
		vec3 t = q0 * du.x + q1 * dv.x, b = q0 * du.y + q1 * dv.y;
		float s = inversesqrt(max(max(dot(t, t), dot(b, b)), 1e-20));
		float deep = kind == 3 ? 0.7 : 1.25;
		n = normalize(t * s * m.x * deep - b * s * m.y * deep + n * m.z);
		float dent = clamp(1.0 - length(m.xy) * 0.25, 0.0, 1.0);
		base *= dent;
		vec4 w = texture(detail, UV * 26.0);
		if (kind == 3) {
			vec4 k = texture(detail, u * 6.5);
			bump = k.a * 0.9;
			amt = 0.0017;
			base *= 0.60 + 0.58 * k.a;
			float row = u.y / 0.115;
			float p = texture(fair, vec2(u.x / 0.138, -row + 0.5)).r * step(abs(row), 0.5);
			vec3 wool = mix(vec3(0.60, 0.61, 0.62), vec3(0.17, 0.24, 0.36), smoothstep(0.55, 0.80, p));
			base = mix(base, wool * (0.55 + 0.6 * k.a), smoothstep(0.12, 0.34, p));
			fuzz = 0.55;
			rough = 0.95;
		} else {
			base *= 0.93 + 0.13 * w.b;
			fuzz = kind == 1 ? 0.10 : (kind == 9 && wool_ ? 0.5 : 0.22);
			if (kind == 1 || kind == 9 && !wool_) {
				sss = vec3(0.10, 0.095, 0.085);
				if (n.z != 9.0 && abs(u.x) < 0.022 && u.y > -0.42 && u.y < 0.20) {
					vec2 k = vec2(u.x, mod(u.y + 0.02, 0.086) - 0.043);
					float r = length(k);
					base = mix(base, vec3(0.74, 0.73, 0.70), smoothstep(0.0056, 0.0050, r));
					base *= 1.0 - 0.5 * band(r, 0.0058, 0.0005) - 0.6 * smoothstep(0.0010, 0.0005, length(abs(k) - vec2(0.0013)));
				}
			}
		}
	} else if (kind == 4) {
		vec2 q = u / 0.026;
		float cx = band(fract(q.x + 0.5), 0.5, 0.17), cy = band(fract(q.y), 0.5, 0.17);
		float tx = band(fract(q.x + 0.08), 0.5, 0.035), ty = band(fract(q.y + 0.46), 0.5, 0.035);
		base *= 1.0 - 0.36 * cx - 0.36 * cy;
		base = mix(base, vec3(0.62, 0.66, 0.74), 0.5 * max(tx, ty));
		base *= mix(1.0, 0.84 + 0.32 * (0.5 + 0.5 * sin((u.x + u.y) * 5200.0)), clamp(1.0 - fwidth(u.x + u.y) * 1400.0, 0.0, 1.0));
		rough = 0.48;
		f0 = 0.05;
	} else if (kind == 5) {
		base = texture(shoe_tex, UV).rgb;
		float g = dot(base, vec3(0.33));
		if (tint != vec3(1.0)) base = mix(vec3(g), tint * (0.25 + 1.4 * g), smoothstep(0.16, 0.34, g) * step(0.028, wpos.y - NODE_POSITION_WORLD.y));
		bump = g;
		amt = 0.002;
		rough = 0.5;
	} else if (kind == 6) {
		base = mix(vec3(0.80, 0.74, 0.64), texture(teeth_tex, UV).rgb, 0.18);
		ao = max(ao, 0.75);
		rough = 0.25;
	} else if (kind == 8) {
		base *= 0.97 + 0.06 * texture(detail, wpos.xy * 9.0).b;
		rough = 0.42;
		f0 = 0.05;
		fuzz = 0.18;
		sss = base * 0.12;
	} else {
		rough = 0.28;
		f0 = 0.05;
	}
	if (amt > 0.0 && near > 0.0) {
		vec3 r1 = cross(dpy, n), r2 = cross(n, dpx);
		float det = dot(dpx, r1);
		vec3 g = sign(det) * (dFdx(bump) * r1 + dFdy(bump) * r2) * amt;
		n = normalize(mix(n, normalize(abs(det) * n - g), near));
	}
	float nv = clamp(dot(n, v), 0.02, 1.0), nl = dot(n, key_dir);
	vec3 key = light_direct / max(key_dir.y, 0.4);
	vec3 soft = light_soft * mix(vec3(0.60, 0.57, 0.54), vec3(1.25), n.y * 0.5 + 0.5);
	// light goes a little way through skin: the edge of the shade turns red, the ears glow
	vec3 wrap = sss * 0.45;
	vec3 dif = clamp((nl + wrap) / ((1.0 + wrap) * (1.0 + wrap)), 0.0, 1.0);
	vec3 aos = kind == 0 ? vec3(pow(ao, 0.85), pow(ao, 1.0), pow(ao, 1.08)) : vec3(ao);
	vec3 col = base * (soft * aos + key * dif * mix(vec3(1.0), aos, 0.6) + light_soft * 0.28 * nv * aos);
	vec3 h = normalize(key_dir + v);
	float nh = clamp(dot(n, h), 0.0, 1.0), vh = clamp(dot(v, h), 0.0, 1.0), a = rough * rough;
	float fr = f0 + (1.0 - f0) * pow(1.0 - vh, 5.0);
	float sp = ggx(nh, a) * fr * 0.25 / max(0.35, nv * 0.7 + 0.3);
	if (kind == 0) sp = sp * 0.8 + ggx(nh, a * 0.5) * fr * 0.05;
	col += key * sp * clamp(nl * 3.0 + 0.2, 0.0, 1.0) * ao;
	float edge_ = pow(1.0 - nv, 5.0);
	col += light_soft * (f0 + (1.0 - rough) * edge_ * 0.6) * (0.55 + 0.45 * n.y) * ao * (kind == 0 ? 0.8 : 1.0);
	col += (light_soft + key * 0.3 * clamp(nl + 0.4, 0.0, 1.0)) * fuzz * pow(1.0 - nv, 2.5) * (base + 0.04) * ao;
	ALBEDO = col * expo + edge + glint * (0.35 + 0.65 * pow(1.0 - nv, 2.0));
}
