shader_type spatial;
// Lashes, eyebrows and the glass of spectacles.
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
uniform vec3 light_direct = vec3(0.3);
uniform vec3 light_soft = vec3(0.3);
uniform float expo = 1.8;
uniform float vanish = 0.0;
uniform sampler2D tex : hint_default_white, filter_linear_mipmap;
uniform sampler2D brow_tex : hint_default_white, filter_linear_mipmap;
varying flat int kind; // 0 lash 1 brow 2 glass
void vertex() { kind = int(CUSTOM0.x + 0.5); }
void fragment() {
	if (vanish > 0.35) discard;
	ALBEDO = COLOR.rgb * COLOR.rgb * (light_soft + light_direct * 0.5) * expo;
	float a = pow(texture(tex, UV).a, 0.75), b = pow(texture(brow_tex, UV).a, 0.75) * 1.5;
	ALPHA = clamp(kind == 0 ? a : b, 0.0, 1.0);
	if (kind == 2) {
		ALBEDO = vec3(0.8, 0.92, 1.0);
		ALPHA = 0.07;
	}
}
