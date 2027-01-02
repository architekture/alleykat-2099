shader_type canvas_item;
// Everything PixelUI draws goes through here, and all of it comes out as it went in, except big letters: those keep their color at the top and get darker towards their feet, in dots instead of a blend.
// PixelUI._dotted marks them: alpha is 10, plus the height of a capital in pixels of text, plus half of the real alpha.
// A string is drawn from its baseline, so VERTEX.y is how far below that we are.

varying flat float tall;            // 0 for everything else
varying flat vec3 deep;             // what the color is multiplied with at the feet
varying vec2 at;

vec3 to_hsv(vec3 c) {
	float v = max(c.r, max(c.g, c.b));
	float d = v - min(c.r, min(c.g, c.b));
	float h = 0.0;
	if (d > 0.0) h = v == c.r ? (c.g - c.b) / d : (v == c.g ? 2.0 + (c.b - c.r) / d : 4.0 + (c.r - c.g) / d);
	return vec3(fract(h / 6.0), v > 0.0 ? d / v : 0.0, v);
}

vec3 to_rgb(vec3 c) {
	return c.z * mix(vec3(1.0), clamp(abs(fract(c.x + vec3(1.0, 2.0 / 3.0, 1.0 / 3.0)) * 6.0 - 3.0) - 1.0, 0.0, 1.0), c.y);
}

vec3 shade(vec3 rgb) {              // the same color with less light on it
	vec3 c = to_hsv(rgb);
	if (c.y < 0.2) c = vec3(c.x * 0.7, c.y * 1.8, c.z * 0.85);      // cream only gets a little warmer, or it looks dirty
	else if (c.x > 0.05 && c.x < 0.19) c = vec3(c.x * 0.38, c.y * 1.15, c.z * 0.83);      // yellow and orange go redder: any darker and they look burnt
	else if (c.x > 0.45 && c.x < 0.60) c = vec3(c.x + 0.105, c.y * 0.95, c.z * 0.86);      // cyan goes blue, with a little violet in it
	else c = vec3(c.x < 0.19 ? c.x * 0.5 : (c.x < 0.66 ? c.x + 0.07 : c.x - 0.06), c.y * 1.1, c.z * 0.72);      // pink goes purple, and so on
	return to_rgb(vec3(c.x, min(c.y, 1.0), c.z));
}

float bayer(vec2 p) {               // 4 by 4, 0..1
	ivec2 q = ivec2(mod(p, 4.0));
	int b = ((q.x & 1) ^ (q.y & 1)) * 8 + (q.y & 1) * 4 + ((q.x >> 1) ^ (q.y >> 1)) * 2 + (q.y >> 1);
	return (float(b) + 0.5) / 16.0;
}

void vertex() {
	at = VERTEX;
	tall = 0.0;
	deep = vec3(1.0);
	if (COLOR.a > 9.0) {
		tall = floor(COLOR.a - 10.0);
		COLOR.a = (COLOR.a - 10.0 - tall) * 2.0;
		deep = shade(COLOR.rgb) / max(COLOR.rgb, vec3(0.02));
	}
}

void fragment() {
	if (tall > 0.0) {
		float k = smoothstep(0.30, 1.05, 1.0 + at.y / tall) * 3.0;      // three steps, with dots from each to the next
		k = (floor(k) + step(bayer(floor(at)), fract(k))) / 3.0;
		COLOR.rgb *= mix(vec3(1.0), deep, clamp(k, 0.0, 1.0));
	}
}
