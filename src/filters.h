#ifndef FILTERS_H
#define FILTERS_H

#include <stdint.h>
#include <stddef.h>

void invert_pixels_c(uint8_t *pixels, size_t length);

void invert_pixels_asm(uint8_t *pixels, size_t length);

#endif