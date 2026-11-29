
@echo off
setlocal

cd /d "%~dp0"

set "PATH=C:\msys64\ucrt64\bin;%PATH%"

if not exist build mkdir build

echo ========================================
echo BUILDING AUTOMATED TESTS
echo ========================================

echo.
echo Compiling Assembly source...

nasm -f win64 src\filters.asm -o build\filters.obj

if errorlevel 1 exit /b 1

echo Compiling test application...

gcc -Wall -Wextra -O2 tests\test_filters.c src\filters.c build\filters.obj -o build\test_filters.exe

if errorlevel 1 exit /b 1

echo.
echo Running automated tests...
echo.

build\test_filters.exe

if errorlevel 1 exit /b 1

endlocal
exit /b 0
