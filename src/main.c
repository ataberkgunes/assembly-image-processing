#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "image.h"
#include "filters.h"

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

    size_t count = image.width * image.height;

    printf("Image loaded successfully.\n");
    printf("Width: %zu\n", image.width);
    printf("Height: %zu\n", image.height);
    printf("Total pixels: %zu\n", count);

    uint8_t *c_pixels = malloc(count);

    if (c_pixels == NULL)
    {
        printf("Error: Memory allocation failed.\n");
        free_image(&image);
        return 1;
    }

    memcpy(c_pixels, image.pixels, count);

    printf("\nApplying C negative filter...\n");

    invert_pixels_c(c_pixels, count);

    printf("Applying SIMD Assembly negative filter...\n");

    invert_pixels_asm(image.pixels, count);

    if (memcmp(c_pixels, image.pixels, count) != 0)
    {
        printf("Verification: FAILED\n");

        free(c_pixels);
        free_image(&image);

        return 1;
    }

    printf("Verification: PASSED\n");
    printf("C and Assembly results are identical.\n");

    if (!save_image(argv[2], &image))
    {
        printf("Error: Could not save image.\n");

        free(c_pixels);
        free_image(&image);

        return 1;
    }

    printf("Image saved successfully: %s\n", argv[2]);

    free(c_pixels);
    free_image(&image);

    return 0;
}