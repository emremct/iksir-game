shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
uniform vec3 light_direct = vec3(0.3);
uniform vec3 light_soft = vec3(0.3);
uniform float expo = 1.8;
uniform float vanish = 0.0;
uniform vec2 look = vec2(0.0);
uniform vec3 iris : source_color = vec3(0.36, 0.20, 0.10);
void fragment() {
	if (vanish > 0.45) discard;
	vec2 p = UV - vec2(0.5) - look;
	float d = length(p), w = fwidth(d) + 0.004;
	vec3 c = mix(vec3(0.86, 0.85, 0.83), vec3(0.62, 0.50, 0.46), smoothstep(0.30, 0.52, length(UV - vec2(0.5))));
	vec3 ir = iris * mix(0.45, 1.5, smoothstep(-0.18, 0.2, p.y)) * (0.8 + 0.4 * sin(atan(p.y, p.x) * 23.0) * smoothstep(0.10, 0.2, d));
	c = mix(c, ir, 1.0 - smoothstep(0.225 - w, 0.235 + w, d));
	c = mix(c, iris * 0.18, smoothstep(0.195, 0.225, d) * (1.0 - smoothstep(0.23, 0.245, d)));
	c = mix(c, vec3(0.012), 1.0 - smoothstep(0.115 - w, 0.12 + w, d));
	c *= mix(0.55, 1.0, smoothstep(0.16, 0.42, UV.y));
	float g = 1.0 - smoothstep(0.045, 0.06, length(p - vec2(0.075, -0.085)));
	g += 0.5 * (1.0 - smoothstep(0.02, 0.035, length(p - vec2(-0.07, 0.08))));
	vec3 l = light_soft * 1.7 + light_direct * 0.85;
	ALBEDO = (c * l + g * (l * 0.8 + 0.12)) * expo;
}
