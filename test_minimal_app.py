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

# Lazy imports - import functions only when needed
def _import_process_files():
    from organizador_teologico import process_files
    return process_files

def _import_process_duplicates():
    from deduplicar_teologia import process_duplicates
    return process_duplicates

def _import_create_catalog():
    from gerar_catalogo_xlsx import create_catalog_xlsx
    return create_catalog_xlsx


def inject_styles() -> None:
    """Inject custom CSS styles."""
    st.markdown(
        """
        <style>
            .main .block-container {
                padding-top: 1rem;
                padding-bottom: 3rem;
                max-width: 1200px;
            }
            .hero {
                background: linear-gradient(135deg, #143642 0%, #235c6b 45%, #c9a66b 100%);
                color: white;
                padding: 2rem 2.5rem;
                border-radius: 12px;
                box-shadow: 0 8px 24px rgba(20, 54, 66, 0.3);
                margin-bottom: 2rem;
            }
            .hero h1 {
                margin: 0;
                font-size: 2.3rem;
                font-weight: bold;
            }
            .hero p {
                margin: 0.5rem 0 0;
                font-size: 0.95rem;
                opacity: 0.95;
            }
            .section-card {
                background: white;
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 1.5rem;
                margin: 1.5rem 0;
            }
            .mode-toggle {
                display: flex;
                gap: 0.5rem;
                margin: 1rem 0;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    """Render main header."""
    st.markdown(
        f"""
        <div class="hero">
            <h1>📚 {APP_NAME}</h1>
            <p><strong>{APP_TAGLINE}</strong></p>
            <p>{APP_DESCRIPTION}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main():
    """Main application."""
    # Initialize session state
    if "last_action" not in st.session_state:
        st.session_state.last_action = None
    
    inject_styles()
    render_header()
    
    st.write("✓ App is running!")
    
    # Sidebar
    with st.sidebar:
        st.header("💡 Como Começar")
        st.markdown("**1️⃣ Digite o caminho da pasta**")
        st.caption("TEOliv v2.0 | Streamlit | Python 3.9+")


if __name__ == "__main__":
    main()
