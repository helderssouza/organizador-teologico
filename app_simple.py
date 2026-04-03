"""
TEOliv - Theological Library Organizer
Main application entry point
"""
import streamlit as st
from pathlib import Path

# ✅ MUST BE FIRST AND ONLY ONCE
st.set_page_config(
    page_title="TEOliv",
    page_icon=":books:",
    layout="wide",
    initial_sidebar_state="expanded",
)

from app_config import APP_NAME, APP_TAGLINE, APP_DESCRIPTION
from deduplicar_teologia import process_duplicates
from gerar_catalogo_xlsx import create_catalog_xlsx
from organizador_teologico import process_files

import io
import logging
import shutil
import tempfile
import zipfile
from contextlib import contextmanager

ROOT_DIR = Path(__file__).resolve().parent
DEFAULT_LIBRARY_ROOT = ROOT_DIR / "Teologia"
SUPPORTED_ARCHIVE_NAME = "biblioteca_teologica_processada.zip"

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@contextmanager
def capture_logs(logger_names: list[str]):
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("%(levelname)s | %(message)s"))
    attached = []
    previous_levels = {}

    for name in logger_names:
        logger_obj = logging.getLogger(name)
        previous_levels[name] = logger_obj.level
        logger_obj.setLevel(logging.INFO)
        logger_obj.addHandler(handler)
        attached.append(logger_obj)

    try:
        yield stream
    finally:
        for logger_obj in attached:
            logger_obj.removeHandler(handler)
        for name, level in previous_levels.items():
            logging.getLogger(name).setLevel(level)


def inject_styles() -> None:
    st.markdown(
        """
        <style>
            .main .block-container {
                padding-top: 2rem;
                padding-bottom: 3rem;
                max-width: 1200px;
            }
            .hero {
                background: linear-gradient(135deg, #143642 0%, #235c6b 45%, #c9a66b 100%);
                color: white;
                padding: 1.75rem 2rem;
                border-radius: 22px;
                box-shadow: 0 14px 40px rgba(20, 54, 66, 0.22);
                margin-bottom: 1.25rem;
            }
            .hero h1 {
                margin: 0;
                font-size: 2.3rem;
                line-height: 1.1;
            }
            .hero p {
                margin: 0.6rem 0 0;
                font-size: 1rem;
                max-width: 780px;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.markdown(
        f"""
        <div class="hero">
            <h1>{APP_NAME}</h1>
            <p><strong>{APP_TAGLINE}</strong></p>
            <p>{APP_DESCRIPTION}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    """Main application entry point."""
    inject_styles()
    render_header()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("📁 **Modo Local**: Processe suas pastas direto no computador")
    
    with col2:
        st.info("☁️ **Modo Web**: Envie um ZIP e baixe o resultado processado")
    
    st.write("---")
    st.write("**Selecione uma funcionalidade no menu lateral →**")
    
    # Sidebar with simple option
    with st.sidebar:
        st.header(APP_NAME)
        st.write(APP_TAGLINE)
        
        option = st.radio(
            "Escolha uma ação:",
            ["📊 Organizar", "🔍 Duplicados", "📋 Catálogo"]
        )
        
        if option == "📊 Organizar":
            st.write("**Classificação de livros**")
            st.write("Organiza arquivos pela estrutura teológica")
        elif option == "🔍 Duplicados":
            st.write("**Busca de duplicados**")
            st.write("Encontra e separa livros repetidos")
        else:
            st.write("**Gerar catálogo**")
            st.write("Cria planilha Excel com filtros")


if __name__ == "__main__":
    main()
