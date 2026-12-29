shader_type spatial;
// A car in one piece: paint, glass, steel and neon. See scripts/weld.gd.
#define WELDED
#define SHINY
#define NEON
#define CAR
instance uniform float beat = 0.0;       // see neon.gdshader
instance uniform vec4 paint = vec4(1.0);       // its color, and which layer the advert on its side is
#include "psx.gdshaderinc"
