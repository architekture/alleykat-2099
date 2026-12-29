shader_type spatial;
// The light on a checkpoint, all of it in one mesh. UV2.x says which part this is, UV2.y how far along the rainbow it starts.
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
const float ACROSS = 0.0, UP = 1.0, STREET = 2.0, TUBE = 3.0;      // the last is the curtain between the posts
varying flat float part;
varying float start;
void vertex() {
	part = UV2.x;
	start = UV2.y;
	vec4 view = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	view.xyz *= part == STREET ? 0.99 : 1.0;      // toward the camera, so it never fights the ground it lies on
	POSITION = PROJECTION_MATRIX * view;
}
void fragment() {
	float away = length(VERTEX);
	vec3 hue = clamp(abs(fract(TIME * 0.12 + start + vec3(0.0, 0.667, 0.333)) * 6.0 - 3.0) - 1.0, 0.0, 1.0);
	hue = mix(hue, vec3(1.0), 0.12);
	float lit, dark = 0.0;
	if (part == TUBE) {
		lit = 1.0;
		dark = 1.0;
		hue = mix(hue, vec3(1.0), 0.45);
	} else if (part == ACROSS || part == UP) {      // a dark board, a chevron every UV unit, on the move
		vec2 at = part == UP ? UV.yx : UV;
		float wing = part == UP ? abs(fract(at.y) - 0.5) : abs(at.y - 0.5);
		lit = step(fract(at.x + wing * 0.9 - TIME * 1.1), 0.5) * step(wing, 0.42);
		dark = 0.86;
	} else if (part == STREET) {                    // UV.y runs from 0 to 1 the way you ride, UV.x from -1 to 1 across
		float ends = smoothstep(0.0, 0.25, UV.y) * smoothstep(1.0, 0.6, UV.y);
		float arrow = step(fract(UV.y * 5.0 + abs(UV.x) * 0.8 - TIME * 1.1), 0.4);
		lit = ends * (0.28 + 0.5 * arrow + 0.5 * step(0.94, abs(UV.x)));
	} else {
		lit = 0.55 * (1.0 - UV.y) * (1.0 - UV.y) * (0.75 + 0.25 * step(0.5, fract(UV.y * 9.0 - TIME * 0.6))) * smoothstep(2.0, 9.0, away);
	}
	float near = 1.0 - smoothstep(170.0, 250.0, away);
	ALBEDO = (hue * lit + vec3(0.03, 0.015, 0.06) * dark) * near;
	ALPHA = dark * near;
}
