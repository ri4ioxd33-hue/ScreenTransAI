# ScreenTrans AI — Standalone Windows `.exe` Edition

A dark-mode Windows desktop app for **real-time screen translation, manga/manhwa reading, image/PDF translation, and text translation** with native **Arabic RTL / English LTR** support. Designed to compile into a **single standalone `dist\ScreenTransAI.exe`** that runs on a clean Windows PC with **zero Python, zero Tesseract, and zero API key setup**.

## Key Capabilities

- **Single-File Standalone `.exe` Ready**: Bundles `PySide6`, `rapidocr-onnxruntime` (local CPU OCR), `pypdfium2` (PDF page rendering), `mss`, `Pillow`, `requests`, and `certifi` into one `dist\ScreenTransAI.exe` while excluding heavy unused ML libraries (`torch`, `easyocr`, `scipy`, `matplotlib`, `pandas`).
- **Zero-API-Key Default Mode (`NO-KEY READY`)**: Works immediately on first launch with built-in local RapidOCR + resilient free web translation (with retry, chunking, and MyMemory fallback).
- **Self-Capture Protection**: Uses Win32 `SetWindowDisplayAffinity(WDA_EXCLUDEFROMCAPTURE)` on both the Main Window and Floating Overlay so the app never captures itself in a feedback loop.
- **Full Arabic (`RTL`) & English (`LTR`) UI**: Switch languages cleanly in **Settings**, stored locally in `%APPDATA%\ScreenTransAI\config.json` alongside SQLite history (`%APPDATA%\ScreenTransAI\history.db`).
- **Optional Add-Ons (Gracefully Handled)**: Offline Argos Translate (`requirements-optional.txt`), Tesseract OCR, Gemini Vision, and OpenAI-Compatible APIs are optional and degrade cleanly with clear UI messages when not configured.

## Build Single Standalone `dist\ScreenTransAI.exe`

On a Windows build machine with **Python 3.11 or 3.12 (64-bit)**:

### Option A — One-Click Build
Double-click **`build_exe.bat`**. It creates `.venv`, installs `requirements.txt`, verifies all bundled modules, and builds `dist\ScreenTransAI.exe`.

### Option B — PowerShell / Command Prompt
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
pyinstaller --clean --noconfirm ScreenTransAI.spec
```

## Run from Source (Dev / Quick Test)
```powershell
.\.venv\Scripts\activate
python main.py
```

## End-User Testing Checklist (Clean Windows Machine)
1. Copy **`dist\ScreenTransAI.exe`** to the test PC (no Python, no Tesseract, no API key needed).
2. Double-click **`ScreenTransAI.exe`** (note: first launch unpacks the `--onefile` bundle to `%TEMP%`, which takes ~3–5 seconds).
3. Test **Text Translation** (`English ↔ Arabic`) immediately.
4. Click **Select Area** → draw a box over a manga/book window → click **Start Live** or **❐ Float Overlay** and verify the app window/overlay is excluded from capture.
5. Test **Image & Document** with a PNG/JPG/PDF page.
6. Open **Settings** → switch **UI Language** to **Arabic** → click **Save Settings** to verify full `RTL` layout and `%APPDATA%\ScreenTransAI\config.json` persistence.
7. If an unexpected error occurs on a test PC, check `%APPDATA%\ScreenTransAI\crash.log`.
