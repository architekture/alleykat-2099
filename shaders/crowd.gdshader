shader_type spatial;
// Pedestrians. The same PS1 look as psx.gdshader, plus the skeleton: every person is one mesh, and the joints bend here.
// CUSTOM0 = colour. UV2.x = bone + 16 * clothing slot (0 fixed colour, 1 top, 2 bottom), UV2.y = height in metres.
// INSTANCE_CUSTOM = walk phase, stride 0..1, panic 0..1, top colour * 16 + bottom colour.
// Instance colour = looking at a phone 0..1 (minus: in the left hand), squat 0..1 (the feet stay where they are, the hips come down), fist in the air 0..1.
render_mode vertex_lighting, specular_disabled, cull_back;
uniform sampler2D tex : source_color, filter_nearest, repeat_disable;
uniform sampler2D tex_far : source_color, filter_linear_mipmap, repeat_disable;
uniform vec3 cloth[16];
varying vec3 col;
varying float lit;
// The picture's alpha: 1 takes the colour of the cloth, .5 keeps its own, 0 glows.

vec3 bend(vec3 p, float pivot, float a) {          // about a joint's left-right axis; positive swings a hanging limb forward (-Z) and tips what is above backward
	p.y -= pivot;
	return vec3(p.x, p.y * cos(a) - p.z * sin(a) + pivot, p.y * sin(a) + p.z * cos(a));
}
void vertex() {
	int code = int(UV2.x + 0.5), bone = code % 16, slot = code / 16;
	float h = UV2.y, ph = INSTANCE_CUSTOM.x, go = INSTANCE_CUSTOM.y, panic = INSTANCE_CUSTOM.z;
	float read = abs(COLOR.r), squat = COLOR.g, rage = COLOR.b;
	int wear = int(INSTANCE_CUSTOM.w + 0.5);
	vec3 c = CUSTOM0.rgb;
	if (slot == 1) c = cloth[wear / 16];
	if (slot == 2) c = cloth[wear % 16];
	col = pow(c, vec3(2.2));
	bool left = bone % 2 == 1;
	float s = left ? 1.0 : -1.0;
	float swing = sin(ph) * s, lift = max(0.0, cos(ph) * s);
	vec3 p = VERTEX, n = NORMAL;
	float upper = 0.0, lower = 0.0;
	float thigh = 1.95, shin = -2.25;              // all the way down
	float drop = h * (0.50 - 0.23 * cos(thigh * squat) - 0.27 * cos((thigh + shin) * squat));
	float lean = 0.20 * read + 0.70 * squat + 0.10 * rage;
	float torso = smoothstep(0.52, 0.66, p.y / h);
	lit = 0.0;
	if (bone >= 1 && bone <= 4) {
		upper = mix(swing * 0.50 * go, 0.35 + 0.55 * swing, panic);
		lower = mix(-(0.06 + 0.95 * lift) * go, -0.9 - 0.4 * swing, panic);
		upper = mix(upper, thigh, squat);
		lower = mix(lower, shin, squat);
		if (bone >= 3) { p = bend(p, 0.27 * h, lower); n = bend(n, 0.0, lower); }
		p = bend(p, 0.50 * h, upper); n = bend(n, 0.0, upper);
		torso = 0.0;
	} else if (bone >= 5 && bone <= 8 || bone >= 10) {          // 10 and 11: a phone, in the right and the left hand
		float held = left == (COLOR.r < 0.0) ? read : 0.0;
		bool fist = !left;
		upper = mix(-swing * 0.42 * go, 0.72, held);
		lower = mix(0.18 + 0.22 * go, 1.52, held);
		upper = mix(upper, fist ? 2.25 + 0.30 * sin(ph * 2.0) : -0.35, rage);
		lower = mix(lower, fist ? 0.95 - 0.55 * sin(ph * 2.0) : 1.10, rage);
		upper = mix(mix(upper, 2.5 + 0.35 * swing, panic), 1.25, squat);
		lower = mix(mix(lower, 0.5 + 0.4 * swing, panic), 0.35, squat);
		if (bone >= 10) p = mix(vec3(p.x, 0.462 * h, 0.0), p, held);
		if (bone >= 7) { p = bend(p, 0.63 * h, lower); n = bend(n, 0.0, lower); }
		p = bend(p, 0.80 * h, upper); n = bend(n, 0.0, upper);
		p.x += p.z * 0.42 * held * (left ? -1.0 : 1.0);          // in front of them, not of the shoulder
		torso = 1.0;
	} else if (bone == 9) {                        // a skirt opens with the stride
		float low = clamp(0.55 - p.y / h, 0.0, 0.5);
		p.z += low * h * 0.32 * sin(ph) * go * clamp(p.x * 12.0, -1.0, 1.0);
		p.z *= 1.0 + low * (1.3 * go + 1.6 * panic);
		p.y += low * h * 0.85 * squat;
		p.z -= low * h * 0.45 * squat;
	} else {
		float head = smoothstep(0.82, 0.85, p.y / h), nod = head * (0.45 * squat - 0.95 * read);
		lit = head * read * max(0.0, -n.z);
		p = bend(p, 0.845 * h, nod); n = bend(n, 0.0, nod);
	}
	p = bend(p, 0.56 * h, -lean * torso); n = bend(n, 0.0, -lean * torso);
	p.y += (abs(cos(ph)) - 0.7) * 0.035 * go - drop;
	VERTEX = p;
	NORMAL = normalize(n);
}
void fragment() {
	vec2 px = UV * vec2(textureSize(tex, 0));
	vec4 t = mix(texture(tex, UV), texture(tex_far, UV), smoothstep(0.7, 1.3, max(length(dFdx(px)), length(dFdy(px)))));
	vec3 dye = mix(vec3(1.0), col, clamp(t.a * 2.0 - 1.0, 0.0, 1.0));
	ALBEDO = t.rgb * dye;
	EMISSION = ALBEDO * clamp(1.0 - t.a * 2.0, 0.0, 1.0) * 1.6 + t.rgb * sqrt(dye) * vec3(0.30, 0.62, 0.85) * lit;
}
