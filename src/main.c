#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "image.h"
#include "filters.h"

int main(int argc, char *argv[])
{
    Image image = {0};
    uint8_t amount = 0;

    if (argc < 3 || argc > 5)
    {
        printf("Usage:\n");
        printf("image_processing.exe <input> <output> negative\n");
        printf("image_processing.exe <input> <output> brighten <amount>\n");
        printf("image_processing.exe <input> <output> darken <amount>\n");

        return 1;
    }

    const char *operation = (argc >= 4)
                            ? argv[3] : "negative";

    if (strcmp(operation, "brighten") == 0 ||
        strcmp(operation, "darken") == 0)
    {
        if (argc != 5)
        {
            printf("Error: Brightness amount is required.\n");
            return 1;
        }

        char *end;
        long value = strtol(argv[4], &end, 10);

        if (end == argv[4] || *end != '\0' ||
            value < 0 || value > 255)
        {
            printf("Error: Amount must be between 0 and 255.\n");
            return 1;
        }

        amount = (uint8_t)value;
    }
    else if (strcmp(operation, "negative") != 0 || argc == 5)
    {
        printf("Error: Invalid operation or arguments.\n");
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
    printf("Operation: %s\n", operation);

    uint8_t *c_pixels = malloc(count);

    if (c_pixels == NULL)
    {
        printf("Error: Memory allocation failed.\n");
        free_image(&image);
        return 1;
    }

    memcpy(c_pixels, image.pixels, count);

    printf("\nProcessing with C and SIMD Assembly...\n");

    if (strcmp(operation, "negative") == 0)
    {
        invert_pixels_c(c_pixels, count);
        invert_pixels_asm(image.pixels, count);
    }
    else if (strcmp(operation, "brighten") == 0)
    {
        increase_brightness_c(c_pixels, count, amount);
        increase_brightness_asm(image.pixels, count, amount);
    }
    else
    {
        decrease_brightness_c(c_pixels, count, amount);
        decrease_brightness_asm(image.pixels, count, amount);
    }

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