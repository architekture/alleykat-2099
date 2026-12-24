shader_type spatial;
// additive light pools / halos, or multiply-style blob shadows when dark=true via alpha
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
uniform sampler2D tex : source_color, filter_nearest, repeat_disable;
uniform vec4 tint : source_color = vec4(1.0);
void vertex() {
	vec4 view = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	POSITION = PROJECTION_MATRIX * vec4(view.xyz * 0.985, 1.0);      // toward the camera, so it never fights the ground it lies on
}
void fragment() { float a = texture(tex, UV).a; ALBEDO = tint.rgb * COLOR.rgb; ALPHA = floor(a * 6.0) / 6.0 * tint.a; }
