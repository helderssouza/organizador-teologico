from __future__ import annotations

import sys
import threading
import time
import webbrowser
from pathlib import Path


def app_root() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def main() -> int:
    root_dir = app_root()
    app_path = root_dir / "app.py"
    app_url = "http://localhost:8501"

    def open_browser() -> None:
        time.sleep(2)
        webbrowser.open(app_url, new=1)

    sys.path.insert(0, str(root_dir))
    from streamlit.web import bootstrap

    threading.Thread(target=open_browser, daemon=True).start()

    bootstrap.run(
        str(app_path),
        False,
        [],
        {
            "server.address": "localhost",
            "server.port": 8501,
            "server.headless": False,
            "browser.gatherUsageStats": False,
        },
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
