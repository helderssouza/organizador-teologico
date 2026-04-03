from __future__ import annotations

import logging
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def app_root() -> Path:
    """Get application root directory (handles both frozen and development modes)."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def is_port_available(host: str, port: int) -> bool:
    """Check if a port is available for binding."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(1)
        result = sock.connect_ex((host, port))
        return result != 0


def wait_for_port(host: str, port: int, timeout: float = 30.0) -> bool:
    """Wait for a service to become available on a port."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(1)
            if sock.connect_ex((host, port)) == 0:
                logger.info(f"✓ Server is running on {host}:{port}")
                return True
        time.sleep(0.5)
    logger.warning(f"✗ Server did not start within {timeout}s")
    return False


def get_python_executable() -> str:
    """Get the Python executable path."""
    if getattr(sys, "frozen", False):
        # When frozen by PyInstaller, use embedded Python
        root_dir = app_root()
        exe_path = root_dir / "python.exe"
        if exe_path.exists():
            return str(exe_path)
    return sys.executable


def main() -> int:
    """Main entry point for the application."""
    try:
        root_dir = app_root()
        app_path = root_dir / "app_simple.py"
        host = "127.0.0.1"
        port = 8501
        app_url = f"http://{host}:{port}"

        logger.info(f"Starting TEOliv from {root_dir}")
        logger.info(f"Using app: {app_path}")

        # Check if another instance is already running
        if not is_port_available(host, port):
            logger.info(f"Server already running on {host}:{port}. Opening browser...")
            webbrowser.open(app_url, new=1)
            return 0

        # Start browser in background thread
        def open_browser() -> None:
            """Wait for server and open browser."""
            if wait_for_port(host, port, timeout=30.0):
                time.sleep(2)
                try:
                    webbrowser.open(app_url, new=1)
                    logger.info(f"✓ Browser opened at {app_url}")
                except Exception as e:
                    logger.error(f"Failed to open browser: {e}")
            else:
                logger.error("✗ Server did not start in time")

        browser_thread = threading.Thread(target=open_browser, daemon=True)
        browser_thread.start()

        # Start Streamlit server using subprocess (more reliable)
        python_exe = get_python_executable()
        cmd = [
            python_exe,
            "-m",
            "streamlit",
            "run",
            str(app_path),
            "--server.address=127.0.0.1",
            "--server.port=8501",
            "--browser.gatherUsageStats=false",
            "--logger.level=info",
        ]

        logger.info(f"Starting Streamlit with: {' '.join(cmd)}")
        
        # Change to app directory for proper imports
        import os
        os.chdir(str(root_dir))
        
        # Run streamlit (blocking call)
        process = subprocess.Popen(cmd)
        return process.wait()

    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\n❌ ERRO: {e}")
        print("\nTente executar manualmente:")
        print(f"  streamlit run app_simple.py")
        input("Pressione Enter para sair...")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
