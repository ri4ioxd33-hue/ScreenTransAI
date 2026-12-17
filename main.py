"""
ScreenTrans AI — Entry Point (Source & Single-File PyInstaller .exe Ready)
Configures frozen DLL search paths (onnxruntime / pdfium), SSL CA certificates,
High-DPI scaling, crash logging, and Windows global hotkey before launching the UI.
"""

from __future__ import annotations

import os
import sys
import traceback
from pathlib import Path


def _configure_frozen_runtime() -> None:
    """Ensure bundled DLLs (onnxruntime, pdfium) and SSL certs resolve cleanly in --onefile .exe."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        meipass = Path(sys._MEIPASS)  # type: ignore[attr-defined]
        dll_dirs = [
            meipass,
            meipass / "onnxruntime" / "capi",
            meipass / "pypdfium2_raw",
        ]
        for d in dll_dirs:
            if d.exists():
                if hasattr(os, "add_dll_directory"):
                    try:
                        os.add_dll_directory(str(d))
                    except OSError:
                        pass
                os.environ["PATH"] = str(d) + os.pathsep + os.environ.get("PATH", "")

    # Ensure requests finds the bundled CA certificate store on clean Windows machines
    try:
        import certifi

        ca_path = certifi.where()
        if ca_path and Path(ca_path).exists():
            os.environ.setdefault("REQUESTS_CA_BUNDLE", ca_path)
            os.environ.setdefault("SSL_CERT_FILE", ca_path)
    except Exception:
        pass


_configure_frozen_runtime()

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtGui import QIcon  # noqa: E402
from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

from core.config import ConfigManager, get_app_data_dir  # noqa: E402
from core.history import HistoryStore  # noqa: E402
from core.hotkey import WinGlobalHotkeyFilter  # noqa: E402
from ui.main_window import MainWindow  # noqa: E402
from ui.theme import DARK_STYLESHEET  # noqa: E402


def resource_path(relative: str) -> Path:
    """Resolve bundled asset paths cleanly in both source mode and PyInstaller --onefile .exe."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / relative


def _install_crash_hook() -> None:
    """Log any unexpected error to %APPDATA%/ScreenTransAI/crash.log instead of silently closing."""

    def _handle_exception(exc_type, exc_value, exc_tb) -> None:
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_tb)
            return
        details = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        log_path = get_app_data_dir() / "crash.log"
        try:
            log_path.write_text(details, encoding="utf-8")
        except OSError:
            pass
        if QApplication.instance() is not None:
            QMessageBox.critical(
                None,
                "ScreenTrans AI — Unexpected Error",
                f"An unexpected error occurred:\n{exc_value}\n\nDetails were saved to:\n{log_path}",
            )

    sys.excepthook = _handle_exception


def main() -> int:
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName("ScreenTrans AI")
    app.setOrganizationName("ScreenTransAI")
    app.setStyleSheet(DARK_STYLESHEET)
    _install_crash_hook()

    icon_file = resource_path("assets/icon.ico")
    if icon_file.exists():
        app.setWindowIcon(QIcon(str(icon_file)))

    config_manager = ConfigManager()
    history_store = HistoryStore()

    window = MainWindow(config_manager=config_manager, history=history_store)

    # Register native Windows global hotkey (default: Ctrl+Shift+T)
    hotkey_filter = WinGlobalHotkeyFilter(callback=window.toggle_live_watch)
    app.installNativeEventFilter(hotkey_filter)
    hotkey_filter.register(config_manager.config.hotkey)
    window.set_hotkey_registrar(hotkey_filter.register)

    window.show()
    exit_code = app.exec()
    hotkey_filter.unregister()
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
