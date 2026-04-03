"""
TEOliv - Theological Library Organizer
Clean and Intuitive Interface
"""
import streamlit as st
import subprocess
import logging
from pathlib import Path
from datetime import datetime
import ctypes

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


def bring_window_to_front():
    """Bring current window to front so dialogs appear on top."""
    try:
        # Get current window handle
        hwnd = ctypes.windll.kernel32.GetConsoleWindow()
        if hwnd != 0:
            # Bring to front
            ctypes.windll.user32.SetForegroundWindow(hwnd)
            # Maximize if minimized
            ctypes.windll.user32.ShowWindow(hwnd, 5)  # 5 = SW_SHOW
    except Exception:
        pass  # Silently fail on non-Windows


def test_drive_access():
    """Test which drives are accessible."""
    import string
    import os
    
    drives = {}
    for letter in string.ascii_uppercase:
        drive_path = f"{letter}:\\"
        try:
            # Try to list directory
            os.listdir(drive_path)
            drives[letter] = "✓ Acessível"
        except Exception as e:
            drives[letter] = f"✗ Erro: {str(e)[:30]}"
    
    return drives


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


def open_folder_in_explorer(folder_path: str) -> bool:
    """Open folder in Windows Explorer and bring it to front."""
    try:
        clean_path = folder_path.strip() if folder_path else ""
        if not clean_path:
            return False
            
        path = Path(clean_path).expanduser().resolve()
        
        # Verify path exists
        if not path.exists():
            return False
        
        # Use start command with quoted path to handle spaces and special chars
        subprocess.Popen(
            ['cmd', '/c', f'start explorer.exe "{path}"'],
            shell=False
        )
        return True
    except Exception:
        return False


def check_path_status(path_str: str) -> tuple[bool, str]:
    """Check if path exists and return detailed status."""
    if not path_str or not path_str.strip():
        return False, "Caminho vazio"
    
    clean_path = path_str.strip()
    
    try:
        # Try as-is first
        p = Path(clean_path)
        if p.exists():
            return True, f"✓ Existe: {p.resolve()}"
        
        # Try with expanduser
        p = Path(clean_path).expanduser()
        if p.exists():
            return True, f"✓ Existe: {p.resolve()}"
        
        # Try with expanduser and resolve
        p = Path(clean_path).expanduser().resolve()
        if p.exists():
            return True, f"✓ Existe: {p}"
        
        # Check if parent exists (helps diagnose)
        parent = p.parent
        if parent.exists():
            return False, f"❌ Pasta específica não encontrada.\nPasta pai existe: {parent}"
        
        # Check if drive exists
        if len(clean_path) >= 2 and clean_path[1] == ':':
            drive = clean_path[0] + ':'
            drive_path = Path(drive)
            if not drive_path.exists():
                return False, f"❌ Drive '{drive}' não está disponível/conectado"
        
        return False, f"❌ Caminho não encontrado:\n{p}"
    
    except Exception as e:
        return False, f"❌ Erro ao acessar: {str(e)}"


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
            try:
                # Bring window to front before showing dialog
                bring_window_to_front()
                
                # Use PowerShell with UTF-8 encoding to handle accented characters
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
                    encoding='utf-8',  # Explicitly use UTF-8
                    timeout=60
                )
                selected_path = result.stdout.strip()
                
                if selected_path:
                    st.session_state[f"{key_base}_selected"] = selected_path
                    st.rerun()
                else:
                    st.info("Nenhuma pasta selecionada")
            except subprocess.TimeoutExpired:
                st.error("❌ Timeout ao abrir seletor de pasta. Tente novamente.")
            except Exception as e:
                st.error(f"❌ Erro: {str(e)}")
    
    return folder_path.strip()


def organizer_section():
    """Organize and classify books."""
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("📁 Organizar Livros")
    
    st.markdown("""
    Classifica seus livros pela estrutura teológica e os move para as pastas corretas.
    **Começe com TESTE para ver o relatório antes de executar de verdade.**
    """)
    
    st.info("""
    📝 **Digite o caminho:** Ex: `C:\\Meus Documentos\\Livros` ou `C:\\Downloads`
    
    Os campos já têm um valor padrão, mas você pode mudar para qualquer pasta que exista no seu PC.
    """)
    
    # Folder selection
    source = folder_input("📂 Pasta com os livros", "org_source")
    target = folder_input("📂 Pasta para guardar organizados", "org_target")
    
    # Options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        mode = st.radio(
            "Modo",
            options=["🔍 Teste", "⚡ Executar"],
            horizontal=False,
            key="org_mode"
        )
        dry_run = (mode == "🔍 Teste")
    
    with col2:
        research = st.checkbox(
            "🌐 Pesquisa Web\n(Mais preciso, mais lento)",
            value=True,
            key="org_research"
        )
    
    with col3:
        scope = st.selectbox(
            "Processamento",
            ["outside_canonical", "all_recursive"],
            format_func=lambda x: "Fora da estrutura" if x == "outside_canonical" else "Tudo",
            key="org_scope"
        )
    
    # Warning if not test mode
    if mode == "⚡ Executar":
        st.warning("🚨 Isso vai MOVER os arquivos. Você executou o TESTE primeiro?")
    
    # Execute button
    if st.button("▶️ Começar", use_container_width=True, type="primary", key="org_run"):
        source_clean = source.strip()
        target_clean = target.strip()
        
        # Check source path
        source_exists, source_status = check_path_status(source_clean)
        
        if not source_exists:
            st.error(f"""
❌ **Problema com a pasta de origem**

**Status:** {source_status}

**Caminho digitado:**
```
{source_clean}
```

**Soluções:**
1. ✓ Se usar Drive de Rede (G:, Z:, etc):
   - Verifique se a unidade está conectada/montada
   - Verifique permissões de acesso
   - Tente abrir manualmente no Explorer

2. ✓ Se usar caminho local (C:, D:, etc):
   - Clique no botão 📂 para selecionar a pasta existente
   - Verifique a digitação (espaços, acentos, barras)

3. ✓ Tente com uma pasta conhecida:
   - C:\\Downloads
   - C:\\Users\\{Path.home().name}\\Documents
            """)
            st.stop()
        
        source_path = Path(source_clean).expanduser().resolve()
        target_path = Path(target_clean).expanduser().resolve()
        
        if not target_path.exists():
            st.warning(f"⚠️ Pasta de destino não existe. Criando: {target_path}")
            try:
                target_path.mkdir(parents=True, exist_ok=True)
                st.success(f"✓ Pasta criada com sucesso!")
            except Exception as e:
                st.error(f"""
❌ **Erro ao criar pasta de destino**

Caminho: {target_path}

Erro: {str(e)}

**Possíveis causas:**
- Drive de rede desconectado
- Permissões insuficientes
- Caminho muito longo (>260 caracteres)
- Caracteres inválidos no caminho
                """)
                st.stop()
        
        try:
            with st.spinner(f"{'Simulando...' if dry_run else 'Movendo arquivos...'}"):
                process_files = _import_process_files()
                report = process_files(
                    source_dir=source_path,
                    target_root=target_path,
                    dry_run=dry_run,
                    research_enabled=research,
                    scope_mode=scope,
                )
            
            st.success(f"✅ Concluído!")
        except Exception as e:
            st.error(f"❌ Erro: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)


def duplicates_section():
    """Find and manage duplicates."""
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("🔍 Remover Duplicados")
    
    st.markdown("""
    Encontra e remove arquivos duplicados (mesmo conteúdo ou extensões diferentes).
    """)
    
    # Folder selection
    root = folder_input("📂 Biblioteca para verificar", "dup_root")
    
    # Options
    col1, col2 = st.columns(2)
    
    with col1:
        mode = st.radio(
            "O que fazer",
            options=["🔍 Teste", "📦 Mover para 99_DUP", "💀 Deletar"],
            horizontal=False,
            key="dup_mode"
        )
        dry_run = (mode == "🔍 Teste")
        delete = (mode == "💀 Deletar")
    
    with col2:
        st.write("")  # spacing
    
    # Warning
    if mode == "💀 Deletar":
        st.error("🚨 CUIDADO: Vai DELETAR PERMANENTEMENTE! Fez teste primeiro?")
    
    # Execute button
    if st.button("▶️ Começar", use_container_width=True, type="primary", key="dup_run"):
        root_path = Path(root).expanduser()
        
        if not root_path.exists():
            st.error(f"❌ Pasta não existe:\n**{root_path}**")
            st.stop()
        
        try:
            with st.spinner(f"Procurando duplicados..."):
                process_duplicates = _import_process_duplicates()
                report = process_duplicates(root_path, dry_run=dry_run, delete=delete)
            
            st.success(f"✅ Concluído!")
        except Exception as e:
            st.error(f"❌ Erro: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)


def catalog_section():
    """Generate Excel catalog."""
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("📊 Gerar Catálogo Excel")
    
    st.markdown("""
    Cria uma planilha com todos os livros para consulta rápida com filtros.
    """)
    
    # Folder selection
    root = folder_input("📂 Biblioteca para catalogar", "cat_root")
    
    # Execute button
    if st.button("▶️ Gerar Catálogo", use_container_width=True, type="primary", key="cat_run"):
        root_path = Path(root).expanduser()
        
        if not root_path.exists():
            st.error(f"❌ Pasta não existe:\n**{root_path}**")
            st.stop()
        
        try:
            with st.spinner("Gerando catálogo..."):
                create_catalog_xlsx = _import_create_catalog()
                report = create_catalog_xlsx(library_root=root_path, output_root=root_path)
            
            st.success(f"✅ Concluído! Arquivo: {report.name}")
        except Exception as e:
            st.error(f"❌ Erro: {str(e)}")
    
    st.markdown('</div>', unsafe_allow_html=True)


def main():
    """Main application."""
    # Initialize session state
    if "last_action" not in st.session_state:
        st.session_state.last_action = None
    
    inject_styles()
    render_header()
    
    # Sections
    organizer_section()
    duplicates_section()
    catalog_section()
    
    # Sidebar
    with st.sidebar:
        st.header("💡 Como Começar")
        
        st.markdown("""
        **1️⃣ Digite o caminho da pasta**
        - Exemplo: `C:\\Users\\Seu Nome\\Documents`
        - Ou: `C:\\Minhas Pastas\\Teologia`
        
        **2️⃣ Clique 📂 para abrir no Explorer**
        - Confirma se a pasta existe
        - Você vê o conteúdo
        
        **3️⃣ Escolha o modo**
        - 🔍 Teste: vê o relatório
        - ⚡ Real: executa de verdade
        
        **4️⃣ Clique ▶️ Começar**
        
        **💡 Dica:** Comece com a pasta de Downloads ou Documents!
        """)
        
        st.divider()
        st.caption("TEOliv v2.0 | Streamlit | Python 3.9+")


if __name__ == "__main__":
    main()
