shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;
uniform sampler2D tex : source_color, filter_nearest, repeat_disable;
uniform vec4 tint : source_color = vec4(0.0, 0.0, 0.02, 0.7);
void vertex() {
	vec4 view = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	POSITION = PROJECTION_MATRIX * vec4(view.xyz * 0.988, 1.0);      // toward the camera, so it never fights the ground it lies on
}
void fragment() { ALBEDO = tint.rgb; ALPHA = min(1.0, floor(texture(tex, UV).a * 8.0) / 4.0) * tint.a * COLOR.a; }
