shader_type spatial;
// Sunlight that hangs in the dusty air of a classroom.
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;

uniform vec3 tint = vec3(1.0, 0.80, 0.50);
uniform float power = 0.10;

void fragment() {
	float edge = smoothstep(0.0, 0.18, UV.y) * smoothstep(1.0, 0.82, UV.y);
	float along = pow(1.0 - UV.x, 1.35) * smoothstep(0.0, 0.05, UV.x);
	vec3 n = normalize(NORMAL);
	float face = smoothstep(0.02, 0.45, abs(dot(n, VIEW)));
	float near = smoothstep(0.35, 1.4, -VERTEX.z);
	ALBEDO = tint;
	ALPHA = power * edge * along * face * near;
}
