#version 330

// Items drawn with the tint #FDFEFD get full light: no shading by direction, no light map. A pack cannot turn those
// off for an item display. The colour reads the same backwards, so the order of the channels does not matter.
bool is_full_bright(vec4 tint) {
    return all(lessThan(abs(tint.rgb * 255.0 - vec3(253.0, 254.0, 253.0)), vec3(0.4)));
}
