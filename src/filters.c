#include "filters.h"

void invert_pixels_c(uint8_t *pixels, size_t length)
{
    for (size_t i = 0; i < length; i++)
    {
        pixels[i] = 255 - pixels[i];
    }
}

void increase_brightness_c(uint8_t *pixels, size_t length,
                           uint8_t amount)
{
    for (size_t i = 0; i < length; i++)
    {
        int value = pixels[i] + amount;

        pixels[i] = (value > 255) ? 255 : value;
    }
}

void decrease_brightness_c(uint8_t *pixels, size_t length,
                           uint8_t amount)
{
    for (size_t i = 0; i < length; i++)
    {
        int value = pixels[i] - amount;

        pixels[i] = (value < 0) ? 0 : value;
    }
}