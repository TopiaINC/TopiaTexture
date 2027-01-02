#version 330
#extension GL_ARB_separate_shader_objects : require

// Clubtopia: a text colour with red 1 to 4 is not a colour but an order to draw something else. Only in the
// pipelines for coloured glyphs on the screen; text in the world and plain letters stay vanilla.
#if !defined(AFFECTED_BY_FOG_AND_LIGHT) && !defined(IS_GRAYSCALE)
#define CLUBTOPIA_MARKERS
#endif

#ifdef AFFECTED_BY_FOG_AND_LIGHT
#include <minecraft:fog.glsl>
#include <minecraft:sample_lightmap.glsl>
#endif

#include <minecraft:dynamictransforms.glsl>
#include <minecraft:projection.glsl>

layout(location = 0) in vec3 Position;
layout(location = 1) in vec4 Color;
layout(location = 2) in vec2 UV0;
#ifdef AFFECTED_BY_FOG_AND_LIGHT
layout(location = 3) in ivec2 UV2;
#endif

#ifdef AFFECTED_BY_FOG_AND_LIGHT
uniform sampler2D Sampler2;
layout(location = 0) out float sphericalVertexDistance;
layout(location = 1) out float cylindricalVertexDistance;
#endif

layout(location = 2) out vec4 vertexColor;
layout(location = 3) out vec2 texCoord0;

#ifdef CLUBTOPIA_MARKERS
layout(location = 4) out float drawMode;
layout(location = 5) out float paramG;
layout(location = 6) out float paramB;

//   R = 1   player portrait
//   R = 2   player portrait with the glow behind it
//   R = 3   full-screen confetti
//   R = 4   an ordinary small head, G units (up to 16) further down; B = 1 makes it grey
//
//   G       portraits: quad size in GUI units, 1-255
//           confetti: piece size
//   B       portraits: framing, 100 head and torso, 200 down to the feet
//           confetti: density

// The arrival curve, as multiples of the portrait's normal size: grow, overshoot once, settle. It ends before the
// fade does (POP_SPAN), so on the way out the figure keeps its size until it is nearly invisible.
const float POP_START = 0.45;   // size on the first visible frame
const float POP_BACK  = 2.6;    // overshoot strength; 0 removes it entirely
const float POP_SPAN  = 0.85;   // fraction of the fade the curve occupies

float portraitPop(float fade) {
    float t = clamp(fade / POP_SPAN, 0.0, 1.0);
    float u = t - 1.0;
    float eased = 1.0 + (POP_BACK + 1.0) * u * u * u + POP_BACK * u * u;
    return mix(POP_START, 1.0, eased);
}

// Colour channels arrive as bytes over 255.
float channel(float c) {
    return floor(c * 255.0 + 0.5);
}

void applyMarker() {
    vec3 pos = Position;
    drawMode = 0.0;
    paramG = 0.0;
    paramB = 0.0;

    float mode = channel(Color.r);

    if (mode >= 1.0 && mode <= 3.0) {
        vec2 corner;   // 0..1 over the quad, so that the fragment shader can use it as a viewport
        float expand;
        if (mode == 3.0) {
            // 2.0 clip units are the whole screen, and the diagonal says how much clip one GUI unit is.
            mat4 mvp = ProjMat * ModelViewMat;
            vec2 clipPerUnit = vec2(mvp[0][0], mvp[1][1]);
            vec2 units = 2.0 / max(vec2(1.0e-6), abs(clipPerUnit));
            expand = max(units.x, units.y);

            // All drawing on the screen shares one vertex buffer, so a quad need not start at a multiple of 4 and
            // this may name the corners one or more further on. Harmless as long as the place of a corner comes from
            // its name alone, so the quad lies around the middle of the screen and not around its glyph.
            int index = gl_VertexIndex % 4;
            corner = vec2(index >= 2 ? 1.0 : 0.0, index == 1 || index == 2 ? 1.0 : 0.0);
            pos.xy = -mvp[3].xy / clipPerUnit;
        } else {
            // The alpha carries the fade of the title, the only clock there is.
            expand = max(1.0, channel(Color.g)) * portraitPop(clamp(Color.a, 0.0, 1.0));

            // Not from gl_VertexIndex, see above: it would bend the portrait. The game draws a head from pixels
            // 8-16 and 40-48 of a skin, both from 1/4 to 1/2 once doubled and cut off.
            corner = step(0.375, fract(UV0 * 2.0));
        }
        pos.xy += (corner * 2.0 - 1.0) * expand;
        texCoord0 = corner;
        vertexColor.rgb = vec3(1.0);
        drawMode = mode;
        paramG = channel(Color.g);
        paramB = channel(Color.b);
    } else if (mode == 4.0 && channel(Color.g) <= 16.0 && channel(Color.b) <= 1.0) {
        // The game puts a head 1 unit over the letters of its line; a plate around it needs it lower
        pos.y += channel(Color.g);
        vertexColor.rgb = vec3(1.0);
        drawMode = mode;
        paramB = channel(Color.b);
    }

    gl_Position = ProjMat * ModelViewMat * vec4(pos, 1.0);
}
#endif

void main() {
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);

#ifdef AFFECTED_BY_FOG_AND_LIGHT
    sphericalVertexDistance = fog_spherical_distance(Position);
    cylindricalVertexDistance = fog_cylindrical_distance(Position);
    vertexColor = Color * sample_lightmap(Sampler2, UV2);
#else
    vertexColor = Color;
#endif
    texCoord0 = UV0;

#ifdef CLUBTOPIA_MARKERS
    applyMarker();
#endif
}
