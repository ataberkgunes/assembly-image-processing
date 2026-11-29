#include <stdio.h>
#include <stdint.h>

extern void invert_pixels_asm(uint8_t *pixels, size_t length);

int main(void)
{
    uint8_t pixels[] = {0, 50, 100, 200, 255};
    size_t length = sizeof(pixels);

    printf("Original pixels: ");

    for (size_t i = 0; i < length; i++)
    {
        printf("%u ", (unsigned int)pixels[i]);
    }

    invert_pixels_asm(pixels, length);

    printf("\nInverted pixels: ");

    for (size_t i = 0; i < length; i++)
    {
        printf("%u ", (unsigned int)pixels[i]);
    }

    printf("\n");

    return 0;
}