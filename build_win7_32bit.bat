@echo off
cd /d "%~dp0"

echo ========================================================
echo   Build Win7+ 32-bit EXE (Python 3.8 32-bit ONLY)
echo ========================================================
echo.

set "PY32="

py -3.8-32 -c "import sys" >nul 2>&1 && set "PY32=py -3.8-32"

if not defined PY32 (
    for %%P in (
        "C:\Python38-32\python.exe"
        "C:\Program Files (x86)\Python38-32\python.exe"
        "C:\Program Files\Python38-32\python.exe"
        "%LocalAppData%\Programs\Python\Python38-32\python.exe"
    ) do (
        if exist %%P (
            set "PY32=%%~P"
            goto :found
        )
    )
)

:found
if not defined PY32 (
    echo [ERROR] Python 3.8 32-bit not found!
    echo Newer Python versions 3.9+ do NOT support Windows 7.
    echo Please install Python 3.8.10 Windows installer 32-bit from python.org
    echo Recommended install path: C:\Python38-32
    pause
    exit /b 1
)

echo Found Python 3.8 32-bit: %PY32%
echo.

echo [1/4] Creating virtual environment venv38_32...
if exist "venv38_32" rmdir /s /q "venv38_32"
%PY32% -m venv venv38_32
if errorlevel 1 (
    echo [ERROR] Failed to create venv38_32.
    pause
    exit /b 1
)

call "venv38_32\Scripts\activate.bat"

echo [2/4] Installing Win7-compatible packages: pygame, pillow, mutagen, pyinstaller...
python -m pip install --upgrade pip
pip install pygame pillow mutagen pyinstaller
if errorlevel 1 (
    echo [ERROR] Package installation failed. Check internet connection.
    pause
    exit /b 1
)

echo.
echo [3/4] Building MusicSorterPro.exe...
pyinstaller --noconfirm --clean --onefile --noconsole --name "MusicSorterPro" main.py
if errorlevel 1 (
    echo [ERROR] Failed to build MusicSorterPro.exe.
    pause
    exit /b 1
)

echo.
echo [4/4] Building FlashShuffler.exe...
pyinstaller --noconfirm --clean --onefile --noconsole --name "FlashShuffler" flash_shuffler.py
if errorlevel 1 (
    echo [ERROR] Failed to build FlashShuffler.exe.
    pause
    exit /b 1
)

call deactivate

echo.
echo Cleaning temporary build files...
if exist "build" rmdir /s /q "build"
if exist "venv38_32" rmdir /s /q "venv38_32"
if exist "MusicSorterPro.spec" del /f /q "MusicSorterPro.spec"
if exist "FlashShuffler.spec" del /f /q "FlashShuffler.spec"

echo.
echo ========================================================
echo   DONE! Win7-Win11 32-bit executables are in dist\
echo   - dist\MusicSorterPro.exe
echo   - dist\FlashShuffler.exe
echo ========================================================
pause
