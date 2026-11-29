#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <windows.h>

#include "filters.h"

#define WIDTH 4096
#define HEIGHT 4096
#define ITERATIONS 100

typedef void (*Filter)(uint8_t *, size_t, uint8_t);

static double frequency;

static void negative_c(uint8_t *pixels,
                       size_t length, uint8_t amount)
{
    (void)amount;
    invert_pixels_c(pixels, length);
}

static void negative_asm(uint8_t *pixels,
                         size_t length, uint8_t amount)
{
    (void)amount;
    invert_pixels_asm(pixels, length);
}

static double get_time(void)
{
    LARGE_INTEGER counter;

    QueryPerformanceCounter(&counter);

    return (double)counter.QuadPart / frequency;
}

static double measure(Filter filter, uint8_t *pixels,
                      size_t count, uint8_t amount)
{
    double start = get_time();

    filter(pixels, count, amount);

    return get_time() - start;
}

static int benchmark(const char *name,
                     Filter c_filter,
                     Filter asm_filter,
                     const uint8_t *original,
                     uint8_t *c_pixels,
                     uint8_t *asm_pixels,
                     size_t count,
                     uint8_t amount)
{
    double c_total = 0.0;
    double asm_total = 0.0;

    /* First iteration is used for warm-up */
    for (int i = -1; i < ITERATIONS; i++)
    {
        memcpy(c_pixels, original, count);
        memcpy(asm_pixels, original, count);

        double c_time;
        double asm_time;

        /* Alternate execution order */
        if (i % 2 == 0)
        {
            c_time = measure(c_filter, c_pixels,
                             count, amount);

            asm_time = measure(asm_filter, asm_pixels,
                               count, amount);
        }
        else
        {
            asm_time = measure(asm_filter, asm_pixels,
                               count, amount);

            c_time = measure(c_filter, c_pixels,
                             count, amount);
        }

        if (memcmp(c_pixels, asm_pixels, count) != 0)
        {
            printf("%s: Verification FAILED\n", name);
            return 0;
        }

        if (i >= 0)
        {
            c_total += c_time;
            asm_total += asm_time;
        }
    }

    double c_average = c_total * 1000.0 / ITERATIONS;
    double asm_average = asm_total * 1000.0 / ITERATIONS;

    printf("\n----------------------------------------\n");
    printf("Filter: %s\n", name);
    printf("C average time:        %.6f ms\n", c_average);
    printf("Assembly average time: %.6f ms\n", asm_average);

    if (asm_average > 0.0)
        printf("Speedup (C/ASM):       %.2fx\n",
               c_average / asm_average);

    printf("Verification: PASSED\n");

    return 1;
}

int main(void)
{
    LARGE_INTEGER timer_frequency;

    if (!QueryPerformanceFrequency(&timer_frequency))
    {
        printf("Error: Performance timer unavailable.\n");
        return 1;
    }

    frequency = (double)timer_frequency.QuadPart;

    size_t count = (size_t)WIDTH * HEIGHT;

    uint8_t *original = malloc(count);
    uint8_t *c_pixels = malloc(count);
    uint8_t *asm_pixels = malloc(count);

    if (!original || !c_pixels || !asm_pixels)
    {
        printf("Error: Memory allocation failed.\n");

        free(original);
        free(c_pixels);
        free(asm_pixels);

        return 1;
    }

    /* Generate reproducible test pixels */
    uint32_t seed = 12345;

    for (size_t i = 0; i < count; i++)
    {
        seed = seed * 1664525u + 1013904223u;
        original[i] = (uint8_t)(seed >> 24);
    }

    printf("========================================\n");
    printf("IMAGE PROCESSING PERFORMANCE BENCHMARK\n");
    printf("========================================\n");
    printf("Image size: %d x %d\n", WIDTH, HEIGHT);
    printf("Total pixels: %zu\n", count);
    printf("Iterations: %d\n", ITERATIONS);
    printf("Optimization: GCC -O2 / SSE2 Assembly\n");

    int success = 1;

    success &= benchmark(
        "Negative Filter",
        negative_c,
        negative_asm,
        original,
        c_pixels,
        asm_pixels,
        count,
        0
    );

    success &= benchmark(
        "Increase Brightness",
        increase_brightness_c,
        increase_brightness_asm,
        original,
        c_pixels,
        asm_pixels,
        count,
        50
    );

    success &= benchmark(
        "Decrease Brightness",
        decrease_brightness_c,
        decrease_brightness_asm,
        original,
        c_pixels,
        asm_pixels,
        count,
        50
    );

    printf("\n========================================\n");
    printf("Benchmark %s.\n",
           success ? "completed successfully" : "failed");

    free(original);
    free(c_pixels);
    free(asm_pixels);

    return success ? 0 : 1;
}