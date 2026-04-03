"""
TEOliv - Simplest Version
Test if it loads without errors
"""
import streamlit as st

# ✅ MUST BE FIRST
st.set_page_config(
    page_title="TEOliv",
    page_icon="📚",
    layout="wide",
)

st.title("📚 TEOliv - Organizador de Bibliotecas Teológicas")
st.write("Aplicação carregada com sucesso!")
st.info("Se você vê essa mensagem, o Streamlit está funcionando.")
