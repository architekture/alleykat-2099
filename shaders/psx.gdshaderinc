// PS1 look: chunky texels, partially affine UVs, per-vertex light.
// No vertex snapping: it moves surfaces that sit close together by different amounts, and they flicker.
// Texture alpha is an emission mask (1 = unlit) unless `cutout` is on.
render_mode vertex_lighting, specular_disabled, cull_back;
uniform sampler2D tex : source_color, filter_nearest, repeat_enable;                             // up close
uniform sampler2D tex_far : source_color, filter_linear_mipmap_anisotropic, repeat_enable;       // same picture, once texels are smaller than pixels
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
#ifdef DYED
uniform sampler2D mask : filter_nearest, repeat_enable;       // red: how much of it is hair, green: neither hair nor skin (eyes), blue: light and dark in the hair
uniform vec4 dye : source_color = vec4(1.0);
#endif
#ifdef SHINY
uniform float polish = 1.0;      // 1 a mirror, 0 plain paint
uniform float film = 0.0;        // a clear coat like oil on water: its color depends on where you stand, and it covers most at a slant
uniform float brushed = 0.0;     // 1: raw steel, the light smears out over it
uniform float flake = 0.0;       // glitter in the paint, a flake every 8 mm, each lit from its own angle
varying vec3 spot;
#endif
#ifdef NEON
varying float lying;
#endif
varying vec3 warped;

void vertex() {
	vec4 view = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	view.xyz *= 1.0 - pull;
	POSITION = PROJECTION_MATRIX * view;
	UV += scroll * TIME;
#ifdef SHINY
	spot = VERTEX;
#endif
#ifdef NEON
	lying = step(0.9, abs(NORMAL.y));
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
	vec2 px = UV * vec2(textureSize(tex, 0));
	float texels = max(length(dFdx(px)), length(dFdy(px)));      // per screen pixel
	vec4 t = mix(texture(tex, uv), texture(tex_far, uv), smoothstep(0.7, 1.3, texels));
#ifdef DYED
	vec3 m = texture(mask, uv).rgb;
	vec3 c = mix(t.rgb * mix(tint.rgb, vec3(1.0), m.g), dye.rgb * m.b * 1.25, m.r) * COLOR.rgb;
#else
	vec3 c = t.rgb * mix(vec3(1.0), tint.rgb, painted ? t.a : 1.0) * COLOR.rgb;
	if (painted) t.a = 1.0;
#endif
#ifdef GRIME
	float soot = texture(grimemap, place).r;
	if (plain) soot = max(soot + texture(grimemap, place * 3.0 + 0.37).r - 0.55, 0.0);
	c *= mix(vec3(1.0), vec3(1.0, 0.97, 0.90) - 2.0 * grime * soot, dirty * (cutout ? 1.0 : t.a));      // light stays clean
#endif
#ifdef SHINY
	vec3 up = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz), sun = normalize((VIEW_MATRIX * vec4(-0.55, 0.62, 0.56, 0.0)).xyz);
	vec3 n = normalize(normalize(NORMAL) + film * 0.12 * sin(spot.yzx * 19.0 + spot.zxy * 11.0));      // clear coat is never quite flat: something for the light to slide over
	vec3 r = reflect(-VIEW, n);
	float high = dot(r, up);
	float sky = mix(0.48, 1.25, smoothstep(-0.22, 0.10, high)) * mix(1.0, 0.62, smoothstep(0.25, 0.95, high));      // dark street, bright horizon, duller overhead
	float spark = max(pow(max(dot(r, sun), 0.0), mix(36.0, 5.0, brushed)), 0.7 * pow(max(dot(r, normalize(-sun + up * 1.4)), 0.0), mix(20.0, 4.0, brushed))) * mix(1.0, 0.42, brushed);      // the sun, and whatever is lit up across the road
	float slant = 1.0 - abs(dot(n, VIEW));
	vec3 oil = 0.5 + 0.5 * cos(TAU * (slant * 1.3 + high * 0.35 + (spot.y - spot.z) * 0.9 + vec3(0.0, 0.33, 0.67)));
	float light = dot(c, vec3(0.333));      // over dark paint it glows, over white it only tints
	c = mix(c, c * mix(0.45, 0.74, light) + oil * mix(0.6, 0.36, light), film * mix(0.36, 1.0, smoothstep(0.0, 0.7, slant)));
	float lit = fract(fract(sin(dot(floor(spot * 125.0), vec3(12.9898, 78.233, 37.719))) * 43758.5453) + slant * 5.0 + high * 3.0);
	vec3 glint = mix(oil, vec3(1.0), 0.5) * flake * smoothstep(0.91, 1.0, lit) * (1.0 - smoothstep(1.2, 2.6, length(fwidth(spot)) * 125.0));
	c *= mix(1.0, sky, polish);
	EMISSION = (c * 0.35 + mix(c, vec3(1.0), 0.65) * spark * 1.1) * polish + glint;
#endif
#ifdef NEON
	vec2 part = max(abs(dFdx(UV)), abs(dFdy(UV)));          // how much of the sheet one pixel covers
	c *= 1.0 - lying * smoothstep(0.3, 0.7, max(part.x, part.y));
	float drift = TIME / 16.0 + beat - UV.y * 0.18;         // the sheet under the car wanders to the colors next to its own and back, nose first
	float turn = lying * (0.34 * sin(TAU * drift) + 0.14 * sin(TAU * drift * 0.41));
	vec3 grey = vec3(0.57735);
	c = max(c * cos(turn) + cross(grey, c) * sin(turn) + grey * dot(grey, c) * (1.0 - cos(turn)), 0.0) * (1.0 - lying * 0.14 * (0.5 + 0.5 * sin(TAU * drift * 1.7)));
#endif
	if (cutout) { if (t.a < 0.45) discard; }
	else { EMISSION += c * (1.0 - t.a) * glow; }
	ALBEDO = c;
}
