# Assembly Image Processing

A hybrid image processing application developed using C
and x86-64 Assembly, featuring SSE2 SIMD optimization,
performance benchmarking, automated testing, and a
graphical user interface.


GitHub language statistics are configured to represent the native C/Assembly core; the Python/Tkinter GUI and image conversion utility are excluded from that statistic but remain part of the project.

## Application Screenshot

![Assembly image processing application comparing the original and negative-filtered grayscale image](docs/screenshot.png)

The screenshot shows a verified negative filter applied to a synthetic grayscale demo image. It was captured in Linux using a temporary Microsoft x64 ABI compatibility build; the original application remains Windows-targeted.

## Project Overview

This project demonstrates the integration of a high-level
programming language with low-level Assembly programming
to improve the execution efficiency of image processing
operations.

The core image processing algorithms are implemented in
both C and x86-64 Assembly. Their outputs are compared
to verify correctness, and their execution times are
measured to evaluate performance.

## Features

- Negative image filter
- Brightness increase
- Brightness decrease
- Adjustable brightness amount (0-255)
- SSE2 SIMD optimization
- Pixel-by-pixel result verification
- Graphical user interface
- Side-by-side image comparison
- Image saving
- Performance benchmarking
- Graphical performance comparison
- Automated correctness testing
- Windows build and execution scripts

## Technologies

| Technology | Purpose |
| --- | --- |
| C | Core application and reference algorithms |
| x86-64 Assembly | Optimized image processing |
| SSE2 SIMD | Parallel pixel processing |
| NASM | Assembly compilation |
| GCC | C compilation and linking |
| Python | Graphical user interface |
| Tkinter | Desktop application interface |
| Pillow | Image conversion and visualization |
| MSYS2 UCRT64 | Windows development environment |
| Git and GitHub | Version control |

## System Architecture

The application consists of three main layers:

1. Python graphical user interface
2. C application and reference implementations
3. x86-64 Assembly optimization modules

Python handles user interaction, image format conversion,
and visualization. The actual filter operations are
performed by the C and Assembly implementations.

The results of both implementations are compared before
the processed image is saved.

## Architecture

```mermaid
flowchart LR
    GUI[Python / Tkinter] --> PGM[Grayscale PGM input]
    PGM --> Core[C command-line application]
    Core --> Ref[C reference filters]
    Core --> SIMD[x86-64 SSE2 assembly filters]
    Ref --> Verify[Pixel-by-pixel verification]
    SIMD --> Verify
    Verify --> Output[Verified image]
    Output --> GUI
```

## Assembly Optimization

The Assembly implementation uses SSE2 instructions to
process 16 grayscale pixels simultaneously.

Main SIMD instructions:

| Instruction | Purpose |
| --- | --- |
| MOVDQU | Load and store 128-bit pixel data |
| PXOR | Negative image transformation |
| PADDUSB | Saturated brightness addition |
| PSUBUSB | Saturated brightness subtraction |
| PCMPEQB | Generate the inversion mask |
| PSHUFD | Broadcast brightness values |

Remaining pixels that do not form a complete SIMD block
are processed using scalar Assembly instructions.

## Requirements

- 64-bit Windows
- MSYS2 UCRT64
- GCC
- NASM
- Python 3 with Tkinter
- Pillow

Tested development environment:

- GCC 16.2.0
- NASM 3.02
- Python 3.13.0
- Pillow 11.0.0

## Installation

Install MSYS2 from:

https://www.msys2.org/

Open the MSYS2 UCRT64 terminal and install the required
compilation tools:

    pacman -Syu

    pacman -S --needed mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-nasm

The build scripts assume the default MSYS2 installation
directory: C:\msys64.

Install the Python dependencies:

    python -m pip install -r requirements.txt

## Build

Run the following command from the project directory:

    .\build.bat

The build script compiles the C and Assembly source files
and generates:

- build/image_processing.exe
- build/benchmark.exe

## Run the Application

    .\run.bat

Alternatively, double-click run.bat in Windows Explorer.

The script checks the Python dependencies, builds the
application, and launches the graphical user interface.

## Command-Line Usage

Negative filter:

    .\build\image_processing.exe images\input.pgm results\negative.pgm negative

Increase brightness:

    .\build\image_processing.exe images\input.pgm results\brightened.pgm brighten 50

Decrease brightness:

    .\build\image_processing.exe images\input.pgm results\darkened.pgm darken 50

The core command-line application supports 8-bit binary
PGM (P5) images with a maximum pixel value of 255.

The graphical interface also supports common image
formats such as JPEG, PNG, and BMP through Pillow.

## Performance Benchmark

Run the benchmark application:

    .\build\benchmark.exe

The benchmark processes synthetic grayscale image data
using the following configuration:

- Image resolution: 4096 x 4096
- Total pixels: 16,777,216
- Iterations per filter: 100
- C optimization level: GCC -O2
- Assembly optimization: SSE2 SIMD
- Timing method: QueryPerformanceCounter

Recorded example results from `results/benchmark.txt` (one local Windows run):

| Filter | C Time (ms) | Assembly Time (ms) | Speedup |
| --- | ---: | ---: | ---: |
| Negative | 0.5391 | 0.5327 | 1.01x |
| Increase Brightness | 1.2924 | 0.6303 | 2.05x |
| Decrease Brightness | 0.6497 | 0.5416 | 1.20x |

The results demonstrate that hand-written Assembly can
improve execution efficiency for selected operations.

However, modern optimizing compilers can achieve similar
or better performance for certain algorithms.

Performance results may vary depending on the processor,
system load, compiler, and memory architecture.

## Automated Testing

Run the automated test suite:

    .\test.bat

The test suite includes 6,156 test scenarios covering:

- Empty pixel buffers
- Scalar processing
- SIMD block boundaries
- Remaining pixel processing
- All brightness values from 0 to 255
- Saturation behavior
- Buffer boundary integrity
- C and Assembly correctness

GitHub Actions checks the Windows x86-64 build with GCC and NASM and runs an additional Linux ABI-compatibility correctness check on pushes and pull requests. The Linux check uses a temporary header annotation to preserve the Microsoft x64 calling convention; the source project remains Windows-targeted.

## Project Structure

    assembly-image-processing/
    |
    |-- src/
    |   |-- main.c
    |   |-- image.c
    |   |-- image.h
    |   |-- filters.c
    |   |-- filters.h
    |   |-- filters.asm
    |   |-- benchmark.c
    |
    |-- tests/
    |   |-- test_filters.c
    |
    |-- tools/
    |   |-- convert_image.py
    |
    |-- images/
    |-- results/
    |
    |-- app.py
    |-- build.bat
    |-- run.bat
    |-- test.bat
    |-- requirements.txt
    |-- .gitignore
    |-- README.md

## Conclusion

This project demonstrates how high-level programming
languages and low-level Assembly modules can be combined
to achieve maintainability and execution efficiency.

The experimental results highlight both the advantages
of SIMD Assembly optimization and the capabilities of
modern optimizing compilers.

## Academic Purpose

Developed as a computer engineering term project at
Karadeniz Technical University.

## Author

Ataberk Güneş

Computer Engineering Student

Karadeniz Technical University

GitHub: https://github.com/ataberkgunes

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
