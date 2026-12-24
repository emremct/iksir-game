shader_type spatial;
// A photograph of a yard behind the windows: far away, a little out of focus and bright, as the eye sees it from inside a room.
render_mode unshaded, cull_disabled, shadows_disabled;
uniform sampler2D tex : source_color, repeat_enable, filter_linear_mipmap;
uniform float centre = 0.44;
uniform float expo = 1.7;
varying vec3 wpos;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 d = normalize(wpos - CAMERA_POSITION_WORLD);
	float yaw = atan(-d.x, d.z) / 6.2831853, pitch = asin(d.y) / 3.1415927;
	vec2 uv = vec2(centre + yaw, clamp((0.5 - pitch - 0.23) / 0.42, 0.002, 0.998));
	vec3 c = textureLod(tex, uv, 0.9).rgb;
	ALBEDO = (c * vec3(1.06, 1.0, 0.92) + 0.03) * expo;
}
