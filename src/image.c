#include "image.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <errno.h>

static int read_token(FILE *file, char *token, size_t capacity)
{
    int c;
    size_t length = 0;

    do
    {
        c = fgetc(file);

        if (c == '#')
        {
            while (c != '\n' && c != EOF)
                c = fgetc(file);
        }

    } while (c != EOF && isspace(c));

    while (c != EOF && !isspace(c))
    {
        if (length + 1 >= capacity)
            return 0;

        token[length++] = (char)c;
        c = fgetc(file);
    }

    token[length] = '\0';

    return length > 0 && c != EOF;
}

static int parse_size(const char *token, size_t *value)
{
    char *end;
    errno = 0;

    if (!isdigit((unsigned char)token[0]))
        return 0;

    unsigned long long number = strtoull(token, &end, 10);

    if (errno || *end != '\0' || number == 0 ||
        number > SIZE_MAX)
        return 0;

    *value = (size_t)number;

    return 1;
}

int load_image(const char *filename, Image *image)
{
    FILE *file = fopen(filename, "rb");
    char token[64];

    if (file == NULL)
        return 0;

    if (!read_token(file, token, sizeof(token)) ||
        strcmp(token, "P5") != 0)
        goto error;

    if (!read_token(file, token, sizeof(token)) ||
        !parse_size(token, &image->width))
        goto error;

    if (!read_token(file, token, sizeof(token)) ||
        !parse_size(token, &image->height))
        goto error;

    if (!read_token(file, token, sizeof(token)) ||
        strcmp(token, "255") != 0)
        goto error;

    if (image->width > SIZE_MAX / image->height)
        goto error;

    size_t count = image->width * image->height;

    image->pixels = malloc(count);

    if (image->pixels == NULL)
        goto error;

    if (fread(image->pixels, 1, count, file) != count)
        goto error;

    fclose(file);

    return 1;

error:
    fclose(file);
    free_image(image);

    return 0;
}

int save_image(const char *filename, const Image *image)
{
    FILE *file = fopen(filename, "wb");

    if (file == NULL)
        return 0;

    size_t count = image->width * image->height;

    int success =
        fprintf(file, "P5\n%zu %zu\n255\n",
                image->width, image->height) > 0;

    if (success)
        success = fwrite(image->pixels, 1, count, file) == count;

    if (fclose(file) != 0)
        success = 0;

    return success;
}

void free_image(Image *image)
{
    free(image->pixels);

    image->pixels = NULL;
    image->width = 0;
    image->height = 0;
}