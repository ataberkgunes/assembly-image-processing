
#include <stdio.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>

#include "../src/filters.h"

#define BUFFER_SIZE 320
#define OFFSET 3

static unsigned int passed = 0;
static unsigned int failed = 0;

typedef enum
{
    NEGATIVE,
    BRIGHTEN,
    DARKEN
} Operation;

static uint8_t expected_pixel(uint8_t pixel,
                              Operation operation,
                              uint8_t amount)
{
    int value;

    switch (operation)
    {
        case NEGATIVE:
            return (uint8_t)(255 - pixel);

        case BRIGHTEN:
            value = (int)pixel + amount;
            return value > 255 ? 255 : (uint8_t)value;

        case DARKEN:
            value = (int)pixel - amount;
            return value < 0 ? 0 : (uint8_t)value;
    }

    return pixel;
}

static void test_filter(Operation operation,
                        size_t length,
                        uint8_t amount)
{
    uint8_t expected[BUFFER_SIZE];
    uint8_t c_pixels[BUFFER_SIZE];
    uint8_t asm_pixels[BUFFER_SIZE];

    memset(expected, 0xA5, BUFFER_SIZE);
    memset(c_pixels, 0xA5, BUFFER_SIZE);
    memset(asm_pixels, 0xA5, BUFFER_SIZE);

    for (size_t i = 0; i < length; i++)
    {
        uint8_t pixel = (uint8_t)i;

        c_pixels[OFFSET + i] = pixel;
        asm_pixels[OFFSET + i] = pixel;

        expected[OFFSET + i] =
            expected_pixel(pixel, operation, amount);
    }

    switch (operation)
    {
        case NEGATIVE:

            invert_pixels_c(
                c_pixels + OFFSET, length
            );

            invert_pixels_asm(
                asm_pixels + OFFSET, length
            );

            break;

        case BRIGHTEN:

            increase_brightness_c(
                c_pixels + OFFSET, length, amount
            );

            increase_brightness_asm(
                asm_pixels + OFFSET, length, amount
            );

            break;

        case DARKEN:

            decrease_brightness_c(
                c_pixels + OFFSET, length, amount
            );

            decrease_brightness_asm(
                asm_pixels + OFFSET, length, amount
            );

            break;
    }

    int c_correct =
        memcmp(expected, c_pixels, BUFFER_SIZE) == 0;

    int asm_correct =
        memcmp(expected, asm_pixels, BUFFER_SIZE) == 0;

    if (c_correct && asm_correct)
    {
        passed++;
    }
    else
    {
        failed++;

        printf(
            "FAILED: operation=%d, length=%zu, "
            "amount=%u, C=%s, ASM=%s\n",
            operation,
            length,
            (unsigned int)amount,
            c_correct ? "PASS" : "FAIL",
            asm_correct ? "PASS" : "FAIL"
        );
    }
}

int main(void)
{
    size_t lengths[] = {
        0, 1, 5, 15, 16, 17,
        31, 32, 33, 255, 256, 257
    };

    size_t length_count =
        sizeof(lengths) / sizeof(lengths[0]);

    printf("========================================\n");
    printf("IMAGE PROCESSING AUTOMATED TESTS\n");
    printf("========================================\n\n");

    printf("Testing negative filter...\n");

    for (size_t i = 0; i < length_count; i++)
    {
        test_filter(NEGATIVE, lengths[i], 0);
    }

    printf("Testing brightness increase...\n");

    for (size_t i = 0; i < length_count; i++)
    {
        for (int amount = 0; amount <= 255; amount++)
        {
            test_filter(
                BRIGHTEN,
                lengths[i],
                (uint8_t)amount
            );
        }
    }

    printf("Testing brightness decrease...\n");

    for (size_t i = 0; i < length_count; i++)
    {
        for (int amount = 0; amount <= 255; amount++)
        {
            test_filter(
                DARKEN,
                lengths[i],
                (uint8_t)amount
            );
        }
    }

    printf("\n========================================\n");
    printf("TEST SUMMARY\n");
    printf("========================================\n");

    printf("Total tests: %u\n", passed + failed);
    printf("Passed:      %u\n", passed);
    printf("Failed:      %u\n", failed);

    if (failed == 0)
    {
        printf("\nALL TESTS PASSED SUCCESSFULLY.\n");
    }
    else
    {
        printf("\nSOME TESTS FAILED.\n");
    }

    return failed == 0 ? 0 : 1;
}
