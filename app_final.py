"""
TEOliv - Theological Library Organizer
Interface Final Completa com Pesquisa na Internet
"""
import streamlit as st
import subprocess
import logging
from pathlib import Path
from datetime import datetime
from tkinter import Tk, filedialog
import threading

# ✅ MUST BE FIRST STREAMLIT COMMAND
st.set_page_config(
    page_title="TEOliv - Organizador de Bibliotecas Teológicas",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Imports after set_page_config
from app_config import APP_NAME, APP_TAGLINE, APP_DESCRIPTION
from deduplicar_teologia import process_duplicates
from gerar_catalogo_xlsx import create_catalog_xlsx
from organizador_teologico import process_files

ROOT_DIR = Path(__file__).resolve().parent
DEFAULT_LIBRARY_ROOT = ROOT_DIR / "Teologia"

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize session state
if "last_action" not in st.session_state:
    st.session_state.last_action = None

if "source_folder" not in st.session_state:
    st.session_state.source_folder = str(DEFAULT_LIBRARY_ROOT)

if "target_folder" not in st.session_state:
    st.session_state.target_folder = str(DEFAULT_LIBRARY_ROOT)

if "dup_folder" not in st.session_state:
    st.session_state.dup_folder = str(DEFAULT_LIBRARY_ROOT)

if "cat_folder" not in st.session_state:
    st.session_state.cat_folder = str(DEFAULT_LIBRARY_ROOT)


def open_folder_picker(initial_folder: str = None) -> str:
    """Open a visual folder picker dialog using tkinter."""
    if initial_folder is None:
        initial_folder = str(DEFAULT_LIBRARY_ROOT)
    
    def pick_folder():
        root = Tk()
        root.withdraw()  # Hide the window
        root.attributes('-topmost', True)  # Bring to front
        
        folder = filedialog.askdirectory(
            title="Selecione uma pasta",
            initialdir=initial_folder
        )
        root.destroy()
        return folder
    
    # Run in thread to avoid blocking Streamlit
    result = [None]
    def thread_pick():
        result[0] = pick_folder()
    
    thread = threading.Thread(target=thread_pick, daemon=True)
    thread.start()
    thread.join(timeout=30)
    
    return result[0] if result[0] else initial_folder


def open_folder_in_explorer(path: Path):
    """Open folder in Windows Explorer."""
    try:
        if path.exists():
            subprocess.Popen(f'explorer "{path}"', shell=True)
            return True
        else:
            st.error(f"❌ Pasta não encontrada: {path}")
            return False
    except Exception as e:
        st.error(f"❌ Erro ao abrir pasta: {str(e)}")
        return False


def inject_styles() -> None:
    """Inject custom CSS styles."""
    st.markdown(
        """
        <style>
            .main .block-container {
                padding-top: 1rem;
                padding-bottom: 3rem;
                max-width: 1400px;
            }
            .hero {
                background: linear-gradient(135deg, #143642 0%, #235c6b 45%, #c9a66b 100%);
                color: white;
                padding: 2.5rem;
                border-radius: 12px;
                box-shadow: 0 8px 24px rgba(20, 54, 66, 0.3);
                margin-bottom: 2rem;
            }
            .hero h1 {
                margin: 0;
                font-size: 2.5rem;
                font-weight: bold;
            }
            .hero-subtitle {
                margin: 0.8rem 0 0.5rem;
                font-size: 1.1rem;
                font-weight: 600;
            }
            .hero p {
                margin: 0.3rem 0 0;
                font-size: 0.95rem;
                opacity: 0.95;
                line-height: 1.5;
            }
            .feature-card {
                background: linear-gradient(135deg, #f0f2f6 0%, #ffffff 100%);
                border-left: 5px solid #235c6b;
                padding: 1.5rem;
                border-radius: 8px;
                margin: 1rem 0;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            }
            .feature-card h3 {
                margin: 0 0 0.5rem;
                color: #143642;
            }
            .feature-card p {
                margin: 0;
                color: #555;
                font-size: 0.95rem;
            }
            .sources-list {
                background: #f9f9f9;
                border: 1px solid #ddd;
                border-radius: 6px;
                padding: 1rem;
                margin: 1rem 0;
            }
            .sources-list li {
                margin: 0.5rem 0;
                color: #333;
            }
            .action-section {
                background: white;
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 1.5rem;
                margin: 1.5rem 0;
            }
            .tab-content {
                animation: fadeIn 0.3s ease-in;
            }
            @keyframes fadeIn {
                from { opacity: 0; }
                to { opacity: 1; }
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
            <div class="hero-subtitle">{APP_TAGLINE}</div>
            <p>{APP_DESCRIPTION}</p>
            <p style="margin-top: 1rem; font-size: 0.9rem; opacity: 0.85;">
                ✓ Classifica automaticamente livros • ✓ Pesquisa em múltiplas fontes • 
                ✓ Remove duplicados • ✓ Gera catálogos Excel
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def folder_selector(label: str, session_key: str) -> str:
    """Render a folder selector with visual picker."""
    st.markdown(f"### {label}")
    
    current_folder = st.session_state.get(session_key, str(DEFAULT_LIBRARY_ROOT))
    
    col1, col2 = st.columns([0.8, 0.2])
    
    with col1:
        st.text_input(
            "📁 Pasta selecionada",
            value=current_folder,
            disabled=True,
            key=f"{session_key}_display"
        )
    
    with col2:
        if st.button("🔍 Escolher", key=f"{session_key}_picker", use_container_width=True):
            picked = open_folder_picker(current_folder)
            if picked:
                st.session_state[session_key] = picked
                st.rerun()
    
    return current_folder


def organizer_section():
    """Section for organizing and classifying books."""
    st.markdown('<div class="action-section">', unsafe_allow_html=True)
    
    st.subheader("📁 Organização e Classificação de Livros")
    st.markdown("""
    Classifica seus livros teológicos automaticamente pela estrutura doutrinária:
    - Bíblico • Doutrinário • Histórico • Reformado • Pastoral • Vida Cristã • Apologética
    """)
    
    # Research sources
    with st.expander("🔍 **Fontes de Pesquisa na Internet**"):
        st.markdown("""
        O sistema pesquisa automaticamente em múltiplas fontes para classificar com excelência:
        
        **Livrarias Online:**
        - 🛒 Amazon Brasil
        - 🛒 Mercado Livre
        
        **Editoras Especializadas:**
        - ✝️ Editora Fiel
        - ✝️ Editora Vida
        - ✝️ Editora Vida Nova
        - ✝️ Cultura Cristã (CEP)
        
        **Bases Teológicas:**
        - 📖 Monergismo (teologia reformada)
        - 📚 Google Books
        - 📖 Project Gutenberg (domínio público)
        
        **Modo:** Ativa "🌐 Pesquisa Web" para usar essas fontes automaticamente.
        """)
    
    # Source folder
    source_path = folder_selector("📁 Pasta de Origem (Livros)", "source_folder")
    
    # Target folder
    target_path = folder_selector("📂 Pasta de Destino (Organizados)", "target_folder")
    
    # Options
    st.markdown("### ⚙️ Opções de Processamento")
    
    st.warning("⚠️ **IMPORTANTE**: Comece com MODO DE TESTE para ver o relatório!")
    
    mode_choice = st.radio(
        "📋 **Escolha o modo:**",
        options=["🔍 Modo de Teste (Simula)", "⚡ Modo Real (Move arquivos)"],
        help="Teste primeiro, depois execute de verdade"
    )
    dry_run = mode_choice == "🔍 Modo de Teste (Simula)"
    
    if mode_choice == "⚡ Modo Real (Move arquivos)":
        st.error("🚨 Isso vai MOVER os arquivos! Certifique-se de fazer teste primeiro!")
    
    col1, col2 = st.columns(2)
    
    with col1:
        research = st.checkbox(
            "🌐 Pesquisa Web",
            value=True,
            key="org_research",
            help="Pesquisa Amazon, Mercado Livre, Editoras para melhor classificação"
        )
    
    with col2:
        scope = st.selectbox(
            "Processamento",
            ["outside_canonical", "all_recursive"],
            format_func=lambda x: 
                "📌 Fora da estrutura" if x == "outside_canonical"
                else "🔄 Reprocessar tudo"
        )
    
    # Execute
    st.markdown("---")
    if st.button("▶️ EXECUTAR ORGANIZAÇÃO", use_container_width=True, type="primary", key="org_execute"):
        source_dir = Path(source_path).expanduser()
        target_dir = Path(target_path).expanduser()
        
        if not source_dir.exists():
            st.error(f"❌ Pasta não existe: {source_dir}")
        else:
            try:
                target_dir.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                st.error(f"❌ Erro ao criar pasta: {str(e)}")
                return
            
            progress = st.progress(0)
            status = st.empty()
            
            status.info(f"⏳ Organizando {source_dir.name}..." + 
                       (f"\n🌐 Com pesquisa na internet (mais lento)" if research else ""))
            progress.progress(30)
            
            try:
                report_path = process_files(
                    source_dir=source_dir,
                    target_root=target_dir,
                    dry_run=dry_run,
                    research_enabled=research,
                    scope_mode=scope,
                )
                
                progress.progress(100)
                status.success(
                    f"✅ Processo concluído!"
                    f"\n📄 Relatório: {report_path}"
                )
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("📂 Abrir resultado", key="org_open"):
                        open_folder_in_explorer(target_dir)
                with col2:
                    if st.button("📄 Abrir relatório", key="org_report"):
                        if Path(report_path).exists():
                            subprocess.Popen(f'notepad "{report_path}"', shell=True)
                with col3:
                    if st.button("🔄 Novo processamento", key="org_again"):
                        st.rerun()
                
                st.session_state.last_action = f"Organização: {datetime.now().strftime('%H:%M:%S')}"
                
            except Exception as e:
                progress.progress(100)
                status.error(f"❌ Erro: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)


def duplicates_section():
    """Section for finding duplicates."""
    st.markdown('<div class="action-section">', unsafe_allow_html=True)
    
    st.subheader("🔍 Detecção e Remoção de Duplicados")
    st.markdown("""
    Encontra e remove automaticamente:
    - Arquivos com conteúdo idêntico (por hash)
    - Mesmo livro em diferentes formatos (PDF, EPUB, MOBI, etc.)
    - Cópias parciais ou corruptas
    """)
    
    # Root folder
    root_path = folder_selector("📁 Biblioteca para Verificar", "dup_folder")
    
    # Options
    st.markdown("### ⚙️ Modo de Operação")
    
    st.warning("⚠️ **IMPORTANTE**: Use MODO DE TESTE primeiro para ver o relatório!")
    
    dup_mode = st.radio(
        "📋 **Escolha o modo:**",
        options=["🔍 Modo de Teste", "🗑️ Modo Real (Move para Duplicados)", "💀 Deletar Permanente"],
        help="Teste primeiro! Duplicados movem para pasta 99_DUPLICADOS ou são deletados"
    )
    
    dry_run = dup_mode == "🔍 Modo de Teste"
    delete = dup_mode == "💀 Deletar Permanente"
    
    if dup_mode == "🗑️ Modo Real (Move para Duplicados)":
        st.info("✓ Duplicados vão para pasta: 99_DUPLICADOS")
    
    if dup_mode == "💀 Deletar Permanente":
        st.error("🚨 Isso vai DELETAR PERMANENTEMENTE! Tenha certeza!")
    
    # Execute
    st.markdown("---")
    if st.button("▶️ EXECUTAR DEDUPLICAÇÃO", use_container_width=True, type="primary", key="dup_execute"):
        root_dir = Path(root_path).expanduser()
        
        if not root_dir.exists():
            st.error(f"❌ Pasta não existe: {root_dir}")
        else:
            progress = st.progress(0)
            status = st.empty()
            
            status.info(f"⏳ Procurando duplicados em {root_dir.name}...")
            progress.progress(50)
            
            try:
                report_path = process_duplicates(root_dir, dry_run=dry_run, delete=delete)
                progress.progress(100)
                status.success(f"✅ Deduplicação concluída!\n📄 Relatório: {report_path}")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("📂 Abrir biblioteca", key="dup_open"):
                        open_folder_in_explorer(root_dir)
                with col2:
                    if st.button("📄 Abrir relatório", key="dup_report"):
                        if Path(report_path).exists():
                            subprocess.Popen(f'notepad "{report_path}"', shell=True)
                with col3:
                    if st.button("🔄 Nova deduplicação", key="dup_again"):
                        st.rerun()
                
                st.session_state.last_action = f"Deduplicação: {datetime.now().strftime('%H:%M:%S')}"
                
            except Exception as e:
                progress.progress(100)
                status.error(f"❌ Erro: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)


def catalog_section():
    """Section for generating catalog."""
    st.markdown('<div class="action-section">', unsafe_allow_html=True)
    
    st.subheader("📊 Gerar Catálogo em Excel")
    st.markdown("""
    Cria uma planilha profissional com:
    - **Completo:** Lista de todos os livros com filtros e busca
    - **Resumo:** Estatísticas por categoria teológica
    - **Quarentena:** Arquivos não classificados
    """)
    
    # Root folder
    root_path = folder_selector("📁 Biblioteca para Catalogar", "cat_folder")
    
    st.info("""
    📋 **Resultado:** Arquivo `Catalogo_Biblioteca.xlsx` será criado na pasta raiz
    
    🔍 **Uso:** Abra no Excel e use os filtros para buscar rapidamente
    """)
    
    # Execute
    st.markdown("---")
    if st.button("▶️ GERAR CATÁLOGO", use_container_width=True, type="primary", key="cat_execute"):
        root_dir = Path(root_path).expanduser()
        
        if not root_dir.exists():
            st.error(f"❌ Pasta não existe: {root_dir}")
        else:
            progress = st.progress(0)
            status = st.empty()
            
            status.info(f"⏳ Gerando catálogo de {root_dir.name}...")
            progress.progress(50)
            
            try:
                report_path = create_catalog_xlsx(library_root=root_dir, output_root=root_dir)
                progress.progress(100)
                status.success(f"✅ Catálogo gerado!\n📊 Arquivo: {report_path}")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("📂 Abrir pasta", key="cat_open"):
                        open_folder_in_explorer(root_dir)
                with col2:
                    if st.button("📊 Abrir no Excel", key="cat_excel"):
                        if Path(report_path).exists():
                            subprocess.Popen(f'excel "{report_path}"', shell=True)
                with col3:
                    if st.button("🔄 Novo catálogo", key="cat_again"):
                        st.rerun()
                
                st.session_state.last_action = f"Catálogo: {datetime.now().strftime('%H:%M:%S')}"
                
            except Exception as e:
                progress.progress(100)
                status.error(f"❌ Erro: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)


def render_sidebar():
    """Render sidebar."""
    with st.sidebar:
        st.title("⚙️ CONFIGURAÇÕES")
        
        st.divider()
        
        st.markdown("### 📚 Atalhos Rápidos")
        
        if st.button("📂 Abrir biblioteca padrão (Teologia)", use_container_width=True):
            try:
                subprocess.Popen(f'explorer "{DEFAULT_LIBRARY_ROOT}"', shell=True)
                st.success("✅ Abrindo Explorer...")
            except Exception as e:
                st.error(f"❌ Erro: {str(e)}")
        
        if st.button("🏠 Abrir pasta do projeto", use_container_width=True):
            try:
                subprocess.Popen(f'explorer "{ROOT_DIR}"', shell=True)
                st.success("✅ Abrindo Explorer...")
            except Exception as e:
                st.error(f"❌ Erro: {str(e)}")
        
        st.divider()
        
        st.markdown("### 💡 DICAS")
        st.markdown("""
        **Fluxo Recomendado:**
        
        1. ✅ **Organizar com Teste**
           - Ative "Pesquisa Web"
           - Mantenha "Modo de Teste" ligado
           - Verifique o relatório
        
        2. ✅ **Remover Duplicados**
           - Use "Modo de Teste" primeiro
           - Verifique o que será removido
           - Execute de verdade
        
        3. ✅ **Gerar Catálogo**
           - Planilha com filtros prontos
           - Use Excel para consultas rápidas
        
        **Seleção de Pasta:**
        - Use o dropdown para escolher pastas rápidas
        - Ou digite o caminho completo
        - Clique no 🔍 para ver no Explorer
        """)
        
        st.divider()
        
        if st.session_state.last_action:
            st.caption(f"⏱️ Última ação:\n{st.session_state.last_action}")
        
        st.caption(
            "**TEOliv** v2.0\n"
            "Organizador Inteligente de Bibliotecas Teológicas\n"
            "Streamlit | Python 3.9+"
        )


def main():
    """Main application."""
    inject_styles()
    render_header()
    render_sidebar()
    
    # Sections
    st.markdown("---")
    st.markdown("## 🚀 O QUE VOCÊ PODE FAZER:")
    
    organizer_section()
    duplicates_section()
    catalog_section()
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <center>
        <small>
        TEOliv © 2025 | Organizador de Bibliotecas Teológicas
        <br>
        Desenvolvido para classificar e gerenciar coleções de livros teológicos com precisão
        </small>
        </center>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
