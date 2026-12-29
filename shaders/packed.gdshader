shader_type spatial;
// Everything psx.gdshader and dirty.gdshader do, for many textures at once: what used to be set per material is looked up by the number in CUSTOM0. See scripts/pack.gd.
#define GRIME
#define PACKED
#define TABLE 768
#include "psx.gdshaderinc"
