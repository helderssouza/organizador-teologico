"""
OLIVETE - Organizador de Livros Eletrônicos Teológicos
Design Premium com Paleta Corporativa Elegante + Funcionalidade Completa
"""

import streamlit as st
import subprocess
import logging
import os
import time
from pathlib import Path
from datetime import datetime
import ctypes
import tkinter as tk
from tkinter import filedialog
from PIL import Image

# ===== CONFIGURAÇÃO DE PÁGINA =====
st.set_page_config(
    page_title="OLIVETE",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get help": "https://github.com",
        "Report a bug": "https://github.com",
        "About": "OLIVETE v2.0 - Organizador de Livros Eletrônicos Teológicos"
    }
)

# Import app config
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


# ===== FUNÇÕES AUXILIARES =====
def bring_window_to_front():
    """Minimize current window so dialogs appear on top."""
    try:
        import win32gui
        import win32con
        # Get all windows and minimize Streamlit if open
        def callback(hwnd, extra):
            try:
                if "streamlit" in win32gui.GetWindowText(hwnd).lower():
                    win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
            except:
                pass
        win32gui.EnumWindows(callback, None)
    except:
        # Fallback: simple console window management
        try:
            hwnd = ctypes.windll.kernel32.GetConsoleWindow()
            if hwnd:
                ctypes.windll.user32.ShowWindow(hwnd, 6)  # SW_MINIMIZE
        except:
            pass


def check_path_status(path_str: str) -> tuple[bool, str]:
    """Check if path exists and return detailed status."""
    if not path_str or not path_str.strip():
        return False, "Caminho vazio"
    
    clean_path = path_str.strip()
    
    try:
        p = Path(clean_path)
        if p.exists():
            return True, f"✓ Existe: {p.resolve()}"
        
        p = Path(clean_path).expanduser()
        if p.exists():
            return True, f"✓ Existe: {p.resolve()}"
        
        p = Path(clean_path).expanduser().resolve()
        if p.exists():
            return True, f"✓ Existe: {p}"
        
        parent = p.parent
        if parent.exists():
            return False, f"❌ Pasta específica não encontrada.\nPasta pai existe: {parent}"
        
        if len(clean_path) >= 2 and clean_path[1] == ':':
            drive = clean_path[0] + ':'
            drive_path = Path(drive)
            if not drive_path.exists():
                return False, f"❌ Drive '{drive}' não está disponível/conectado"
        
        return False, f"❌ Caminho não encontrado:\n{p}"
    
    except Exception as e:
        return False, f"❌ Erro ao acessar: {str(e)}"


def folder_input(label: str, key_base: str) -> str:
    """Folder input with button to open dialog that appears in foreground."""
    default_path = DEFAULT_LIBRARY_ROOT if DEFAULT_LIBRARY_ROOT.exists() else ROOT_DIR
    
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
        if st.button("📂", key=f"{key_base}_btn", help="Clique para selecionar uma pasta"):
            try:
                # Usar tkinter para abrir diálogo (aparece sempre à frente)
                root = tk.Tk()
                root.withdraw()  # Ocultar a janela principal
                root.attributes('-topmost', True)  # Colocar no topo
                
                selected_path = filedialog.askdirectory(
                    title="Selecione uma pasta",
                    initialdir=str(DEFAULT_LIBRARY_ROOT) if DEFAULT_LIBRARY_ROOT.exists() else str(ROOT_DIR)
                )
                
                root.destroy()
                
                if selected_path:
                    st.session_state[f"{key_base}_selected"] = selected_path
                    st.rerun()
                else:
                    st.info("Nenhuma pasta selecionada")
            except Exception as e:
                st.error(f"❌ Erro ao abrir seletor de pasta: {str(e)}")
    
    return folder_path.strip()

# ===== PALETA DE CORES OLIVETE =====
COLORS = {
    "green_dark": "#003322",      # Verde Profundo
    "green_light": "#004d33",     # Verde Claro
    "sand": "#F4F1EA",            # Areia Clara
    "graphite": "#333333",        # Grafite
    "gold": "#C4A76D",            # Ouro Suave
    "gold_light": "#d4941f",      # Ouro Claro
    "bg_light": "#F9F7F3",        # Fundo Claro
}

# ===== CSS CUSTOMIZADO PARA TEMA PREMIUM =====
def inject_custom_css():
    """Injeta CSS customizado para estilo OLIVETE premium"""
    st.markdown(f"""
    <style>
        /* ===== VARIÁVEIS DE COR ===== */
        :root {{
            --olivete-green: {COLORS['green_dark']};
            --olivete-sand: {COLORS['sand']};
            --olivete-gold: {COLORS['gold']};
            --olivete-graphite: {COLORS['graphite']};
        }}
        
        /* ===== FUNDO E CORPO ===== */
        html, body, [data-testid="stAppViewContainer"] {{
            background: linear-gradient(135deg, {COLORS['sand']} 0%, {COLORS['bg_light']} 100%);
        }}
        
        /* ===== SIDEBAR ===== */
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, {COLORS['green_dark']} 0%, #002919 100%) !important;
            box-shadow: 4px 0 20px rgba(0, 0, 0, 0.15);
        }}
        
        /* TODOS os textos do sidebar em branco */
        [data-testid="stSidebar"] {{
            color: white !important;
        }}
        
        [data-testid="stSidebar"] * {{
            color: white !important;
        }}
        
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
            color: white !important;
        }}
        
        [data-testid="stSidebar"] label {{
            color: white !important;
        }}
        
        [data-testid="stSidebar"] .stRadio label {{
            color: white !important;
        }}
        
        [data-testid="stSidebar"] .stCheckbox span {{
            color: white !important;
        }}
        
        [data-testid="stSidebar"] p {{
            color: white !important;
        }}
        
        [data-testid="stSidebar"] span {{
            color: white !important;
        }}
        
        /* ===== HEADER CUSTOMIZADO ===== */
        [data-testid="stHeader"] {{
            background: white;
            box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
            border-bottom: 1px solid #f0eBE0;
        }}
        
        /* ===== BOTÕES PRIMÁRIOS ===== */
        .stButton > button {{
            background: linear-gradient(135deg, {COLORS['gold']} 0%, {COLORS['gold_light']} 100%);
            color: white;
            border: none;
            border-radius: 8px;
            font-weight: 600;
            padding: 12px 24px;
            box-shadow: 0 4px 15px rgba({int(COLORS['gold'][1:3], 16)}, {int(COLORS['gold'][3:5], 16)}, {int(COLORS['gold'][5:7], 16)}, 0.3);
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .stButton > button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba({int(COLORS['gold'][1:3], 16)}, {int(COLORS['gold'][3:5], 16)}, {int(COLORS['gold'][5:7], 16)}, 0.4);
        }}
        
        /* ===== ABAS ===== */
        .stTabs [data-baseweb="tab-list"] {{
            border-bottom: 2px solid #e0e0e0;
        }}
        
        .stTabs [role="tablist"] [role="tab"] {{
            color: {COLORS['graphite']} !important;
            font-weight: 500;
        }}
        
        .stTabs [role="tablist"] [role="tab"][aria-selected="true"] {{
            color: {COLORS['green_dark']} !important;
            border-bottom: 3px solid {COLORS['gold']} !important;
        }}
        
        /* ===== CARDS COM SOMBRA ELEGANTE ===== */
        [data-testid="stMetricValue"] {{
            color: {COLORS['green_dark']};
            font-size: 42px;
            font-weight: 700;
        }}
        
        /* ===== LABELS E INPUTS ===== */
        [data-testid="stTextInput"] label,
        [data-testid="stNumberInput"] label,
        [data-testid="stSelectbox"] label,
        [data-testid="stCheckbox"] label,
        [data-testid="stRadio"] label {{
            color: {COLORS['graphite']};
            font-weight: 500;
        }}
        
        .stTextInput input,
        .stNumberInput input {{
            color: {COLORS['graphite']};
            background: white;
            border: 2px solid #d0c8bd;
            border-radius: 8px;
        }}
        
        .stTextInput input:focus,
        .stNumberInput input:focus {{
            border-color: {COLORS['gold']};
        }}
        
        /* ===== SELECTBOX E DROPDOWS ===== */
        .stSelectbox {{
            border-radius: 8px;
        }}
        
        /* ===== CHECKBOXES E RADIO ===== */
        .stCheckbox span,
        .stRadio span {{
            color: {COLORS['graphite']};
            font-weight: 500;
        }}
        
        /* ===== PROGRESS BAR ===== */
        .stProgress > div > div > div > div {{
            background: linear-gradient(90deg, {COLORS['gold']} 0%, {COLORS['gold_light']} 100%);
            border-radius: 4px;
        }}
        
        /* ===== EXPANSORES ===== */
        .streamlit-expanderHeader {{
            background: {COLORS['bg_light']};
            border-radius: 8px;
            margin: 10px 0;
            color: {COLORS['graphite']};
        }}
        
        .streamlit-expanderHeader p {{
            color: {COLORS['graphite']};
        }}
        
        /* ===== TEXTO PADRÃO (sem forçar globalmente) ===== */
        p {{
            color: {COLORS['graphite']};
        }}
        
        /* ===== MARKDOWN E INFO BOXES ===== */
        .streamlit-expanderContent p {{
            color: {COLORS['graphite']};
        }}
        
        /* ===== SCROLLBAR ===== */
        ::-webkit-scrollbar {{
            width: 8px;
        }}
        
        ::-webkit-scrollbar-track {{
            background: transparent;
        }}
        
        ::-webkit-scrollbar-thumb {{
            background: rgba(0, 51, 34, 0.2);
            border-radius: 4px;
        }}
        
        ::-webkit-scrollbar-thumb:hover {{
            background: rgba(0, 51, 34, 0.4);
        }}
        
        /* ===== TÍTULOS E TEXTOS ===== */
        h1 {{
            color: {COLORS['green_dark']};
            font-weight: 700;
            border-bottom: 3px solid {COLORS['gold']};
            padding-bottom: 10px;
            margin-bottom: 20px;
        }}
        
        h2, h3 {{
            color: {COLORS['graphite']};
            font-weight: 700;
        }}
        
        /* ===== DIVIDER ===== */
        hr {{
            border-color: {COLORS['gold']};
            border-top: 2px solid {COLORS['gold']};
            margin: 30px 0;
        }}
        
        /* ===== TOOLTIPS E HELP TEXT ===== */
        [title] {{
            background-color: #333 !important;
            color: white !important;
        }}
        
        /* Tooltip text color - force white */
        [title],
        [data-tooltip],
        [role="tooltip"],
        .tooltip,
        .popper[data-popper-placement] {{
            color: white !important;
        }}
        
        /* Streamlit popover com help text */
        div[role="tooltip"] {{
            color: white !important;
            background-color: #333 !important;
        }}
        
        div[role="tooltip"] * {{
            color: white !important;
        }}
        
        /* Qualquer texto dentro de tooltips */
        [title] span,
        [role="tooltip"] span,
        .popper span {{
            color: white !important;
        }}
        
        /* ===== IMAGENS (LOGO) ===== */
        img {{
            background-color: {COLORS['sand']} !important;
            background: {COLORS['sand']} !important;
        }}
        
        /* Remove transparency from images */
        [data-testid="stImage"] img {{
            background-color: {COLORS['sand']} !important;
            background: {COLORS['sand']} !important;
        }}
        
        /* Image container */
        [data-testid="stImage"] {{
            background-color: {COLORS['sand']} !important;
            padding: 8px;
            border-radius: 8px;
        }}
    </style>
    """, unsafe_allow_html=True)


# ===== LOGO HANDLER =====
def load_logo():
    """Carrega a logo e remove transparência, adicionando fundo branco"""
    logo_path = Path("./assets/logos/logo_olivete.png")
    temp_logo_path = Path("./.streamlit_logo_temp.png")
    
    if logo_path.exists():
        try:
            # Abrir a imagem original
            img = Image.open(logo_path)
            
            # Se a imagem tem transparência (RGBA), remover
            if img.mode == 'RGBA':
                # Criar fundo branco com o mesmo tamanho
                background = Image.new('RGB', img.size, (244, 241, 234))  # Areia Clara
                # Colar a imagem com alfa blending
                background.paste(img, mask=img.split()[3])  # Use alpha channel as mask
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Salvar em arquivo temporário
            img.save(temp_logo_path, 'PNG')
            return temp_logo_path
        except Exception as e:
            logger.warning(f"Erro ao processar logo: {e}")
            return logo_path  # Fallback para original
    
    # Se não existir, retorna None (será exibido um ícone padrão)
    return None


# ===== HEADER ELEGANTE =====
def render_header():
    """Renderiza header premium com logo e título"""
    col1, col2 = st.columns([0.8, 0.2])
    
    with col1:
        st.markdown(f"""
        <div style="
            text-align: left; 
            padding-top: 10px;
        ">
            <h1 style="
                margin: 0; 
                font-size: 36px; 
                color: {COLORS['green_dark']};
                border: none;
                padding: 0;
            ">OLIVETE</h1>
            <p style="
                margin: 5px 0 0 0; 
                font-size: 13px; 
                color: {COLORS['graphite']};
                text-transform: uppercase;
                letter-spacing: 1px;
            ">Organizador de Livros Eletrônicos Teológicos</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div style="
            padding-top: 15px;
            text-align: right;
            font-size: 12px;
            color: {COLORS['graphite']};
        ">
            {datetime.now().strftime('%d/%m/%Y<br>%H:%M')}
        </div>
        """, unsafe_allow_html=True)


# ===== SIDEBAR ELEGANTE =====
def render_sidebar():
    """Renderiza sidebar com navegação premium"""
    with st.sidebar:
        # Logo da sidebar
        logo_path = load_logo()
        if logo_path:
            st.image(str(logo_path), use_container_width=True)
        else:
            st.markdown("""
            <div style="
                font-size: 60px; 
                text-align: center;
                padding: 20px 0;
            ">📚</div>
            """, unsafe_allow_html=True)
        
        # Título
        st.markdown(f"""
        <h3 style="
            text-align: center;
            color: white;
            margin: 20px 0 10px 0;
        ">OLIVETE</h3>
        <p style="
            text-align: center;
            color: {COLORS['gold']};
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 30px;
        ">Painel Premium</p>
        """, unsafe_allow_html=True)
        
        st.divider()
        
        # Menu
        st.markdown("### 🏠 Navegação")
        nav_items = {
            "📊 Painel": "painel",
            "📁 Biblioteca": "biblioteca",
            "✨ Classificação": "classificacao",
            "🔍 Duplicados": "duplicados",
            "📋 Relatórios": "relatorios",
        }
        
        selected = st.radio("", options=list(nav_items.keys()), label_visibility="collapsed")
        
        st.divider()
        
        st.markdown("### ⚙️ Informações")
        st.info("**OLIVETE v2.0**\n\nOrganizador Premium de Bibliotecas Teológicas", icon="ℹ️")
        
        st.divider()
        
        st.markdown("### � Como Começar")
        st.markdown("""
        **1️⃣ Digite o caminho da pasta**
        - Exemplo: `C:\\Users\\Seu Nome\\Documents`
        
        **2️⃣ Clique 📂 para selecionar**
        - Abre o seletor de pastas
        
        **3️⃣ Escolha o modo**
        - 🔍 Teste: vê o relatório
        - ⚡ Real: executa
        
        **4️⃣ Clique ▶️ para começar**
        
        💡 **Dica:** Comece com Downloads!
        """)
        
        st.divider()
        
        st.markdown("### 📞 Suporte")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("GitHub", use_container_width=True):
                st.toast("Link do repositório", icon="✅")
        with col2:
            if st.button("Documentação", use_container_width=True):
                st.toast("Documentação carregada", icon="✅")
        
        st.caption("TEOliv v2.0 | Streamlit | Python 3.9+")


# ===== HERO SECTION =====
def render_hero():
    """Renderiza seção hero elegante"""
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, {COLORS['green_dark']} 0%, {COLORS['green_light']} 100%);
        color: white;
        padding: 50px 40px;
        border-radius: 16px;
        margin-bottom: 40px;
        box-shadow: 0 8px 32px rgba(0, 51, 34, 0.15);
        position: relative;
        overflow: hidden;
    ">
        <h2 style="
            font-size: 36px;
            margin: 0 0 12px 0;
            line-height: 1.3;
            border: none;
        ">Organize, classifique e consulte sua biblioteca teológica digital</h2>
        <p style="
            font-size: 16px;
            opacity: 0.95;
            max-width: 500px;
            line-height: 1.7;
            margin: 0;
            color: white;
        ">Uma solução completa para gerenciar sua coleção de livros eletrônicos com inteligência, elegância e eficiência.</p>
    </div>
    """, unsafe_allow_html=True)


# ===== CARDS DE STATUS =====
def render_status_cards():
    """Renderiza cards com métricas dinâmicas da biblioteca"""
    st.markdown(f"### <span style='color: {COLORS['graphite']};'>📊 Status da Biblioteca</span>", unsafe_allow_html=True)
    
    # Calcular métricas dinamicamente
    library_path = DEFAULT_LIBRARY_ROOT
    
    # Total de arquivos de livros
    total_files = 0
    if library_path.exists():
        for ext in ['.pdf', '.epub', '.mobi', '.txt', '.doc', '.docx']:
            total_files += len(list(library_path.rglob(f'*{ext}')))
    
    # Categorias (pastas diretas)
    categories = 0
    if library_path.exists():
        categories = len([d for d in library_path.iterdir() if d.is_dir()])
    
    # Arquivos duplicados (mesmo nome em pastas diferentes ou mesmo hash)
    duplicados = 0
    if library_path.exists():
        from collections import Counter
        filenames = []
        for file in library_path.rglob('*'):
            if file.is_file():
                filenames.append(file.name)
        name_counts = Counter(filenames)
        duplicados = sum(count - 1 for count in name_counts.values() if count > 1)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="Total de Livros",
            value=str(total_files),
            label_visibility="visible"
        )
        st.markdown(f"<small style='color: {COLORS['graphite']};'>Livros organizados</small>", unsafe_allow_html=True)
    
    with col2:
        st.metric(
            label="Categorias Detectadas",
            value=str(categories),
            label_visibility="visible"
        )
        st.markdown(f"<small style='color: {COLORS['graphite']};'>Classificações ativas</small>", unsafe_allow_html=True)
    
    with col3:
        st.metric(
            label="Arquivos Duplicados",
            value=str(duplicados),
            label_visibility="visible"
        )
        st.markdown(f"<small style='color: {COLORS['graphite']};'>Em quarentena</small>", unsafe_allow_html=True)


# ===== SEÇÕES DE OPERAÇÕES =====
def organizer_section():
    """Organize and classify books."""
    st.markdown(f"## <span style='color: {COLORS['graphite']};'>📁 Classificação Automática</span>", unsafe_allow_html=True)
    
    st.markdown("""
    Classifica seus livros pela estrutura teológica e os move para as pastas corretas.
    **Começe com TESTE para ver o relatório antes de executar de verdade.**
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        source = folder_input("📂 Pasta com os livros", "org_source")
    with col2:
        target = folder_input("📂 Pasta para guardar organizados", "org_target")
    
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
            "🌐 Pesquisa Web",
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
    
    if mode == "⚡ Executar":
        st.warning("🚨 Isso vai MOVER os arquivos. Você executou o TESTE primeiro?")
    
    if st.button("▶️ Começar Classificação", use_container_width=True, type="primary", key="org_run"):
        source_clean = source.strip()
        target_clean = target.strip()
        
        source_exists, source_status = check_path_status(source_clean)
        
        if not source_exists:
            st.error(f"❌ **Problema com a pasta de origem**\n\n{source_status}")
            st.stop()
        
        source_path = Path(source_clean).expanduser().resolve()
        target_path = Path(target_clean).expanduser().resolve()
        
        if not target_path.exists():
            st.warning(f"⚠️ Pasta de destino não existe. Criando...")
            try:
                target_path.mkdir(parents=True, exist_ok=True)
                st.success(f"✓ Pasta criada!")
            except Exception as e:
                st.error(f"❌ Erro ao criar pasta: {str(e)}")
                st.stop()
        
        try:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            with st.spinner(f"{'Simulando...' if dry_run else 'Movendo arquivos...'}"):
                status_text.write("⏳ Iniciando...")
                
                process_files = _import_process_files()
                report = process_files(
                    source_dir=source_path,
                    target_root=target_path,
                    dry_run=dry_run,
                    research_enabled=research,
                    scope_mode=scope,
                )
                
                progress_bar.progress(100)
                status_text.write("✅ Concluído!")
            
            st.success("✅ Classificação concluída!")
        except Exception as e:
            st.error(f"❌ Erro: {str(e)}")


def duplicates_section():
    """Find and manage duplicates."""
    st.markdown(f"## <span style='color: {COLORS['graphite']};'>🔍 Detector de Duplicados</span>", unsafe_allow_html=True)
    
    st.markdown("""
    Encontra e remove arquivos duplicados (mesmo conteúdo ou extensões diferentes).
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        root = folder_input("📂 Biblioteca para verificar", "dup_root")
    with col2:
        st.write("")
    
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
        st.write("")
    
    if mode == "💀 Deletar":
        st.error("🚨 CUIDADO: Vai DELETAR PERMANENTEMENTE! Fez teste primeiro?")
    
    if st.button("▶️ Detectar Duplicados", use_container_width=True, type="primary", key="dup_run"):
        root_path = Path(root).expanduser()
        
        if not root_path.exists():
            st.error(f"❌ Pasta não existe:\n**{root_path}**")
            st.stop()
        
        try:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            with st.spinner("Procurando duplicados..."):
                status_text.write("⏳ Analisando biblioteca...")
                
                process_duplicates = _import_process_duplicates()
                report = process_duplicates(root_path, dry_run=dry_run, delete=delete)
                
                progress_bar.progress(100)
                status_text.write("✅ Análise concluída!")
            
            st.success("✅ Detecção de duplicados concluída!")
        except Exception as e:
            st.error(f"❌ Erro: {str(e)}")


def catalog_section():
    """Generate Excel catalog."""
    st.markdown(f"## <span style='color: {COLORS['graphite']};'>📊 Exportar para Excel</span>", unsafe_allow_html=True)
    
    st.markdown("""
    Cria uma planilha com todos os livros para consulta rápida com filtros.
    """)
    
    root = folder_input("📂 Biblioteca para catalogar", "cat_root")
    
    if st.button("▶️ Gerar Catálogo", use_container_width=True, type="primary", key="cat_run"):
        root_path = Path(root).expanduser()
        
        if not root_path.exists():
            st.error(f"❌ Pasta não existe:\n**{root_path}**")
            st.stop()
        
        try:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            with st.spinner("Gerando catálogo..."):
                status_text.write("⏳ Processando biblioteca...")
                
                create_catalog_xlsx = _import_create_catalog()
                report = create_catalog_xlsx(library_root=root_path, output_root=root_path)
                
                progress_bar.progress(100)
                status_text.write("✅ Catálogo gerado!")
            
            st.success(f"✅ Concluído! Arquivo: **{report.name}**")
        except Exception as e:
            st.error(f"❌ Erro: {str(e)}")


def render_operations():
    """Renderiza operações com abas funcionais"""
    st.markdown("---")
    st.markdown(f"### <span style='color: {COLORS['graphite']};'>⚡ Operações Principais</span>", unsafe_allow_html=True)
    
    # Create three tabs for operations
    tab1, tab2, tab3 = st.tabs(["📁 Classificação", "🔍 Duplicados", "📊 Excel"])
    
    with tab1:
        organizer_section()
    
    with tab2:
        duplicates_section()
    
    with tab3:
        catalog_section()


# ===== FOOTER =====
def render_footer():
    """Renderiza footer premium"""
    st.markdown("---")
    st.markdown(f"""
    <div style="
        text-align: center;
        color: {COLORS['graphite']};
        font-size: 12px;
        padding: 20px 0;
        opacity: 0.8;
    ">
        <p>OLIVETE v2.0 | Organizador de Bibliotecas Teológicas</p>
        <p>Desenvolvido com ❤️ | <a href="#">GitHub</a> | <a href="#">Documentação</a></p>
    </div>
    """, unsafe_allow_html=True)


# ===== APLICAÇÃO PRINCIPAL =====
def main():
    """Função principal da aplicação"""
    # Injetar CSS customizado
    inject_custom_css()
    
    # Renderizar componentes
    render_header()
    render_sidebar()
    
    # Container principal
    container = st.container()
    
    with container:
        render_hero()
        render_status_cards()
        render_operations()
        render_footer()


if __name__ == "__main__":
    main()
