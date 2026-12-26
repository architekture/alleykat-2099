// PS1 look: chunky texels, partially affine UVs, per-vertex light.
// No vertex snapping: it moves surfaces that sit close together by different amounts, and they flicker.
// Texture alpha is an emission mask (1 = unlit) unless `cutout` is on.
render_mode vertex_lighting, specular_disabled, cull_back;
uniform sampler2D tex : source_color, filter_nearest, repeat_enable;                             // up close
uniform sampler2D tex_far : source_color, filter_linear_mipmap_anisotropic, repeat_enable;       // same picture, once texels are smaller than pixels
uniform vec4 tint : source_color = vec4(1.0);
uniform bool cutout = false;
uniform float affine = 0.22;
uniform float glow = 1.15;
uniform float pull = 0.0;        // decals: move this fraction toward the camera. Same place on screen, but wins the depth test
uniform vec2 scroll = vec2(0.0);
#ifdef DYED
uniform sampler2D mask : filter_nearest, repeat_enable;       // red: how much of it is hair, green: neither hair nor skin (eyes), blue: light and dark in the hair
uniform vec4 dye : source_color = vec4(1.0);
#endif
varying vec3 warped;

void vertex() {
	vec4 view = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	view.xyz *= 1.0 - pull;
	POSITION = PROJECTION_MATRIX * view;
	UV += scroll * TIME;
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
	vec3 c = t.rgb * tint.rgb * COLOR.rgb;
#endif
	if (cutout) { if (t.a < 0.45) discard; }
	else { EMISSION = c * (1.0 - t.a) * glow; }
	ALBEDO = c;
}
