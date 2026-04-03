"""
TEOliv - Theological Library Organizer
Clean and Intuitive Interface
"""
import streamlit as st
import subprocess
import logging
from pathlib import Path
from datetime import datetime

# ✅ MUST BE FIRST STREAMLIT COMMAND
st.set_page_config(
    page_title="TEOliv - Organizador de Bibliotecas Teológicas",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Import app config immediately
from app_config import APP_NAME, APP_TAGLINE, APP_DESCRIPTION

ROOT_DIR = Path(__file__).resolve().parent
DEFAULT_LIBRARY_ROOT = ROOT_DIR / "Teologia"

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def folder_input(label: str, key_base: str) -> str:
    """Simple folder input with button to open in Explorer."""
    # Use project root as default if Teologia doesn't exist
    default_path = DEFAULT_LIBRARY_ROOT if DEFAULT_LIBRARY_ROOT.exists() else ROOT_DIR
    
    # Initialize session state for selected path
    if f"{key_base}_selected" not in st.session_state:
        st.session_state[f"{key_base}_selected"] = str(default_path)
    
    col1, col2 = st.columns([0.85, 0.15])
    
    with col1:
        folder_path = st.text_input(
            label,
            value=st.session_state[f"{key_base}_selected"],
            key=f"{key_base}_input",
            placeholder="Ex: C:\\Minhas Pastas\\Livros",
        )
    
    with col2:
        if st.button("📂", key=f"{key_base}_btn", help="Selecionar pasta"):
            st.write("Button clicked")
    
    return folder_path.strip()


def main():
    """Main application."""
    # Initialize session state
    if "last_action" not in st.session_state:
        st.session_state.last_action = None
    
    st.write("Starting main app")
    
    # Try using folder_input
    result = folder_input("Test folder", "test")
    st.write(f"Folder result: {result}")


if __name__ == "__main__":
    main()
