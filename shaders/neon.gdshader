shader_type spatial;
// The lights on a car. The sheet of neon underneath goes dark before it is too thin on the screen to fill a row of pixels: thinner than that, it blinks.
#define NEON
instance uniform float beat = 0.0;       // every car at its own point of the drift
#include "psx.gdshaderinc"
