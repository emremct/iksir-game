shader_type spatial;
render_mode unshaded, blend_mix, cull_back, shadows_disabled, depth_draw_never;
uniform float strength = 0.5;
uniform vec3 color = vec3(0.0);
void fragment() {
	float d = length(UV - 0.5) * 2.0;
	ALBEDO = color;
	ALPHA = strength * pow(clamp(1.0 - d, 0.0, 1.0), 1.5);
}
