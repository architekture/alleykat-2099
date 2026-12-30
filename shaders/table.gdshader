shader_type spatial;
// What a medal lies on: a sheet of paper with a sunburst printed on it, in the colors of its cup. It takes a shadow, and gets darker towards the edges like any table in an advert.
render_mode specular_disabled;
uniform vec3 ground : source_color = vec3(0.1, 0.05, 0.2);
uniform vec3 burst : source_color = vec3(0.3, 0.2, 0.5);
uniform float reach = 9.0;       // metres the rays have come so far
uniform float turn = 0.0;
uniform float flash = 0.0;       // the moment it lands
varying vec2 at;
void vertex() { at = VERTEX.xz; }
void fragment() {
	float far = length(at);
	float ray = step(0.5, fract(atan(at.y, at.x) / TAU * 14.0 + turn)) * step(far, reach);
	vec2 cell = mat2(vec2(0.707, 0.707), vec2(-0.707, 0.707)) * at * 170.0;      // printed cheaply: you can see the dots
	float dot_ = step(length(fract(cell) - 0.5), 0.16 + 0.26 * smoothstep(0.04, 0.34, far));
	vec3 c = mix(ground, burst, ray);
	c = mix(c, c * 0.72, dot_);
	ALBEDO = mix(c, vec3(1.0), flash * 0.5 * ray) * mix(1.0, 0.45, smoothstep(0.10, 0.42, far));
}
