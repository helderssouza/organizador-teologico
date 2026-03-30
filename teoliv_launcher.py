from __future__ import annotations

import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path


def app_root() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def wait_for_port(host: str, port: int, timeout: float = 30.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(1)
            if sock.connect_ex((host, port)) == 0:
                return True
        time.sleep(0.5)
    return False


def main() -> int:
    root_dir = app_root()
    app_path = root_dir / "app.py"
    host = "localhost"
    port = 8501
    app_url = f"http://{host}:{port}"

    def open_browser() -> None:
        if wait_for_port(host, port):
            webbrowser.open(app_url, new=1)

    if wait_for_port(host, port, timeout=1.0):
        webbrowser.open(app_url, new=1)
        return 0

    sys.path.insert(0, str(root_dir))
    from streamlit.web import bootstrap

    threading.Thread(target=open_browser, daemon=True).start()

    bootstrap.run(
        str(app_path),
        False,
        [],
        {
            "server.address": host,
            "server.port": port,
            "server.headless": False,
            "browser.gatherUsageStats": False,
        },
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
