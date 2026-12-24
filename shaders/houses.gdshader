shader_type spatial;
// The houses round the school yard: a photograph whose sky has been cut out, always at the horizon.
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
uniform sampler2D tex : source_color, repeat_enable, filter_linear_mipmap;
uniform float centre = 0.5;
uniform float expo = 1.0;
uniform vec3 air = vec3(0.62, 0.76, 0.95);
varying vec3 wpos;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 d = normalize(wpos - CAMERA_POSITION_WORLD);
	float yaw = atan(-d.x, d.z) / 6.2831853, pitch = asin(d.y) / 3.1415927;
	float v = (0.5 - pitch - 0.12) / 0.43;
	vec4 c = textureLod(tex, vec2(centre + yaw, clamp(v, 0.004, 0.996)), 0.0);
	c.rgb = pow(c.rgb, vec3(0.92)) * vec3(1.12, 1.04, 0.92);
	ALBEDO = mix(c.rgb * expo, air, 0.10);
	ALPHA = c.a * step(0.004, v);
}
