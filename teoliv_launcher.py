from __future__ import annotations

import sys
from pathlib import Path


def app_root() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def main() -> int:
    root_dir = app_root()
    app_path = root_dir / "app.py"

    sys.path.insert(0, str(root_dir))
    from streamlit.web import bootstrap

    bootstrap.run(
        str(app_path),
        False,
        [],
        {
            "server.headless": False,
            "browser.gatherUsageStats": False,
        },
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
