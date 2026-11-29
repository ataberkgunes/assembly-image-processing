import sys
from PIL import Image


def convert_image(input_path, output_path):
    with Image.open(input_path) as image:
        grayscale = image.convert("L")
        grayscale.save(output_path)

    print(f"Image converted: {output_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python convert_image.py <input> <output>")
        sys.exit(1)

    convert_image(sys.argv[1], sys.argv[2])