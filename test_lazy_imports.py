import streamlit as st

st.set_page_config(page_title="Test", page_icon="📚")

from app_config import APP_NAME

def _import_process_files():
    from organizador_teologico import process_files
    return process_files

def _import_process_duplicates():
    from deduplicar_teologia import process_duplicates
    return process_duplicates

def _import_create_catalog():
    from gerar_catalogo_xlsx import create_catalog_xlsx
    return create_catalog_xlsx

st.write(f"✓ Lazy imports defined! {APP_NAME}")
