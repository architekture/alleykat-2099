// PS1 look: chunky texels, partially affine UVs, per-vertex light.
// No vertex snapping: it moves surfaces that sit close together by different amounts, and they flicker.
// Texture alpha is an emission mask (1 = unlit) unless `cutout` is on.
render_mode vertex_lighting, specular_disabled, cull_back;
#ifdef PACKED
uniform sampler2DArray tex : source_color, filter_nearest, repeat_enable;
uniform sampler2DArray tex_far : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 looks[TABLE];       // three to a look: [layer, how much of it one tile is, pull], [tint], [1 cutout + 2 painted + 4 plain, dirty]
varying flat vec3 which;         // layer, those flags, dirty
varying flat vec3 tint_;
#define AT(uv) vec3(uv, which.x)
#define TINT tint_
#define PULL looks[int(CUSTOM0.x) * 3].w
#define CUT (mod(which.y, 2.0) > 0.5)
#define PAINTED (mod(which.y, 4.0) > 1.5)
#define PLAIN (which.y > 3.5)
#define DIRTY which.z
#elif defined(WELDED)
// CUSTOM0: [bone, layer, what it is, pull], CUSTOM1: [tint, layer of the mask], CUSTOM2: the hair color, or [polish, film, brushed, flake], or how often the picture fits in its layer. See scripts/weld.gd
uniform sampler2DArray tex : source_color, filter_nearest, repeat_enable;
uniform sampler2DArray tex_far : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying flat vec4 which;         // layer, what it is, layer of the mask
varying flat vec3 tint_;
varying flat vec4 extra;
#define IS(bit) (mod(which.y, bit * 2.0) > bit - 0.5)
#define AT(uv) vec3(uv, which.x)
#define TINT tint_
#define PULL CUSTOM0.w
#define CUT IS(1.0)
#define PAINTED IS(2.0)
#define IS_DYED IS(4.0)
#define IS_SHINY IS(8.0)
#define IS_NEON IS(16.0)
#define MASK(uv) texture(tex, vec3(uv, which.z))
#define DYE extra
#define POLISH extra.x
#define FILM extra.y
#define BRUSHED extra.z
#define FLAKE extra.w
#define SHEET (UV * extra.xy)
#else
#define AT(uv) uv
#define TINT tint.rgb
#define PULL pull
#define CUT cutout
#define PAINTED painted
#define PLAIN plain
#define DIRTY dirty
#define IS_DYED true
#define IS_SHINY true
#define IS_NEON true
#define MASK(uv) texture(mask, uv)
#define DYE dye
#define POLISH polish
#define FILM film
#define BRUSHED brushed
#define FLAKE flake
#define SHEET UV
uniform sampler2D tex : source_color, filter_nearest, repeat_enable;                             // up close
uniform sampler2D tex_far : source_color, filter_linear_mipmap_anisotropic, repeat_enable;       // same picture, once texels are smaller than pixels
#endif
uniform vec4 tint : source_color = vec4(1.0);
uniform bool cutout = false;
uniform bool painted = false;    // alpha is how much of a texel takes the tint instead: car paint does, the rust on it does not
uniform float affine = 0.22;
uniform float glow = 1.15;
uniform float pull = 0.0;        // decals: move this fraction toward the camera. Same place on screen, but wins the depth test
uniform vec2 scroll = vec2(0.0);
#ifdef GRIME
uniform sampler2D grimemap : filter_linear_mipmap, repeat_enable;       // white: filthy. A tile is 32 m across the world, so no two floors of a wall are dirty in the same place
uniform float dirty = 1.0;       // how much of it this material takes
uniform bool plain = false;      // one flat color all over: it shows every streak, big and small
global uniform float grime;      // the city's own share: how much darker it is on average
varying vec2 place;
#endif
#if defined(DYED) && !defined(WELDED)
uniform sampler2D mask : filter_nearest, repeat_enable;       // red: how much of it is hair, green: neither hair nor skin (eyes), blue: light and dark in the hair
uniform vec4 dye : source_color = vec4(1.0);
#endif
#if defined(SHINY) && !defined(WELDED)
uniform float polish = 1.0;      // 1 a mirror, 0 plain paint
uniform float film = 0.0;        // a clear coat like oil on water: its color depends on where you stand, and it covers most at a slant
uniform float brushed = 0.0;     // 1: raw steel, the light smears out over it
uniform float flake = 0.0;       // glitter in the paint, a flake every 8 mm, each lit from its own angle
#endif
#ifdef SHINY
varying vec3 spot;
#endif
#ifdef NEON
varying float lying;
#endif
#ifdef BONES
uniform vec4 bones[BONES];       // three to a bone, [axis, one number of where it is] each: all of them as they were a step ago, then all of them now
global uniform float between;    // how far this picture is from one step to the next

vec3 between_axes(vec3 a, vec3 b) {      // turns at the same length, where a straight line would cut the corner
	vec3 c = mix(a, b, between);
	return c * mix(length(a), length(b), between) / max(length(c), 1e-6);
}
#endif
varying vec3 warped;

void vertex() {
#ifdef SHINY
	spot = VERTEX;
#endif
#ifdef NEON
	lying = step(0.9, abs(NORMAL.y));
#endif
#ifdef WELDED
	which = vec4(CUSTOM0.yz, CUSTOM1.w, 0.0);
	tint_ = CUSTOM1.rgb;
	extra = CUSTOM2;
#endif
#ifdef CAR
	if (IS(64.0)) tint_ *= paint.rgb;
	if (IS(32.0)) which.x = paint.a;
#endif
#ifdef BONES
	int bone = int(CUSTOM0.x) * 3, now = bone + BONES / 2;
	vec4 a0 = bones[bone], a1 = bones[bone + 1], a2 = bones[bone + 2], b0 = bones[now], b1 = bones[now + 1], b2 = bones[now + 2];
	mat3 turned = mat3(between_axes(a0.xyz, b0.xyz), between_axes(a1.xyz, b1.xyz), between_axes(a2.xyz, b2.xyz));
	VERTEX = turned * VERTEX + mix(vec3(a0.w, a1.w, a2.w), vec3(b0.w, b1.w, b2.w), between);
	NORMAL = normalize(turned * NORMAL);
#endif
	vec4 view = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	view.xyz *= 1.0 - PULL;
	POSITION = PROJECTION_MATRIX * view;
	UV += scroll * TIME;
#ifdef PACKED
	int look = int(CUSTOM0.x) * 3;
	UV *= looks[look].yz;
	which = vec3(looks[look].x, looks[look + 2].xy);
	tint_ = looks[look + 1].rgb;
#endif
#ifdef GRIME
	vec3 at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz, facing = abs(normalize(mat3(MODEL_MATRIX) * NORMAL));
	place = (facing.y > 0.7 ? at.xz : vec2(facing.x > facing.z ? at.z + 11.0 : at.x, -at.y)) / 32.0;
#endif
	float w = max(-view.z, 0.05);
	warped = vec3(UV * w, w);
}
void fragment() {
	vec2 uv = mix(UV, warped.xy / warped.z, affine);
	vec2 px = UV * vec2(textureSize(tex, 0).xy);
	float texels = max(length(dFdx(px)), length(dFdy(px)));      // per screen pixel
	vec4 t = mix(texture(tex, AT(uv)), texture(tex_far, AT(uv)), smoothstep(0.7, 1.3, texels));
	vec3 c = t.rgb * mix(vec3(1.0), TINT, PAINTED ? t.a : 1.0) * COLOR.rgb;
	if (PAINTED) t.a = 1.0;
#ifdef DYED
	vec3 m = MASK(uv).rgb;
	if (IS_DYED) c = mix(t.rgb * mix(TINT, vec3(1.0), m.g), DYE.rgb * m.b * 1.25, m.r) * COLOR.rgb;
#endif
#ifdef GRIME
	float soot = texture(grimemap, place).r;
	if (PLAIN) soot = max(soot + texture(grimemap, place * 3.0 + 0.37).r - 0.55, 0.0);
	c *= mix(vec3(1.0), vec3(1.0, 0.97, 0.90) - 2.0 * grime * soot, DIRTY * (CUT ? 1.0 : t.a));      // light stays clean
#endif
#ifdef SHINY
	float dots = length(fwidth(spot)) * 125.0;
	if (IS_SHINY) {
		vec3 up = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz), sun = normalize((VIEW_MATRIX * vec4(-0.55, 0.62, 0.56, 0.0)).xyz);
		vec3 n = normalize(normalize(NORMAL) + FILM * 0.12 * sin(spot.yzx * 19.0 + spot.zxy * 11.0));      // clear coat is never quite flat: something for the light to slide over
		vec3 r = reflect(-VIEW, n);
		float high = dot(r, up);
		float sky = mix(0.48, 1.25, smoothstep(-0.22, 0.10, high)) * mix(1.0, 0.62, smoothstep(0.25, 0.95, high));      // dark street, bright horizon, duller overhead
		float spark = max(pow(max(dot(r, sun), 0.0), mix(36.0, 5.0, BRUSHED)), 0.7 * pow(max(dot(r, normalize(-sun + up * 1.4)), 0.0), mix(20.0, 4.0, BRUSHED))) * mix(1.0, 0.42, BRUSHED);      // the sun, and whatever is lit up across the road
		float slant = 1.0 - abs(dot(n, VIEW));
		vec3 oil = 0.5 + 0.5 * cos(TAU * (slant * 1.3 + high * 0.35 + (spot.y - spot.z) * 0.9 + vec3(0.0, 0.33, 0.67)));
		float light = dot(c, vec3(0.333));      // over dark paint it glows, over white it only tints
		c = mix(c, c * mix(0.45, 0.74, light) + oil * mix(0.6, 0.36, light), FILM * mix(0.36, 1.0, smoothstep(0.0, 0.7, slant)));
		float lit = fract(fract(sin(dot(floor(spot * 125.0), vec3(12.9898, 78.233, 37.719))) * 43758.5453) + slant * 5.0 + high * 3.0);
		vec3 glint = mix(oil, vec3(1.0), 0.5) * FLAKE * smoothstep(0.91, 1.0, lit) * (1.0 - smoothstep(1.2, 2.6, dots));
		if (FLAKE * BRUSHED > 0.0) {      // metallic paint: flakes too fine to see one by one, so the light spreads out along the tube, with a little grain in it up close
			float grain = fract(sin(dot(floor(spot * 210.0), vec3(12.9898, 78.233, 37.719))) * 43758.5453);      // stays put: it moves with the bike and never blinks
			grain = mix(grain, 0.5, smoothstep(0.5, 1.6, dots));
			float wide = 0.95 * pow(max(dot(r, sun), 0.0), 3.5) + 0.6 * pow(max(dot(r, normalize(-sun + up * 1.4)), 0.0), 3.0) + 0.13 * (1.0 - slant);
			glint = vec3(0.62, 0.62, 0.76) * FLAKE * wide * (0.35 + 0.3 * grain) + mix(glint, vec3(dot(glint, vec3(0.333))), 0.5) * (0.6 + 0.8 * wide) * 1.15;      // and a few big flakes that do catch the light
		}
		c *= mix(1.0, sky, POLISH);
		EMISSION = (c * 0.35 + mix(c, vec3(1.0), 0.65) * spark * 1.1) * POLISH + glint;
	}
#endif
#ifdef NEON
	vec2 part = max(abs(dFdx(SHEET)), abs(dFdy(SHEET)));          // how much of the sheet one pixel covers
	if (IS_NEON) {
		c *= 1.0 - lying * smoothstep(0.3, 0.7, max(part.x, part.y));
		float drift = TIME / 16.0 + beat - SHEET.y * 0.18;         // the sheet under the car wanders to the colors next to its own and back, nose first
		float turn = lying * (0.34 * sin(TAU * drift) + 0.14 * sin(TAU * drift * 0.41));
		vec3 grey = vec3(0.57735);
		c = max(c * cos(turn) + cross(grey, c) * sin(turn) + grey * dot(grey, c) * (1.0 - cos(turn)), 0.0) * (1.0 - lying * 0.14 * (0.5 + 0.5 * sin(TAU * drift * 1.7)));
	}
#endif
	if (CUT) { if (t.a < 0.45) discard; }
	else { EMISSION += c * (1.0 - t.a) * glow; }
	ALBEDO = c;
}
