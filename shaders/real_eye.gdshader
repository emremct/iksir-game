shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
uniform vec3 light_direct = vec3(0.3);
uniform vec3 light_soft = vec3(0.3);
uniform vec3 key_dir = vec3(0.3, 0.9, 0.3);
uniform float expo = 1.8;
uniform float vanish = 0.0;
uniform vec2 look = vec2(0.0);
uniform vec3 iris : source_color = vec3(0.30, 0.17, 0.09);
varying vec3 wpos;
varying vec3 wnrm;
void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = MODEL_NORMAL_MATRIX * NORMAL;
}
float h1(float x) { return fract(sin(x * 91.7) * 4375.5); }
void fragment() {
	if (vanish > 0.45) discard;
	vec2 c = UV - vec2(0.5);
	vec2 p = c - look;
	float d = length(p), w = fwidth(d) + 0.006, an = atan(p.y, p.x);
	float R = 0.245;
	vec3 white_ = mix(vec3(0.74, 0.70, 0.67), vec3(0.62, 0.42, 0.37), smoothstep(0.22, 0.50, abs(c.x)));
	float f = an * 14.0, i = floor(f), k = mix(h1(i), h1(i + 1.0), fract(f));
	float f2 = an * 33.0, i2 = floor(f2);
	k = k * 0.6 + 0.4 * mix(h1(i2 + 7.0), h1(i2 + 8.0), fract(f2));
	float r = d / R;
	vec3 ir = iris * (0.45 + 0.9 * k) * mix(1.35, 0.55, smoothstep(0.45, 1.0, r));
	ir *= 0.75 + 0.7 * smoothstep(-0.15, 0.2, p.y); // light gathers at the lower side
	vec3 col = mix(ir, white_, smoothstep(R - 0.035, R + 0.02, d));
	col = mix(col, vec3(0.006), 1.0 - smoothstep(0.092 - w, 0.098 + w, d));
	float lid = smoothstep(0.02, 0.36, UV.y) * mix(1.0, 0.72, smoothstep(0.62, 0.95, UV.y)); // the shade of the upper lid
	vec3 l = light_soft * 1.15 + light_direct * 0.55;
	col *= l * mix(0.30, 1.0, lid);
	vec3 n = normalize(wnrm), v = normalize(CAMERA_POSITION_WORLD - wpos), h = normalize(key_dir + v);
	float gl = pow(clamp(dot(n, normalize(h + vec3(0.0, -0.15, 0.0))), 0.0, 1.0), 900.0) * 1.6;
	gl += (1.0 - smoothstep(0.030, 0.046, length((p - vec2(-0.07, -0.10)) * vec2(1.0, 0.8)))) * 0.55; // a window
	col += (light_soft * 0.9 + light_direct * 0.8) * gl * lid + light_soft * 0.03;
	ALBEDO = col * expo;
}
