shader_type spatial;
// Terrain3D ground without the 1024-entry region tables, which are too big for many phone browsers. 2 x 2 regions of 128 m.
render_mode unshaded, cull_back, skip_vertex_transform, shadows_disabled;
uniform vec3 _target_pos = vec3(0.0);
uniform float _mesh_size = 48.0;
uniform float _vertex_spacing = 1.0;
uniform highp sampler2DArray _height_maps : repeat_disable, filter_nearest;
uniform vec4 layers = vec4(0.0, 1.0, 2.0, 3.0);
uniform sampler2D light_tex : hint_default_white, repeat_disable, filter_linear;
uniform sampler2D grass_tex : source_color, hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D rock_tex : source_color, hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float expo = 0.6;
uniform vec3 air = vec3(0.62, 0.76, 0.95);
varying vec3 wpos;
float height(vec2 p) {
	p = clamp(floor(p + 0.5), vec2(-128.0), vec2(127.0));
	ivec2 q = ivec2(p) + 128;
	ivec2 r = q / 128;
	int k = r.y * 2 + r.x;
	float l = k == 0 ? layers.x : (k == 1 ? layers.y : (k == 2 ? layers.z : layers.w));
	return texelFetch(_height_maps, ivec3(q - r * 128, int(l)), 0).r;
}
uniform float photo = 0.0;
void vertex() {
	vec3 v = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float scale = MODEL_MATRIX[0][0], inv = 1.0 / scale;
	float m = max(abs(v.x - _target_pos.x), abs(v.z - _target_pos.z));
	float k = smoothstep(0.0, 1.0, (m * inv - _mesh_size - 4.0) / (_mesh_size - 4.0));
	vec2 f = fract(VERTEX.xz * 0.5) * 2.0;
	vec2 shift = scale < _vertex_spacing + 1e-6 ? mix(f, vec2(f.x, -f.y), round(fract(round(mod(v.z * inv, 4.0)) * round(mod(v.x * inv, 4.0)) * 0.25))) : f * round((fract(v.xz * 0.25 * inv) - 0.5) * 4.0);
	float h = mix(height(v.xz), height(v.xz - shift * scale), k);
	v.xz -= shift * scale * k;
	v.y = h;
	wpos = v;
	VERTEX = (VIEW_MATRIX * vec4(v, 1.0)).xyz;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}
void fragment() {
	vec3 n = normalize(cross(dFdy(wpos), dFdx(wpos)));
	n = n.y < 0.0 ? -n : n;
	vec3 g = texture(grass_tex, wpos.xz * 0.23).rgb;
	float big = texture(grass_tex, wpos.xz * 0.021).g * 0.6 + texture(grass_tex, wpos.xz * 0.0053).r * 0.6;
	vec3 c = g * mix(vec3(0.30, 0.62, 0.24), vec3(0.62, 0.80, 0.34), clamp(big * 1.8 - 0.3, 0.0, 1.0));
	if (photo > 0.5) c = g * mix(vec3(0.44, 0.54, 0.30), vec3(0.72, 0.74, 0.44), clamp(big * 1.8 - 0.3, 0.0, 1.0));
	c = mix(texture(rock_tex, wpos.xz * 0.12).rgb * vec3(0.9, 0.82, 0.7), c, smoothstep(0.70, 0.86, n.y));
	vec2 uv = wpos.xz / 180.0 + 0.5;
	vec3 l = texture(light_tex, uv).rgb;
	l = l * l * 6.0;
	vec3 open = vec3(2.9, 2.55, 2.0) * clamp(dot(n, normalize(vec3(0.627, 0.541, 0.561))), 0.0, 1.0) / 0.541 * 0.55 + vec3(0.5, 0.7, 1.0);
	vec2 e = abs(uv - 0.5);
	l = mix(l, open, smoothstep(0.40, 0.49, max(e.x, e.y)));
	float d = 1.0 - exp(-max(length(wpos - CAMERA_POSITION_WORLD) - 30.0, 0.0) * 0.0052);
	ALBEDO = mix(c * l * expo, air, d);
}
