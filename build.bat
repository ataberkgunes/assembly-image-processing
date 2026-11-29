@echo off
setlocal

cd /d "%~dp0"

set "PATH=C:\msys64\ucrt64\bin;%PATH%"

if not exist build mkdir build

echo Compiling Assembly source...

nasm -f win64 src\filters.asm -o build\filters.obj

if errorlevel 1 exit /b 1

echo Compiling image processing application...

gcc -Wall -Wextra -O2 src\main.c src\image.c src\filters.c build\filters.obj -o build\image_processing.exe

if errorlevel 1 exit /b 1

echo Compiling benchmark application...

gcc -Wall -Wextra -O2 src\benchmark.c src\filters.c build\filters.obj -o build\benchmark.exe

if errorlevel 1 exit /b 1

echo.
echo Build completed successfully.

endlocal