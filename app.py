from __future__ import annotations

import io
import logging
import sys
from contextlib import contextmanager
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
XLSX_LIB = ROOT_DIR / "xlsx_lib"
if str(XLSX_LIB) not in sys.path:
    sys.path.insert(0, str(XLSX_LIB))

import streamlit as st

from app_config import APP_DESCRIPTION, APP_NAME, APP_TAGLINE
from deduplicar_teologia import process_duplicates
from gerar_catalogo_xlsx import create_catalog_xlsx
from organizador_teologico import process_files


DEFAULT_LIBRARY_ROOT = ROOT_DIR / "Teologia"


@contextmanager
def capture_logs(logger_names: list[str]):
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("%(levelname)s | %(message)s"))
    attached = []
    previous_levels = {}

    for name in logger_names:
        logger = logging.getLogger(name)
        previous_levels[name] = logger.level
        logger.setLevel(logging.INFO)
        logger.addHandler(handler)
        attached.append(logger)

    try:
        yield stream
    finally:
        for logger in attached:
            logger.removeHandler(handler)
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
            .metric-card {
                background: #f7f3ea;
                border: 1px solid #e4d7bf;
                padding: 1rem 1.1rem;
                border-radius: 18px;
            }
            .small-note {
                color: #5b6570;
                font-size: 0.92rem;
            }
            div[data-testid="stCodeBlock"] pre {
                max-height: 420px;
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


def summarize_library(root: Path) -> tuple[int, int, int]:
    active_files = [
        path
        for path in root.rglob("*")
        if path.is_file() and path.suffix.lower() in {".pdf", ".docx", ".doc", ".epub", ".mobi", ".txt", ".rtf"}
        and "99_DUPLICADOS" not in path.parts
    ]
    quarantine_files = [
        path
        for path in root.rglob("*")
        if path.is_file() and path.suffix.lower() in {".pdf", ".docx", ".doc", ".epub", ".mobi", ".txt", ".rtf"}
        and "99_DUPLICADOS" in path.parts
    ]
    reports = list(root.glob("relatorio_*"))
    return len(active_files), len(quarantine_files), len(reports)


def render_metrics(root: Path) -> None:
    active_total, quarantine_total, reports_total = summarize_library(root)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Arquivos ativos", active_total)
        st.markdown("</div>", unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Em quarentena", quarantine_total)
        st.markdown("</div>", unsafe_allow_html=True)
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Relatórios gerados", reports_total)
        st.markdown("</div>", unsafe_allow_html=True)


def run_organizer(source_dir: Path, target_dir: Path, dry_run: bool, research: bool, scope_mode: str) -> tuple[Path, str]:
    with capture_logs(["organizador_teologico"]) as stream:
        report_path = process_files(
            source_dir=source_dir,
            target_root=target_dir,
            dry_run=dry_run,
            research_enabled=research,
            scope_mode=scope_mode,
        )
    return report_path, stream.getvalue()


def run_deduplicator(root_dir: Path, dry_run: bool, delete_mode: bool) -> tuple[Path, str]:
    with capture_logs(["deduplicar_teologia"]) as stream:
        report_path = process_duplicates(root=root_dir, dry_run=dry_run, delete=delete_mode)
    return report_path, stream.getvalue()


def run_catalog(root_dir: Path) -> tuple[Path, str]:
    with capture_logs(["catalogo_teologico"]) as stream:
        logging.getLogger("catalogo_teologico").info("Gerando catalogo final em Excel...")
        report_path = create_catalog_xlsx(output_root=root_dir)
        logging.getLogger("catalogo_teologico").info("Catalogo salvo em %s", report_path)
    return report_path, stream.getvalue()


def organizer_tab() -> None:
    st.subheader("Classificação e organização")
    st.caption("Organiza livros pela estrutura teológica, cria pastas e gera relatório CSV.")

    with st.form("organizer_form"):
        col1, col2 = st.columns(2)
        with col1:
            source = st.text_input("Pasta de origem", value=str(DEFAULT_LIBRARY_ROOT))
            dry_run = st.checkbox("Modo de teste", value=True)
        with col2:
            target = st.text_input("Pasta de destino", value=str(DEFAULT_LIBRARY_ROOT))
            research = st.checkbox("Usar pesquisa web quando necessário", value=False)

        scope_mode = st.selectbox(
            "Escopo",
            options=["outside_canonical", "all_recursive"],
            format_func=lambda value: "Somente fora da estrutura canônica" if value == "outside_canonical" else "Reprocessar toda a árvore",
        )
        submitted = st.form_submit_button("Executar organização", use_container_width=True)

    if submitted:
        source_dir = Path(source).expanduser()
        target_dir = Path(target).expanduser()
        if not source_dir.exists():
            st.error(f"A pasta de origem não existe: {source_dir}")
            return
        with st.spinner("Organizando biblioteca..."):
            report_path, logs = run_organizer(source_dir, target_dir, dry_run, research, scope_mode)
        st.success(f"Processo concluído. Relatório: {report_path}")
        st.code(logs or "Sem logs.", language="text")


def duplicates_tab() -> None:
    st.subheader("Duplicados")
    st.caption("Encontra arquivos iguais por hash e também o mesmo livro em extensões diferentes.")

    with st.form("duplicates_form"):
        root = st.text_input("Raiz da biblioteca", value=str(DEFAULT_LIBRARY_ROOT))
        dry_run = st.checkbox("Modo de teste", value=True)
        delete_mode = st.checkbox("Excluir definitivamente", value=False)
        st.markdown(
            '<p class="small-note">Recomendação: use sem exclusão definitiva para mover os duplicados para <code>99_DUPLICADOS</code>.</p>',
            unsafe_allow_html=True,
        )
        submitted = st.form_submit_button("Executar deduplicação", use_container_width=True)

    if submitted:
        root_dir = Path(root).expanduser()
        if not root_dir.exists():
            st.error(f"A pasta raiz não existe: {root_dir}")
            return
        with st.spinner("Procurando duplicados..."):
            report_path, logs = run_deduplicator(root_dir, dry_run, delete_mode)
        st.success(f"Deduplicação concluída. Relatório: {report_path}")
        st.code(logs or "Sem logs.", language="text")


def catalog_tab() -> None:
    st.subheader("Catálogo Excel")
    st.caption("Gera uma planilha final com filtros, resumos e aba de quarentena.")

    with st.form("catalog_form"):
        root = st.text_input("Pasta da biblioteca", value=str(DEFAULT_LIBRARY_ROOT))
        submitted = st.form_submit_button("Gerar catálogo .xlsx", use_container_width=True)

    if submitted:
        root_dir = Path(root).expanduser()
        if not root_dir.exists():
            st.error(f"A pasta raiz não existe: {root_dir}")
            return
        with st.spinner("Gerando planilha..."):
            report_path, logs = run_catalog(root_dir)
        st.success(f"Catálogo gerado com sucesso: {report_path}")
        st.code(logs or "Sem logs.", language="text")


def main() -> None:
    st.set_page_config(
        page_title=APP_NAME,
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_styles()
    render_header()
    render_metrics(DEFAULT_LIBRARY_ROOT)

    tab1, tab2, tab3 = st.tabs(["Organizar", "Duplicados", "Catálogo Excel"])
    with tab1:
        organizer_tab()
    with tab2:
        duplicates_tab()
    with tab3:
        catalog_tab()

    with st.sidebar:
        st.header(APP_NAME)
        st.write(APP_TAGLINE)
        st.caption("Projeto local para classificação, deduplicação e catalogação de bibliotecas teológicas.")
        st.markdown("**Pasta padrão**")
        st.code(str(DEFAULT_LIBRARY_ROOT), language="text")
        st.markdown("**Dica de busca no Excel**")
        st.write("Use a coluna `Busca_Normalizada` para termos como `justica`, `alianca`, `teologia biblica`.")


if __name__ == "__main__":
    main()
