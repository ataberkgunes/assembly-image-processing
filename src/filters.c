#include "filters.h"

void invert_pixels_c(uint8_t *pixels, size_t length)
{
    for (size_t i = 0; i < length; i++)
    {
        pixels[i] = 255 - pixels[i];
    }
}