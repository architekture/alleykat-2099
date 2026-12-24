shader_type sky;
uniform int mood = 0;      // 0 skyline at dusk, 1 desert, 2 fog
// the look of moods 3 and up comes from Psx.MOODS
uniform vec3 low : source_color; uniform vec3 mid : source_color; uniform vec3 high : source_color;
uniform vec3 land_far : source_color; uniform vec3 land_near : source_color;
uniform float hills = 0.0; uniform float alps = 0.0; uniform float city = 0.0; uniform float stars = 0.0; uniform float clouds = 0.0;
uniform vec4 peak = vec4(0.0); uniform vec3 sun = vec3(0.0);
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void sky() {
	float y = EYEDIR.y;
	float a = atan(EYEDIR.x, -EYEDIR.z) / TAU + 0.5;
	float b = floor(clamp(y, 0.0, 1.0) * 22.0) / 22.0;                 // banded gradient
	vec3 c = mix(vec3(0.98, 0.42, 0.26), vec3(0.55, 0.16, 0.42), smoothstep(0.0, 0.22, b));
	c = mix(c, vec3(0.10, 0.06, 0.22), smoothstep(0.18, 0.62, b));
	vec2 g = floor(vec2(a * 900.0, y * 260.0));
	c += step(0.996, h(g)) * smoothstep(0.25, 0.6, y) * 0.8;            // stars
	vec2 s = vec2(-0.5 * PI, 0.0);                                      // big western sun, sliced like a synth record sleeve
	float d = length(vec2((a - 0.25) * TAU, y - 0.13));
	if (d < 0.15 && fract(y * 34.0) > 0.30 - y * 0.6) c = mix(vec3(1.0, 0.35, 0.45), vec3(1.0, 0.85, 0.4), clamp((y) / 0.28, 0.0, 1.0));
	if (mood > 2) {
		c = mix(mix(low, mid, smoothstep(0.0, 0.24, b)), high, smoothstep(0.18, 0.66, b));
		c += step(0.996, h(g)) * smoothstep(0.25, 0.6, y) * stars;
		float f = a * TAU, q = floor(y * 130.0) / 130.0;
		if (sun.z > 0.0 && length(vec2((a - sun.x) * TAU, y - sun.y)) < sun.z && fract(y * 34.0) > 0.30 - y * 0.6) c = mix(vec3(1.0, 0.45, 0.35), vec3(1.0, 0.90, 0.5), clamp(y / 0.28, 0.0, 1.0));
		for (int k = 0; k < 4; k++) {                                   // long flat clouds
			float n = float(k), band = 0.13 + 0.11 * n, wide = 0.030 + 0.012 * n;
			float puff = 0.5 + 0.5 * sin(f * (2.0 + n) + n * 2.3) * sin(f * (5.0 + n * 2.0) + n);
			if (abs(q - band - 0.02 * sin(f * 3.0 + n)) < wide * smoothstep(0.35, 0.9, puff)) c = mix(c, mix(low, mid, 0.45 + 0.12 * n) * (q > band ? 1.10 : 0.86), clouds);
		}
		float e = 0.55 * sin(f * 3.0 + 1.0) + 0.30 * sin(f * 7.0) + 0.15 * abs(sin(f * 19.0));
		if (alps > 0.0) {
			float m = 0.10 + 0.035 * e + 0.030 * abs(sin(f * 11.0 + 1.0)) + 0.016 * abs(sin(f * 31.0));
			if (y < m) c = mix(land_far, vec3(1.0, 0.90, 0.92), y > m - 0.028 - 0.012 * abs(sin(f * 47.0)) ? 0.75 : 0.0);
		}
		if (peak.y > 0.0) {                                                    // one big volcano
			float d2 = abs(a - peak.x) * TAU, m = peak.y - max(0.0, d2 - 0.035) * peak.y / peak.z * (1.0 - 0.35 * smoothstep(0.0, peak.z, d2));
			if (y < m) c = mix(mix(low, land_far, 0.8), vec3(1.0, 0.93, 0.92), y > peak.y * (0.62 + 0.10 * abs(sin(f * 60.0))) ? peak.w * 0.8 : 0.0);
		}
		if (y < hills * (0.75 + 0.45 * e)) c = land_far;
		if (y < hills * (0.42 + 0.30 * sin(f * 4.0 + 2.0) + 0.10 * sin(f * 13.0))) c = land_near;
		float w = floor(a * 170.0), t = (0.012 + 0.085 * h(vec2(w, 3.0)) * h(vec2(floor(a * 26.0), 7.0))) * city;
		if (y < t) c = h(floor(vec2(a * 900.0, y * 260.0))) > 0.80 ? vec3(1.0, 0.74, 0.44) : land_near * 0.85;
		if (y < 0.0) c = land_near;
		COLOR = c;
	} else {
	if (mood == 1) c *= vec3(1.08, 0.94, 0.78);
	if (mood == 2) {                                                    // fog banks along the horizon, thinning upward
		float f = a * TAU;
		float puff = 0.5 + 0.22 * sin(f * 5.0 + 1.0) + 0.16 * sin(f * 11.0) + 0.12 * sin(f * 23.0 + 2.0);
		c = mix(c, vec3(0.98, 0.66, 0.52), 0.35 * (1.0 - smoothstep(0.1, 0.5, y)));
		for (int k = 2; k >= 0; k--) {
			float top = 0.03 + 0.055 * float(k) + 0.05 * puff * (1.0 + 0.4 * sin(f * 3.0 + float(k) * 2.0));
			c = mix(c, vec3(0.84, 0.55, 0.54), 0.52 * (1.0 - smoothstep(top - 0.02, top, floor(y * 130.0) / 130.0)));
		}
		if (y < 0.012) c = vec3(0.80, 0.50, 0.50);
	} else if (mood == 1) {                                                 // layered mountain ranges instead of a skyline
		for (int k = 0; k < 3; k++) {
			float f = a * TAU * (3.0 + float(k)) + float(k) * 2.1;
			float m = 0.085 - 0.027 * float(k) + 0.022 * sin(f) + 0.014 * sin(f * 2.7 + 1.0) + 0.008 * abs(sin(f * 7.3)) + 0.004 * abs(sin(f * 23.0));
			if (y < m) c = mix(vec3(0.62, 0.26, 0.36), vec3(0.24, 0.10, 0.20), float(k) / 2.0);
		}
		if (y < 0.0) c = vec3(0.34, 0.16, 0.18);
	} else {
	float col = floor(a * 150.0);                                       // far skyline silhouette
	float t = 0.015 + 0.075 * h(vec2(col, 3.0)) * h(vec2(floor(a * 24.0), 7.0));
	if (y < t) { c = vec3(0.20, 0.09, 0.24); if (h(floor(vec2(a * 900.0, y * 260.0))) > 0.88) c = vec3(0.95, 0.65, 0.35); }
	if (y < 0.0) c = vec3(0.20, 0.09, 0.24);
	}
	COLOR = c;
	}
}
