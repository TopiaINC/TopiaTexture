#version 330
#extension GL_ARB_separate_shader_objects : require

// Clubtopia: a text colour with red 1 to 4 is not a colour but an order to draw something else. Only in the
// pipelines for coloured glyphs on the screen; text in the world and plain letters stay vanilla.
#if !defined(AFFECTED_BY_FOG_AND_LIGHT) && !defined(IS_GRAYSCALE)
#define CLUBTOPIA_MARKERS
#endif

#ifdef AFFECTED_BY_FOG_AND_LIGHT
#include <minecraft:fog.glsl>
#endif

#include <minecraft:dynamictransforms.glsl>
#include <minecraft:oit.glsl>

uniform sampler2D Sampler0;

#ifdef AFFECTED_BY_FOG_AND_LIGHT
layout(location = 0) in float sphericalVertexDistance;
layout(location = 1) in float cylindricalVertexDistance;
#endif

layout(location = 2) in vec4 vertexColor;
layout(location = 3) in vec2 texCoord0;

#ifdef CLUBTOPIA_MARKERS
#include <minecraft:globals.glsl>
// These two need Sampler0 and GameTime, so they come after them.
#include <minecraft:portrait.glsl>
#include <minecraft:celebration.glsl>

layout(location = 4) in float drawMode;
layout(location = 5) in float paramG;
layout(location = 6) in float paramB;

const float MODE_PORTRAIT      = 1.0;
const float MODE_PORTRAIT_GLOW = 2.0;
const float MODE_CONFETTI      = 3.0;
const float MODE_SMALL_HEAD    = 4.0;

vec4 celebrationColor() {
    vec4 shown;
    if (drawMode > MODE_CONFETTI - 0.5) {
        shown = confettiRender(texCoord0, paramB / 255.0, paramG / 255.0);
        if (shown.a < 0.01) discard;
    } else {
        float zoom = max(0.05, paramB / 100.0);
        shown = portraitRender((texCoord0 - 0.5) * zoom + 0.5, 68.0 / 70.0, GameTime);

        // Where the ray misses the model, show the glow instead: behind the figure without a second quad.
        if (shown.a < 0.1) {
            if (drawMode < MODE_PORTRAIT_GLOW - 0.5) discard;
            shown = celebrationGlow(texCoord0, 1.0);
            if (shown.a < 0.01) discard;
        }
    }
    return vec4(shown.rgb, shown.a * vertexColor.a);   // fades with the title
}
#endif

#ifndef OIT_ALPHA_ONLY
layout(location = 0) out vec4 fragColor;
#endif

vec4 calculateFinalColor(vec4 color) {
    #ifdef AFFECTED_BY_FOG_AND_LIGHT
    color = apply_fog(color, sphericalVertexDistance, cylindricalVertexDistance, FogEnvironmentalStart, FogEnvironmentalEnd, FogRenderDistanceStart, FogRenderDistanceEnd, FogColor);
    #endif

    #ifdef OIT_ACCUMULATE
    color = sampleColorForAccumulation(color);
    #endif

    return color;
}

void main() {
    #ifdef CLUBTOPIA_MARKERS
    if (drawMode > MODE_PORTRAIT - 0.5 && drawMode < MODE_SMALL_HEAD - 0.5) {
        fragColor = celebrationColor();
        return;
    }
    #endif

    #ifdef IS_GRAYSCALE
    vec4 texColor = texture(Sampler0, texCoord0).rrrr;
    #else
    vec4 texColor = texture(Sampler0, texCoord0);
    #endif

    vec4 color = texColor * vertexColor * ColorModulator;

    if (color.a < 0.1) {
        discard;
    }

    #ifdef CLUBTOPIA_MARKERS
    if (drawMode > MODE_SMALL_HEAD - 0.5 && paramB > 0.5) {   // away: grey, and dim like the plate behind it
        color.rgb = mix(vec3(dot(color.rgb, vec3(0.299, 0.587, 0.114))), vec3(0.137, 0.153, 0.290), 0.55);
    }
    #endif

    #ifdef OIT_ALPHA_ONLY
    executeAlphaOnlyPhase(gl_FragCoord.z, color.a);
    #else
    fragColor = calculateFinalColor(color);
    #endif
}
