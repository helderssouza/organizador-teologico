"""
TEOliv - Theological Library Organizer
Complete and functional application with full UI
"""
import streamlit as st
import subprocess
import logging
import ctypesimport timefrom pathlib import Path

# ✅ MUST BE FIRST STREAMLIT COMMAND
st.set_page_config(
    page_title="TEOliv - Organizador Teológico",
    page_icon=":books:",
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
if "selected_folder" not in st.session_state:
    st.session_state.selected_folder = str(DEFAULT_LIBRARY_ROOT)
if "org_source_selected" not in st.session_state:
    st.session_state.org_source_selected = str(DEFAULT_LIBRARY_ROOT)
if "org_target_selected" not in st.session_state:
    st.session_state.org_target_selected = str(DEFAULT_LIBRARY_ROOT)
if "dup_root_selected" not in st.session_state:
    st.session_state.dup_root_selected = str(DEFAULT_LIBRARY_ROOT)
if "cat_root_selected" not in st.session_state:
    st.session_state.cat_root_selected = str(DEFAULT_LIBRARY_ROOT)

# Session state for results
if "org_result" not in st.session_state:
    st.session_state.org_result = None
if "dup_result" not in st.session_state:
    st.session_state.dup_result = None
if "cat_result" not in st.session_state:
    st.session_state.cat_result = None

# Processing states
if "org_processing" not in st.session_state:
    st.session_state.org_processing = False
if "dup_processing" not in st.session_state:
    st.session_state.dup_processing = False
if "cat_processing" not in st.session_state:
    st.session_state.cat_processing = False


def bring_window_to_front():
    """Bring current window to front so dialogs appear on top."""
    try:
        hwnd = ctypes.windll.kernel32.GetConsoleWindow()
        if hwnd != 0:
            ctypes.windll.user32.SetForegroundWindow(hwnd)
            ctypes.windll.user32.ShowWindow(hwnd, 5)  # 5 = SW_SHOW
    except Exception:
        pass  # Silently fail on non-Windows


def open_folder_in_explorer(path: Path):
    """Open folder in Windows Explorer."""
    try:
        expanded_path = path.expanduser()
        if expanded_path.exists():
            subprocess.Popen(rf'explorer /select,"{expanded_path}"')
            st.balloons()  # Visual feedback
        else:
            st.error(f"❌ Pasta não encontrada: {expanded_path}")
    except Exception as e:
        st.error(f"❌ Erro ao abrir pasta: {str(e)}")


def open_file(file_path: str, app: str = "notepad"):
    """Open a file with specified application."""
    try:
        expanded_path = Path(file_path).expanduser()
        if expanded_path.exists():
            if app.lower() == "excel":
                # For Excel, use StartProcess to ensure it opens in Excel
                subprocess.Popen(['cmd', '/c', f'start excel "{expanded_path}"'])
            else:
                subprocess.Popen([app, str(expanded_path)])
            st.balloons()  # Visual feedback
        else:
            st.error(f"❌ Arquivo não encontrado: {expanded_path}")
    except Exception as e:
        st.error(f"❌ Erro ao abrir arquivo: {str(e)}")


def select_folder():
    """Open Windows folder browser dialog and return selected path."""
    try:
        bring_window_to_front()
        time.sleep(0.5)  # Wait for window to come to front before opening dialog
        ps_script = """[System.Reflection.Assembly]::LoadWithPartialName('System.windows.forms') | Out-Null
$folder = New-Object System.Windows.Forms.FolderBrowserDialog
$folder.Description = 'Selecione uma pasta'
$folder.RootFolder = 'MyComputer'
if ($folder.ShowDialog() -eq 'OK') {
    [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
    Write-Output $folder.SelectedPath
}"""
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            encoding='utf-8',
            timeout=60
        )
        selected_path = result.stdout.strip()
        return selected_path if selected_path else None
    except subprocess.TimeoutExpired:
        st.error("❌ Timeout ao abrir seletor de pasta. Tente novamente.")
        return None
    except Exception as e:
        st.error(f"❌ Erro: {str(e)}")
        return None


def inject_styles() -> None:
    """Inject custom CSS styles."""
    st.markdown(
        """
        <style>
            .main .block-container {
                padding-top: 1.5rem;
                padding-bottom: 3rem;
                max-width: 1300px;
            }
            .hero {
                background: linear-gradient(135deg, #143642 0%, #235c6b 45%, #c9a66b 100%);
                color: white;
                padding: 2rem;
                border-radius: 12px;
                box-shadow: 0 8px 20px rgba(20, 54, 66, 0.25);
                margin-bottom: 1.5rem;
            }
            .hero h1 {
                margin: 0;
                font-size: 2.2rem;
                font-weight: bold;
            }
            .hero p {
                margin: 0.5rem 0 0;
                font-size: 0.95rem;
                opacity: 0.95;
            }
            .info-box {
                background: #f0f2f6;
                border-left: 4px solid #235c6b;
                padding: 1rem;
                border-radius: 6px;
                margin: 0.5rem 0;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    """Render application header."""
    st.markdown(
        f"""
        <div class="hero">
            <h1>📚 {APP_NAME}</h1>
            <p><b>{APP_TAGLINE}</b></p>
            <p>{APP_DESCRIPTION}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def organizer_tab():
    """Organize and classify books."""
    st.subheader("📁 Classificação e Organização de Livros")
    st.markdown("Organiza livros pela estrutura teológica, cria pastas e gera relatório CSV.")
    
    # Info box sobre pesquisa web
    st.info(
        """
        **ℹ️ Pesquisa Web:** Quando ativada, busca automaticamente na internet apenas 
        para livros que NÃO foram classificados pelas regras locais. Livros já 
        identificados não são consultados novamente, por isso o processo é rápido.
        """
    )
    
    # Source folder selection
    st.markdown("### 📂 Pasta de Origem")
    col1, col2, col3 = st.columns([3, 0.5, 0.5])
    
    with col1:
        source_path = st.text_input(
            "Selecione a pasta com os livros",
            value=st.session_state.org_source_selected,
            key="org_source",
            help="Pasta contendo os livros a organizar"
        )
    
    with col2:
        if st.button("📂", key="browse_source_org", help="Selecionar pasta"):
            selected = select_folder()
            if selected:
                st.session_state.org_source_selected = selected
                st.rerun()
    
    with col3:
        if st.button("🔍", key="view_source", help="Abrir no Explorer"):
            open_folder_in_explorer(Path(source_path).expanduser())
    
    # Target folder selection
    st.markdown("### 📂 Pasta de Destino")
    col1, col2, col3 = st.columns([3, 0.5, 0.5])
    
    with col1:
        target_path = st.text_input(
            "Pasta onde salvar os livros organizados",
            value=st.session_state.org_target_selected,
            key="org_target",
            help="Será criada a estrutura teológica aqui"
        )
    
    with col2:
        if st.button("📂", key="browse_target_org", help="Selecionar pasta"):
            selected = select_folder()
            if selected:
                st.session_state.org_target_selected = selected
                st.rerun()
    
    with col3:
        if st.button("🔍", key="view_target", help="Abrir no Explorer"):
            open_folder_in_explorer(Path(target_path).expanduser())
    
    # Options
    st.markdown("### ⚙️ Opções")
    col1, col2 = st.columns(2)
    
    with col1:
        dry_run = st.checkbox(
            "🔍 Modo de teste (não altera arquivos)",
            value=True,
            help="Simula o processo sem fazer mudanças reais"
        )
    
    with col2:
        research = st.checkbox(
            "🌐 Pesquisa web para classificação",
            value=False,
            help="Busca automaticamente autores/livros na web"
        )
    
    scope_mode = st.selectbox(
        "Modo de processamento",
        options=["outside_canonical", "all_recursive"],
        format_func=lambda x: "📌 Somente arquivos fora da estrutura" 
                              if x == "outside_canonical" 
                              else "🔄 Reprocessar todos os arquivos",
        help="Define quais arquivos serão processados"
    )
    
    # Execute button
    st.markdown("---")
    if st.button("▶️ EXECUTAR ORGANIZAÇÃO", use_container_width=True, type="primary"):
        source_dir = Path(source_path).expanduser()
        target_dir = Path(target_path).expanduser()
        
        if not source_dir.exists():
            st.error(f"❌ Pasta de origem não existe: {source_dir}")
            return
        
        try:
            target_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            st.error(f"❌ Não foi possível criar pasta de destino: {str(e)}")
            return
        
        # Create progress bar and status
        progress_bar = st.progress(0, text="⏳ 0% - Iniciando...")
        
        try:
            import time
            
            progress_bar.progress(5, text="⏳ 5% - Carregando fontes de pesquisa...")
            time.sleep(0.5)
            
            progress_bar.progress(15, text="⏳ 15% - Analisando estrutura teológica...")
            time.sleep(0.5)
            
            progress_bar.progress(30, text="⏳ 30% - Processando arquivos...")
            
            report_path = process_files(
                source_dir=source_dir,
                target_root=target_dir,
                dry_run=dry_run,
                research_enabled=research,
                scope_mode=scope_mode,
            )
            
            progress_bar.progress(85, text="⏳ 85% - Finalizando...")
            time.sleep(0.5)
            
            progress_bar.progress(100, text="✅ 100% - Concluído!")
            
            # Store result in session state
            st.session_state.org_result = {
                "target_dir": target_dir,
                "report_path": report_path
            }
            
            time.sleep(1)
            st.rerun()
            
        except Exception as e:
            progress_bar.progress(100, text=f"❌ Erro: {str(e)}")
    
    # Processing completed
    if st.session_state.org_result is not None:
        st.success("✅ Processamento concluído!")


def duplicates_tab():
    """Find and manage duplicate files."""
    st.subheader("🔍 Detecção e Remoção de Duplicados")
    st.markdown("Encontra arquivos iguais por hash e também o mesmo livro em extensões diferentes.")
    
    # Folder selection
    st.markdown("### 📂 Raiz da Biblioteca")
    col1, col2, col3 = st.columns([3, 0.5, 0.5])
    
    with col1:
        root_path = st.text_input(
            "Pasta para buscar duplicados",
            value=st.session_state.dup_root_selected,
            key="dup_root",
        )
    
    with col2:
        if st.button("📂", key="browse_root_dup", help="Selecionar pasta"):
            selected = select_folder()
            if selected:
                st.session_state.dup_root_selected = selected
                st.rerun()
    
    with col3:
        if st.button("🔍", key="view_root_dup", help="Abrir no Explorer"):
            open_folder_in_explorer(Path(root_path).expanduser())
    
    # Options
    st.markdown("### ⚙️ Opções")
    col1, col2 = st.columns(2)
    
    with col1:
        dry_run = st.checkbox(
            "🔍 Modo de teste (apenas detecta)",
            value=True,
            key="dup_dry",
            help="Não move ou deleta nada, apenas lista duplicados"
        )
    
    with col2:
        delete_mode = st.checkbox(
            "🗑️ Excluir permanentemente",
            value=False,
            key="dup_delete",
            help="Deleta ao invés de mover para pasta de duplicados"
        )
    
    if delete_mode:
        st.warning("⚠️ **CUIDADO!** Isso vai DELETAR permanentemente os arquivos duplicados! Use Modo de teste primeiro.")
    
    # Execute button
    st.markdown("---")
    if st.button("▶️ EXECUTAR DEDUPLICAÇÃO", use_container_width=True, type="primary"):
        root_dir = Path(root_path).expanduser()
        
        if not root_dir.exists():
            st.error(f"❌ Pasta não existe: {root_dir}")
            return
        
        # Create progress bar and status
        progress_bar = st.progress(0, text="⏳ 0% - Iniciando...")
        
        try:
            import time
            
            progress_bar.progress(10, text="⏳ 10% - Calculando hashes...")
            time.sleep(0.5)
            
            progress_bar.progress(40, text="⏳ 40% - Procurando duplicados...")
            time.sleep(0.5)
            
            report_path = process_duplicates(
                root_dir,
                dry_run=dry_run,
                delete=delete_mode
            )
            
            progress_bar.progress(85, text="⏳ 85% - Finalizando...")
            time.sleep(0.5)
            
            progress_bar.progress(100, text="✅ 100% - Concluído!")
            
            # Store result in session state
            st.session_state.dup_result = {
                "root_dir": root_dir,
                "report_path": report_path
            }
            
            time.sleep(1)
            st.rerun()
            
        except Exception as e:
            progress_bar.progress(100, text=f"❌ Erro: {str(e)}")
    
    # Processing completed
    if st.session_state.dup_result is not None:
        st.success("✅ Processamento concluído!")


def catalog_tab():
    """Generate Excel catalog."""
    st.subheader("📊 Gerar Catálogo Excel")
    st.markdown("Cria uma planilha com filtros, resumos e aba de quarentena.")
    
    # Folder selection
    st.markdown("### 📂 Biblioteca para Catalogar")
    col1, col2, col3 = st.columns([3, 0.5, 0.5])
    
    with col1:
        root_path = st.text_input(
            "Pasta da biblioteca",
            value=st.session_state.cat_root_selected,
            key="cat_root",
        )
    
    with col2:
        if st.button("📂", key="browse_root_cat", help="Selecionar pasta"):
            selected = select_folder()
            if selected:
                st.session_state.cat_root_selected = selected
                st.rerun()
    
    with col3:
        if st.button("🔍", key="view_root_cat", help="Abrir no Explorer"):
            open_folder_in_explorer(Path(root_path).expanduser())
    
    # Info
    st.markdown("### ℹ️ Informações")
    st.info(
        """
        A planilha será salva na pasta raiz com o nome `Catalogo_Biblioteca.xlsx`
        
        **Abas geradas:**
        - 📋 **Completo**: Listagem de todos os livros com filtros
        - 📊 **Resumo**: Estatísticas por categoria
        - ⚠️ **Quarentena**: Arquivos não classificados (99_DUPLICADOS, sem extensão, etc.)
        """
    )
    
    # Execute button
    st.markdown("---")
    if st.button("▶️ GERAR CATÁLOGO", use_container_width=True, type="primary"):
        root_dir = Path(root_path).expanduser()
        
        if not root_dir.exists():
            st.error(f"❌ Pasta não existe: {root_dir}")
            return
        
        # Create progress bar and status
        progress_bar = st.progress(0, text="⏳ 0% - Iniciando...")
        
        try:
            import time
            
            progress_bar.progress(10, text="⏳ 10% - Lendo arquivos...")
            time.sleep(0.5)
            
            progress_bar.progress(40, text="⏳ 40% - Gerando abas...")
            time.sleep(0.5)
            
            report_path = create_catalog_xlsx(
                library_root=root_dir,
                output_root=root_dir
            )
            
            progress_bar.progress(85, text="⏳ 85% - Finalizando...")
            time.sleep(0.5)
            
            progress_bar.progress(100, text="✅ 100% - Concluído!")
            
            # Store result in session state
            st.session_state.cat_result = {
                "root_dir": root_dir,
                "report_path": report_path
            }
            
            time.sleep(1)
            st.rerun()
            
        except Exception as e:
            progress_bar.progress(100, text=f"❌ Erro: {str(e)}")
    
    # Processing completed
    if st.session_state.cat_result is not None:
        st.success("✅ Processamento concluído!")


def settings_sidebar():
    """Render sidebar with settings."""
    with st.sidebar:
        st.title("⚙️ Configurações")
        
        st.markdown("### 📁 Pasta Padrão")
        col1, col2 = st.columns([1, 0.3])
        with col1:
            default_folder = st.text_input(
                "Caminho padrão",
                value=str(DEFAULT_LIBRARY_ROOT),
                key="default_folder_input",
            )
        with col2:
            if st.button("Usar", key="use_default"):
                st.session_state.org_source_selected = default_folder
                st.session_state.org_target_selected = default_folder
                st.session_state.dup_root_selected = default_folder
                st.session_state.cat_root_selected = default_folder
                st.rerun()
        
        st.divider()
        
        st.markdown("### 💡 Dicas de Uso")
        st.markdown(
            """
            **Modo de Teste:**
            Sempre comece com "🔍 Modo de teste" ativado para ver o relatório antes de aplicar mudanças.
            
            **Pesquisa Web:**
            Ativa busca automática para classificar livros não encontrados. Mais lento, mas mais preciso.
            
            **Duplicados:**
            Procura por hash (conteúdo idêntico) e também por nome similar com extensão diferente.
            
            **Catálogo:**
            Gera planilha com todos os livros para referência rápida. Use os filtros do Excel!
            """
        )
        
        st.divider()
        
        st.markdown("### 📊 Atalhos úteis")
        if st.button("Abrir biblioteca padrão", use_container_width=True):
            open_folder_in_explorer(DEFAULT_LIBRARY_ROOT)
        
        if st.button("Abrir pasta de trabalho", use_container_width=True):
            open_folder_in_explorer(ROOT_DIR)
        
        st.divider()
        st.caption(
            "**TEOliv** v1.0  \n"
            "Organizador de Bibliotecas Teológicas  \n"
            "Streamlit | Python 3.9+"
        )


def main() -> None:
    """Main application."""
    inject_styles()
    render_header()
    
    settings_sidebar()
    
    st.markdown("---")
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["📁 Organizar", "🔍 Duplicados", "📊 Catálogo"])
    
    with tab1:
        organizer_tab()
    
    with tab2:
        duplicates_tab()
    
    with tab3:
        catalog_tab()
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <center>
        <small>
        TEOliv © 2025 | Aplicação desenvolvida para organização de bibliotecas teológicas
        </small>
        </center>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
