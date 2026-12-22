shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
uniform float magic = 0.0;
uniform float swirl = 0.0;
uniform vec3 light = vec3(0.5);
varying vec3 pos;
varying vec3 nrm;
void vertex() { pos = VERTEX; nrm = NORMAL; }
void fragment() {
	float t = TIME;
	vec3 cola = mix(vec3(0.10, 0.030, 0.012), vec3(0.22, 0.075, 0.03), pos.y + 0.5);
	vec3 green = mix(vec3(0.015, 0.30, 0.17), vec3(0.16, 0.85, 0.42), pos.y + 0.5);
	vec3 murk = vec3(0.22, 0.20, 0.10);
	vec3 c = magic < 0.5 ? mix(cola, murk, magic * 2.0) : mix(murk, green, magic * 2.0 - 1.0);
	float glow = smoothstep(0.5, 1.0, magic);
	if (nrm.y > 0.5) {
		float r = length(pos.xz) / 0.038, a = atan(pos.z, pos.x);
		float s = sin(a * 2.0 + r * 9.0 - t * (1.0 + swirl * 9.0)) * 0.5 + 0.5;
		c = mix(c, c * 1.7 + 0.05, s * (0.25 + swirl * 0.5));
		float foam = smoothstep(0.80, 0.97, r + 0.05 * sin(a * 9.0 + t * 1.3) + 0.03 * sin(a * 23.0 - t));
		c = mix(c, mix(vec3(0.62, 0.45, 0.28), vec3(0.75, 1.0, 0.82), glow), foam * 0.85);
	} else {
		float b = smoothstep(0.93, 1.0, sin(pos.x * 420.0 + sin(pos.y * 9.0) * 2.0) * sin(pos.y * 26.0 - t * 3.5 + floor(pos.x * 66.0) * 2.0));
		c += b * mix(vec3(0.12, 0.06, 0.03), vec3(0.35, 0.6, 0.45), glow);
	}
	vec3 n = normalize(NORMAL);
	c *= 0.75 + 0.5 * pow(clamp(n.z, 0.0, 1.0), 1.5);
	ALBEDO = c * (light * 2.4 + glow * 0.45);
}
