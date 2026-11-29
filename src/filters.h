#ifndef FILTERS_H
#define FILTERS_H

#include <stdint.h>
#include <stddef.h>

/* C implementations */

void invert_pixels_c(uint8_t *pixels, size_t length);

void increase_brightness_c(uint8_t *pixels, size_t length,
                           uint8_t amount);

void decrease_brightness_c(uint8_t *pixels, size_t length,
                           uint8_t amount);

/* Assembly implementations */

void invert_pixels_asm(uint8_t *pixels, size_t length);

void increase_brightness_asm(uint8_t *pixels, size_t length,
                             uint8_t amount);

void decrease_brightness_asm(uint8_t *pixels, size_t length,
                             uint8_t amount);

#endif