shader_type spatial;
// The lights on a gate, all of them in one mesh. UV2.x says which part this is, UV2.y how far along the rainbow it starts; for a lamp, which of the three it is.
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
const float ACROSS = 0.0, UP = 1.0, STREET = 2.0, TUBE = 3.0, LAMP = 4.0, CHECKS = 5.0;
uniform float lamps = 0.0;      // how many of the start's three are red. 4: green
varying flat float part;
varying flat float which;
varying float start;
float dice(float n) { return fract(sin(n * 91.7) * 4375.5); }
void vertex() {
	part = UV2.x;
	which = UV2.y;
	start = UV2.y;
	vec4 view = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	view.xyz *= part == STREET ? 0.99 : 1.0;      // toward the camera, so it never fights the ground it lies on
	POSITION = PROJECTION_MATRIX * view;
}
void fragment() {
	float away = length(VERTEX);
	vec3 hue = clamp(abs(fract(TIME * 0.07 + start + vec3(0.0, 0.667, 0.333)) * 6.0 - 3.0) - 1.0, 0.0, 1.0);
	hue = mix(hue, vec3(0.62, 0.56, 0.50), 0.12);
	hue += (1.0 - hue) * 0.75 * max(0.0, 0.62 - dot(hue, vec3(0.30, 0.59, 0.11)));      // blue is as bright as yellow
	float lit = 0.0;
	if (part == ACROSS || part == UP) {              // five chevrons that stay put and come on one after the other: from the outside of the turn in, or from both ends to the middle
		float n = floor(UV.x);
		float order = part == UP ? 2.0 - abs(n - 2.0) : n;
		float beat = fract(TIME / 1.5) * 1.5;
		float on = step(order * (part == UP ? 0.22 : 0.13), beat) * step(beat, 1.32);
		vec2 at = part == UP ? vec2(UV.y, fract(UV.x)) : vec2(fract(UV.x), UV.y);
		float wing = abs(at.y - 0.5);
		float x = at.x - (part == UP ? 0.92 : 0.80) + wing * (part == UP ? 2.0 : 1.1);
		float thick = mix(0.25, 0.36, smoothstep(30.0, 90.0, away)) * (part == UP ? 1.35 : 1.0);
		lit = step(x, 0.0) * step(-thick, x) * step(wing, part == UP ? 0.27 : 0.40) * mix(0.24, 0.85 + 0.15 * dice(n + start * 7.0), on);
	} else if (part == TUBE) {                        // light strip, a metre a piece: some are out, and one in every few cannot decide
		float piece = floor(UV.x) + start * 31.0;
		float luck = dice(piece);
		lit = step(0.06, fract(UV.x)) * (luck < 0.16 ? 0.05 : luck < 0.30 ? 0.25 + 0.45 * step(0.35, dice(floor(TIME * 11.0) + piece)) : 0.85);
		hue = mix(hue, vec3(1.0, 0.93, 0.84), 0.25);
	} else if (part == STREET) {                      // UV from -1 to 1, across and along
		vec2 e = 1.0 - UV * UV;
		lit = 0.34 * e.y * e.y * (0.45 + 0.55 * abs(UV.x)) * step(abs(UV.x), 1.0);
	} else if (part == LAMP) {                        // out of an old traffic light, UV from -1 to 1
		float r = length(UV);
		bool go = lamps > 3.5;
		hue = go ? vec3(0.25, 1.0, 0.45) : vec3(1.0, 0.16, 0.10);
		lit = step(r, 1.0) * (go || which < lamps ? 1.0 - 0.35 * r * r : 0.10 + 0.05 * step(0.75, r));
	} else {                                          // a checkered flag in light bulbs, UV in checks
		vec2 cell = floor(UV);
		vec2 in_cell = abs(fract(UV) - 0.5);
		hue = vec3(1.0, 0.90, 0.72);
		lit = step(max(in_cell.x, in_cell.y), 0.45) * mix(0.05, 0.62 + 0.25 * dice(cell.x * 3.1 + cell.y), mod(cell.x + cell.y + floor(TIME * 2.2), 2.0));
	}
	ALBEDO = hue * lit * (1.0 - smoothstep(170.0, 250.0, away));
	ALPHA = 0.0;
}
