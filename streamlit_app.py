"""
TEOliv - Theological Library Organizer Streamlit Application

This is the main entry point for the Streamlit application.
It imports and runs the UI from app.py.
"""

import sys
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

# Ensure the app directory is in the path
app_dir = Path(__file__).resolve().parent
if str(app_dir) not in sys.path:
    sys.path.insert(0, str(app_dir))

try:
    from app import main
except ImportError as e:
    import streamlit as st
    st.error(f"Failed to import app module: {e}")
    st.info("Make sure app.py is in the same directory as streamlit_app.py")
    raise


if __name__ == "__main__":
    main()
