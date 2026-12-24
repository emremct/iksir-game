shader_type spatial;
// Everything that stands still: colour x light baked in Blender, plus a blurred reflection of the room.
render_mode unshaded, cull_back, shadows_disabled;
uniform sampler2D albedo_tex : source_color, hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D bump_tex : hint_default_white, repeat_enable, filter_linear_mipmap;
uniform sampler2D light_tex : hint_default_white, repeat_disable, filter_linear;
uniform sampler2D pano : hint_default_black, repeat_enable, filter_linear_mipmap;
uniform vec3 tint = vec3(1.0);
uniform float light_scale = 4.0;
uniform float expo = 1.0;
uniform float bump = 0.0;
uniform float rough = 0.8;
uniform float metal = 0.0;
uniform float glow = 0.0;
uniform sampler2D wear_tex : hint_default_white, repeat_enable, filter_linear_mipmap;
uniform float worn = 0.0; // years of hands, chairs and shoes
uniform vec3 glow_col = vec3(1.0, 0.95, 0.86);
uniform float open_sky = 0.0;
uniform vec3 air = vec3(1.0);
uniform float masonry = 0.0; // courses of stone on the round tower
uniform vec3 tower = vec3(0.0);
uniform float photo = 0.0; // the stones of the tower come from a photograph
uniform float grid = 1.0;
uniform float shop = 0.0; // a lit shop behind the glass, from photographs
uniform sampler2D shop_tex : source_color, repeat_enable, filter_linear_mipmap;
uniform float mirror = 0.0; // window panes that show the houses across the yard
uniform float calm = 0.0; // takes colour out of the evening light
uniform vec3 room_min = vec3(-5.0, 0.0, 0.0);
uniform vec3 room_max = vec3(5.0, 3.2, 7.0);
uniform vec3 room_eye = vec3(0.0, 1.5, 3.5);
varying vec3 wpos;
varying vec3 wnrm;
void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = NORMAL;
}
vec3 sky(vec3 d) { return mix(vec3(0.95, 1.0, 1.05), vec3(0.22, 0.42, 0.85), pow(clamp(d.y, 0.0, 1.0), 0.5)) * step(0.0, d.y) + vec3(0.25, 0.26, 0.25) * step(d.y, 0.0); }
void fragment() {
	vec2 uv = UV * grid;
	vec3 base = texture(albedo_tex, uv).rgb * tint;
	vec3 l = texture(light_tex, UV2).rgb;
	l = l * l * light_scale;
	l = mix(l, vec3(dot(l, vec3(0.35, 0.5, 0.15))) * vec3(1.08, 1.0, 0.92), calm);
	vec3 n = normalize(wnrm);
	if (masonry > 0.5 && photo > 0.5) {
		vec2 q = wpos.xz - tower.xz;
		if (dot(q, q) < 30.0) {
			float a = atan(q.y, q.x) / 6.2831853, a2 = fract(a + 1.0);
			a = (fwidth(a) <= fwidth(a2) ? a : a2) * 14.0;
			vec2 k = vec2(a, -(wpos.y - tower.y) / 2.1);
			base = texture(albedo_tex, k).rgb * tint;
			base *= 0.82 + 0.36 * texture(wear_tex, vec2(a * 0.21, wpos.y * 0.05)).r;
			vec2 m = texture(bump_tex, k).xy * 2.0 - 1.0;
			n = normalize(n + (normalize(vec3(-q.y, 0.0, q.x)) * m.x + vec3(0.0, m.y, 0.0)) * 0.9);
			l *= clamp(1.0 + m.x * 0.5 + m.y * 0.55, 0.3, 1.7);
		}
	} else if (masonry > 0.5) {
		vec2 q = wpos.xz - tower.xz;
		if (dot(q, q) < 30.0) {
			float y = (wpos.y - tower.y) / 0.55, row = floor(y);
			float a = atan(q.y, q.x) / 6.2831853 * 28.0 + 0.5 * mod(row, 2.0);
			float w = max(fwidth(y), 0.0005);
			vec2 g = 0.5 - abs(vec2(fract(a), fract(y)) - 0.5);
			float joint = 1.0 - smoothstep(0.035, 0.075 + w, min(g.x * 1.8, g.y));
			float h = fract(sin(dot(vec2(floor(a), row), vec2(12.99, 78.23))) * 43758.5);
			float far = clamp(w * 2.2, 0.0, 1.0);
			base *= mix(0.80 + 0.34 * h, 0.95, far) * mix(1.0 - 0.52 * joint, 0.92, far);
		}
	}
	if (bump > 0.0 && masonry < 0.5) {
		vec3 dx = dFdx(wpos), dy = dFdy(wpos);
		vec2 ux = dFdx(uv), uy = dFdy(uv);
		vec3 t = normalize(dx * uy.y - dy * ux.y + vec3(1e-6));
		vec3 b = normalize(dy * ux.x - dx * uy.x + vec3(1e-6));
		vec2 m = (texture(bump_tex, uv).xy * 2.0 - 1.0) * bump;
		n = normalize(n + t * m.x - b * m.y);
		l *= 1.0 + m.x * 0.35 - m.y * 0.35;
	}
	if (worn > 0.0) {
		vec3 an = abs(normalize(wnrm));
		vec2 q = an.y > 0.5 ? wpos.xz : (an.x > 0.5 ? wpos.zy : wpos.xy);
		float big = texture(wear_tex, q * 0.11).r, small = texture(wear_tex, q * 0.31).g;
		base *= 1.0 + worn * ((big - 0.5) * 0.42 + (small - 0.5) * 0.12);
		if (an.y < 0.5) { // the wall is dirtier near the floor, where shoes and mops reach
			base *= 1.0 - worn * 0.34 * smoothstep(0.45, 0.0, wpos.y);
		}
	}
	vec3 v = normalize(CAMERA_POSITION_WORLD - wpos);
	float nv = clamp(dot(n, v), 0.0, 1.0);
	float f = mix(0.04, 0.75, metal) + (1.0 - rough) * (1.0 - metal) * 0.75 * pow(1.0 - nv, 4.0);
	vec3 r = reflect(-v, n);
	vec3 refl;
	if (open_sky > 0.5) {
		refl = sky(r) * air;
	} else {
		vec3 a = (room_max - wpos) / r, c = (room_min - wpos) / r;
		vec3 q = max(a, c);
		vec3 d = normalize(wpos + r * max(min(min(q.x, q.y), q.z), 0.01) - room_eye);
		refl = textureLod(pano, vec2(0.5 + atan(d.x, -d.z) / 6.2831853, 0.5 - asin(clamp(d.y, -1.0, 1.0)) / 3.1415927), rough * 6.0).rgb;
		refl = refl * refl * 4.0;
	}
	if (mirror > 0.5) {
		vec2 k = vec2(0.5 + atan(-r.x, r.z) / 6.2831853, (0.5 - asin(clamp(r.y, -1.0, 1.0)) / 3.1415927 - 0.12) / 0.43);
		vec4 h = textureLod(shop_tex, vec2(k.x, clamp(k.y, 0.004, 0.996)), 1.0);
		refl = mix(refl, h.rgb, h.a * step(0.004, k.y));
	}
	refl *= mix(1.0 - rough * 0.85, 1.0, metal) * mix(0.35, 1.0, clamp(dot(l, vec3(2.0)), 0.0, 1.0));
	vec3 inside = vec3(0.0);
	if (shop > 0.5) {
		vec3 an = abs(normalize(wnrm));
		float along = an.x > an.z ? wpos.z : wpos.x, cell = floor(along / 4.4), h = fract(sin(cell * 91.7 + floor(wpos.x * 0.1) * 13.1) * 43758.5);
		vec3 side = an.x > an.z ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
		vec3 d = normalize(-v * 3.2 + side * (along - (cell + 0.5) * 4.4) * 0.8);
		float pitch = asin(clamp(d.y, -1.0, 1.0)) / 3.1415927;
		float row = floor(h * 2.999);
		vec2 k = vec2(atan(d.x, -d.z) / 6.2831853 + h * 7.0, (row + clamp((0.5 - pitch - 0.30) / 0.36, 0.01, 0.99)) / 3.0);
		vec2 gx = dFdx(d.xz) * 0.2, gy = dFdy(d.xz) * 0.2;
		inside = textureGrad(shop_tex, k, gx, gy).rgb;
		inside = inside * inside * vec3(1.5, 1.22, 0.92) + inside * 0.45;
	}
	ALBEDO = (base * l * (1.0 - metal * 0.6) + refl * f * mix(vec3(1.0), base * 1.6, metal)) * expo + glow * mix(glow_col, inside, shop);
}
