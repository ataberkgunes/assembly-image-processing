#ifndef IMAGE_H
#define IMAGE_H

#include <stdint.h>
#include <stddef.h>

typedef struct
{
    size_t width;
    size_t height;
    uint8_t *pixels;
} Image;

int load_image(const char *filename, Image *image);
int save_image(const char *filename, const Image *image);
void free_image(Image *image);

#endif