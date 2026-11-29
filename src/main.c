#include <stdio.h>
#include "image.h"

extern void invert_pixels_asm(uint8_t *pixels, size_t length);

int main(int argc, char *argv[])
{
    Image image = {0};

    if (argc != 3)
    {
        printf("Usage: image_processing.exe <input> <output>\n");
        return 1;
    }

    if (!load_image(argv[1], &image))
    {
        printf("Error: Could not load image.\n");
        return 1;
    }

    printf("Image loaded successfully.\n");
    printf("Width: %zu\n", image.width);
    printf("Height: %zu\n", image.height);
    printf("Total pixels: %zu\n", image.width * image.height);

    printf("\nApplying Assembly negative filter...\n");

    invert_pixels_asm(
        image.pixels,
        image.width * image.height
    );

    if (!save_image(argv[2], &image))
    {
        printf("Error: Could not save image.\n");
        free_image(&image);
        return 1;
    }

    printf("Image saved successfully: %s\n", argv[2]);

    free_image(&image);

    return 0;
}