shader_type spatial;
// Pedestrians. The same PS1 look as psx.gdshader, plus the skeleton: every person is one mesh, and the joints bend here.
// UV2.x = bone + 16 * clothing slot (0 fixed colour, 1 top, 2 bottom), UV2.y = height in metres.
// INSTANCE_CUSTOM = walk phase, stride 0..1, panic 0..1, top colour * 16 + bottom colour.
render_mode vertex_lighting, specular_disabled, cull_back;
uniform sampler2D tex : source_color, filter_nearest, repeat_disable;
uniform sampler2D tex_far : source_color, filter_linear_mipmap, repeat_disable;
uniform vec3 cloth[16];
varying vec3 col;

vec3 bend(vec3 p, float pivot, float a) {          // about a joint's left-right axis; positive swings a hanging limb forward (-Z)
	p.y -= pivot;
	return vec3(p.x, p.y * cos(a) - p.z * sin(a) + pivot, p.y * sin(a) + p.z * cos(a));
}
void vertex() {
	int code = int(UV2.x + 0.5), bone = code % 16, slot = code / 16;
	float h = UV2.y, ph = INSTANCE_CUSTOM.x, go = INSTANCE_CUSTOM.y, panic = INSTANCE_CUSTOM.z;
	int wear = int(INSTANCE_CUSTOM.w + 0.5);
	vec3 c = COLOR.rgb;
	if (slot == 1) c = cloth[wear / 16];
	if (slot == 2) c = cloth[wear % 16];
	col = pow(c, vec3(2.2));
	float s = (bone == 1 || bone == 3 || bone == 5 || bone == 7) ? 1.0 : -1.0;
	float swing = sin(ph) * s, lift = max(0.0, cos(ph) * s);
	vec3 p = VERTEX, n = NORMAL;
	float upper = 0.0, lower = 0.0;
	if (bone >= 1 && bone <= 4) {
		upper = mix(swing * 0.50 * go, 0.35 + 0.55 * swing, panic);
		lower = mix(-(0.06 + 0.95 * lift) * go, -0.9 - 0.4 * swing, panic);
		if (bone >= 3) { p = bend(p, 0.27 * h, lower); n = bend(n, 0.0, lower); }
		p = bend(p, 0.50 * h, upper); n = bend(n, 0.0, upper);
	} else if (bone >= 5 && bone <= 8 || bone >= 10) {          // 10 and 11: the arm that holds a phone up
		upper = mix(bone >= 10 ? 0.45 : -swing * 0.42 * go, 2.5 + 0.35 * swing, panic);
		lower = mix(bone >= 10 ? 1.55 : 0.18 + 0.22 * go, 0.5 + 0.4 * swing, panic);
		if (bone == 7 || bone == 8 || bone == 11) { p = bend(p, 0.63 * h, lower); n = bend(n, 0.0, lower); }
		p = bend(p, 0.80 * h, upper); n = bend(n, 0.0, upper);
	} else if (bone == 9) {                        // a skirt opens with the stride
		float low = clamp(0.55 - p.y / h, 0.0, 0.5);
		p.z += low * h * 0.32 * sin(ph) * go * clamp(p.x * 6.0, -1.0, 1.0) * -1.0;
		p.z *= 1.0 + low * (1.3 * go + 1.6 * panic);
	}
	p.y += (abs(cos(ph)) - 0.7) * 0.035 * go;
	VERTEX = p;
	NORMAL = normalize(n);
}
void fragment() {
	vec2 px = UV * vec2(textureSize(tex, 0));
	vec4 t = mix(texture(tex, UV), texture(tex_far, UV), smoothstep(0.7, 1.3, max(length(dFdx(px)), length(dFdy(px)))));
	ALBEDO = t.rgb * col;
	EMISSION = ALBEDO * (1.0 - t.a) * 1.15;
}
