@echo off
setlocal enabledelayedexpansion

echo ==============================================================
echo   ScreenTrans AI - Single-File Standalone .exe Builder
echo ==============================================================
echo.

REM 1. Verify Python 3.10+ (3.11 or 3.12 64-bit recommended)
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Install Python 3.11 or 3.12 (64-bit) from https://www.python.org/downloads/
    echo and check "Add Python to PATH".
    pause
    exit /b 1
)

REM 2. Create clean isolated virtual environment
if not exist ".venv" (
    echo [1/5] Creating virtual environment (.venv)...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create .venv.
        pause
        exit /b 1
    )
)

call .venv\Scripts\activate.bat

echo [2/5] Installing lean standalone dependencies (no torch/easyocr)...
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Dependency installation failed.
    pause
    exit /b 1
)

echo [3/5] Verifying bundled OCR & PDF modules before packaging...
python -c "import PySide6, mss, PIL, requests, certifi, pypdfium2, rapidocr_onnxruntime; print('All core modules OK')"
if errorlevel 1 (
    echo [ERROR] Core module verification failed.
    pause
    exit /b 1
)

echo [4/5] Cleaning previous build artifacts...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist

echo [5/5] Building single standalone dist\ScreenTransAI.exe...
pyinstaller --clean --noconfirm ScreenTransAI.spec

if exist "dist\ScreenTransAI.exe" (
    for %%A in ("dist\ScreenTransAI.exe") do set SIZE_BYTES=%%~zA
    set /a SIZE_MB=!SIZE_BYTES!/1048576
    echo.
    echo ==============================================================
    echo   BUILD SUCCEEDED!
    echo   Single-File Executable: dist\ScreenTransAI.exe (!SIZE_MB! MB)
    echo   Ready to copy & test on Windows without Python or Tesseract.
    echo ==============================================================
) else (
    echo.
    echo [ERROR] Build failed. Check the PyInstaller messages above.
)

pause
