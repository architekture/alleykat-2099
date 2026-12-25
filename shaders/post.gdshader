shader_type canvas_item;
// 15-bit colour with the PlayStation's ordered dither. The world is drawn at a quarter of the size of the screen, so its pixels are 4 across
uniform sampler2D screen : hint_screen_texture, filter_nearest;
void fragment() {
	const float M[16] = {-4.0, 0.0, -3.0, 1.0, 2.0, -2.0, 3.0, -1.0, -3.0, 1.0, -4.0, 0.0, 3.0, -1.0, 2.0, -2.0};
	ivec2 p = ivec2(FRAGCOORD.xy) / 4 % 4;
	vec3 c = texture(screen, SCREEN_UV).rgb * 255.0 + M[p.y * 4 + p.x] * 1.4;
	COLOR = vec4(floor(clamp(c, 0.0, 255.0) / 8.0) * 8.0 / 248.0, 1.0);
}
