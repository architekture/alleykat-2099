shader_type spatial;
// skid marks: flat colour, pulled toward the camera so the road never shows through
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
void vertex() {
	vec4 view = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	POSITION = PROJECTION_MATRIX * vec4(view.xyz * 0.99, 1.0);
}
void fragment() { ALBEDO = vec3(0.05, 0.04, 0.07); ALPHA = 0.75; }
