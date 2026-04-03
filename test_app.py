import streamlit as st

# ✅ MUST BE FIRST STREAMLIT COMMAND
st.set_page_config(
    page_title="TEOliv",
    page_icon=":books:",
    layout="wide",
)

st.title("✅ TEOliv - Teste Básico")
st.write("Se você vê esta mensagem, **Streamlit está funcionando corretamente!**")

# Importar e rodar o app completo
try:
    from app import main
    main()
except Exception as e:
    st.error(f"❌ Erro ao carregar o aplicativo: {e}")
    import traceback
    st.code(traceback.format_exc())
