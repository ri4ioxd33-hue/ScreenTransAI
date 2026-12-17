# -*- mode: python ; coding: utf-8 -*-
r"""
PyInstaller single-file (--onefile) spec for ScreenTrans AI (dist\ScreenTransAI.exe).
Bundles PySide6, RapidOCR + ONNX Runtime, pypdfium2, mss, Pillow, requests, certifi,
and assets/icon.ico (when present) while excluding heavy unused libraries (torch, easyocr, scipy, etc.).

Build command:
    pyinstaller --clean --noconfirm ScreenTransAI.spec
"""

import os
from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_submodules

block_cipher = None

rapid_datas, rapid_binaries, rapid_hidden = collect_all("rapidocr_onnxruntime")
onnx_datas, onnx_binaries, onnx_hidden = collect_all("onnxruntime")
pdfium_datas, pdfium_binaries, pdfium_hidden = collect_all("pypdfium2_raw")
certifi_datas = collect_data_files("certifi")

hidden_imports = (
    [
        "PySide6.QtCore",
        "PySide6.QtGui",
        "PySide6.QtWidgets",
        "mss",
        "mss.windows",
        "PIL",
        "PIL.Image",
        "PIL.ImageChops",
        "PIL.ImageEnhance",
        "PIL.ImageOps",
        "PIL.ImageStat",
        "requests",
        "certifi",
        "pypdfium2",
        "numpy",
    ]
    + collect_submodules("core")
    + collect_submodules("ui")
    + collect_submodules("pypdfium2")
    + rapid_hidden
    + onnx_hidden
    + pdfium_hidden
)

icon_path = os.path.join("assets", "icon.ico")
has_icon = os.path.exists(icon_path)

datas = (
    ([(icon_path, "assets")] if has_icon else [])
    + rapid_datas
    + onnx_datas
    + pdfium_datas
    + certifi_datas
)

binaries = rapid_binaries + onnx_binaries + pdfium_binaries

# Explicitly exclude heavy unused ML/scientific packages so the single .exe stays lean & reliable
excludes = [
    "torch",
    "torchvision",
    "torchaudio",
    "easyocr",
    "tensorflow",
    "keras",
    "scipy",
    "matplotlib",
    "pandas",
    "sklearn",
    "tkinter",
    "IPython",
    "jupyter",
    "pytest",
    "unittest",
]

a = Analysis(
    ["main.py"],
    pathex=["."],
    binaries=binaries,
    datas=datas,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# Single-file (--onefile) standalone executable: dist\ScreenTransAI.exe
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="ScreenTransAI",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,          # Disabled to prevent ONNX DLL corruption & Defender false positives
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,      # Windowed GUI app (no console window)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon_path if has_icon else None,
)
