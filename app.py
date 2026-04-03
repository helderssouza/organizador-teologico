from __future__ import annotations

import io
import logging
import shutil
import sys
import tempfile
import zipfile
from contextlib import contextmanager
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent

# Configure logging early
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

try:
    import streamlit as st
    logger.info("✓ Streamlit imported successfully")
except ImportError as e:
    print(f"ERROR: Failed to import streamlit: {e}")
    print("Please install streamlit: pip install streamlit")
    raise

try:
    from app_config import APP_DESCRIPTION, APP_NAME, APP_TAGLINE
    logger.info("✓ App config imported successfully")
except ImportError as e:
    logger.error(f"Failed to import app_config: {e}")
    raise

try:
    from deduplicar_teologia import process_duplicates
    from gerar_catalogo_xlsx import create_catalog_xlsx
    from organizador_teologico import process_files
    logger.info("✓ Processing modules imported successfully")
except ImportError as e:
    logger.error(f"Failed to import processing modules: {e}")
    raise


SUPPORTED_ARCHIVE_NAME = "biblioteca_teologica_processada.zip"
DEFAULT_LIBRARY_ROOT = ROOT_DIR / "Teologia"
WORKSPACE_INPUT_NAME = "input"
WORKSPACE_OUTPUT_NAME = "output"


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
        if path.is_file()
        and path.suffix.lower() in {".pdf", ".docx", ".doc", ".epub", ".mobi", ".txt", ".rtf"}
        and "99_DUPLICADOS" not in path.parts
    ]
    quarantine_files = [
        path
        for path in root.rglob("*")
        if path.is_file()
        and path.suffix.lower() in {".pdf", ".docx", ".doc", ".epub", ".mobi", ".txt", ".rtf"}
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
        st.metric("Relatorios gerados", reports_total)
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


def run_catalog(root_dir: Path, output_root: Path | None = None) -> tuple[Path, str]:
    with capture_logs(["catalogo_teologico"]) as stream:
        logger = logging.getLogger("catalogo_teologico")
        logger.info("Gerando catalogo final em Excel...")
        report_path = create_catalog_xlsx(library_root=root_dir, output_root=output_root or root_dir)
        logger.info("Catalogo salvo em %s", report_path)
    return report_path, stream.getvalue()


def zip_directory(root_dir: Path) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in root_dir.rglob("*"):
            if path.is_file():
                archive.write(path, arcname=str(path.relative_to(root_dir)))
    buffer.seek(0)
    return buffer.getvalue()


def copy_file_if_exists(source: Path, destination_dir: Path) -> None:
    if source.exists():
        shutil.copy2(source, destination_dir / source.name)


def prepare_uploaded_workspace(uploaded_zip) -> tuple[Path, Path, Path]:
    temp_root = Path(tempfile.mkdtemp(prefix="teoliv_"))
    input_dir = temp_root / WORKSPACE_INPUT_NAME
    output_dir = temp_root / WORKSPACE_OUTPUT_NAME
    input_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    zip_path = temp_root / "uploaded_library.zip"
    zip_path.write_bytes(uploaded_zip.getvalue())

    with zipfile.ZipFile(zip_path, "r") as archive:
        archive.extractall(input_dir)

    return temp_root, input_dir, output_dir


def web_processing_tab() -> None:
    st.subheader("Modo web por upload")
    st.caption("Envie um arquivo .zip com sua biblioteca, processe online e baixe o resultado como .zip.")

    uploaded_zip = st.file_uploader("Biblioteca em .zip", type=["zip"])
    dry_run = st.checkbox("Modo de teste", value=True, key="web_dry_run")
    research = st.checkbox("Usar pesquisa web quando necessario", value=False, key="web_research")

    if st.button("Processar arquivo enviado", use_container_width=True, disabled=uploaded_zip is None):
        if uploaded_zip is None:
            st.error("Envie um arquivo .zip antes de processar.")
            return

        with st.spinner("Processando biblioteca enviada..."):
            temp_root, input_dir, output_dir = prepare_uploaded_workspace(uploaded_zip)
            try:
                organize_report, organize_logs = run_organizer(
                    source_dir=input_dir,
                    target_dir=output_dir,
                    dry_run=dry_run,
                    research=research,
                    scope_mode="all_recursive",
                )
                if dry_run:
                    preview_dir = temp_root / "preview"
                    shutil.copytree(input_dir, preview_dir, dirs_exist_ok=True)
                    duplicate_report, duplicate_logs = run_deduplicator(
                        root_dir=input_dir,
                        dry_run=True,
                        delete_mode=False,
                    )
                    catalog_path, catalog_logs = run_catalog(input_dir, output_root=preview_dir)
                    copy_file_if_exists(organize_report, preview_dir)
                    copy_file_if_exists(duplicate_report, preview_dir)
                    copy_file_if_exists(catalog_path, preview_dir)
                    result_root = preview_dir
                else:
                    duplicate_report, duplicate_logs = run_deduplicator(
                        root_dir=output_dir,
                        dry_run=False,
                        delete_mode=False,
                    )
                    catalog_path, catalog_logs = run_catalog(output_dir)
                    result_root = output_dir

                result_zip = zip_directory(result_root)
            finally:
                shutil.rmtree(temp_root, ignore_errors=True)

        st.success("Processamento web concluido.")
        st.download_button(
            label="Baixar biblioteca processada (.zip)",
            data=result_zip,
            file_name=SUPPORTED_ARCHIVE_NAME,
            mime="application/zip",
            use_container_width=True,
        )
        st.markdown("**Relatorios gerados**")
        st.write(f"Organizacao: `{organize_report.name}`")
        st.write(f"Duplicados: `{duplicate_report.name}`")
        st.write(f"Catalogo: `{catalog_path.name}`")
        st.code("\n".join([organize_logs, duplicate_logs, catalog_logs]).strip() or "Sem logs.", language="text")


def organizer_tab() -> None:
    st.subheader("Classificacao e organizacao")
    st.caption("Organiza livros pela estrutura teologica, cria pastas e gera relatorio CSV.")

    with st.form("organizer_form"):
        col1, col2 = st.columns(2)
        with col1:
            source = st.text_input("Pasta de origem", value=str(DEFAULT_LIBRARY_ROOT))
            dry_run = st.checkbox("Modo de teste", value=True)
        with col2:
            target = st.text_input("Pasta de destino", value=str(DEFAULT_LIBRARY_ROOT))
            research = st.checkbox("Usar pesquisa web quando necessario", value=False)

        scope_mode = st.selectbox(
            "Escopo",
            options=["outside_canonical", "all_recursive"],
            format_func=lambda value: "Somente fora da estrutura canonica" if value == "outside_canonical" else "Reprocessar toda a arvore",
        )
        submitted = st.form_submit_button("Executar organizacao", use_container_width=True)

    if submitted:
        source_dir = Path(source).expanduser()
        target_dir = Path(target).expanduser()
        if not source_dir.exists():
            st.error(f"A pasta de origem nao existe: {source_dir}")
            return
        with st.spinner("Organizando biblioteca..."):
            report_path, logs = run_organizer(source_dir, target_dir, dry_run, research, scope_mode)
        st.success(f"Processo concluido. Relatorio: {report_path}")
        st.code(logs or "Sem logs.", language="text")


def duplicates_tab() -> None:
    st.subheader("Duplicados")
    st.caption("Encontra arquivos iguais por hash e tambem o mesmo livro em extensoes diferentes.")

    with st.form("duplicates_form"):
        root = st.text_input("Raiz da biblioteca", value=str(DEFAULT_LIBRARY_ROOT))
        dry_run = st.checkbox("Modo de teste", value=True)
        delete_mode = st.checkbox("Excluir definitivamente", value=False)
        st.markdown(
            '<p class="small-note">Recomendacao: use sem exclusao definitiva para mover os duplicados para <code>99_DUPLICADOS</code>.</p>',
            unsafe_allow_html=True,
        )
        submitted = st.form_submit_button("Executar deduplicacao", use_container_width=True)

    if submitted:
        root_dir = Path(root).expanduser()
        if not root_dir.exists():
            st.error(f"A pasta raiz nao existe: {root_dir}")
            return
        with st.spinner("Procurando duplicados..."):
            report_path, logs = run_deduplicator(root_dir, dry_run, delete_mode)
        st.success(f"Deduplicacao concluida. Relatorio: {report_path}")
        st.code(logs or "Sem logs.", language="text")


def catalog_tab() -> None:
    st.subheader("Catalogo Excel")
    st.caption("Gera uma planilha final com filtros, resumos e aba de quarentena.")

    with st.form("catalog_form"):
        root = st.text_input("Pasta da biblioteca", value=str(DEFAULT_LIBRARY_ROOT))
        submitted = st.form_submit_button("Gerar catalogo .xlsx", use_container_width=True)

    if submitted:
        root_dir = Path(root).expanduser()
        if not root_dir.exists():
            st.error(f"A pasta raiz nao existe: {root_dir}")
            return
        with st.spinner("Gerando planilha..."):
            report_path, logs = run_catalog(root_dir)
        st.success(f"Catalogo gerado com sucesso: {report_path}")
        st.code(logs or "Sem logs.", language="text")


def local_mode_layout() -> None:
    render_metrics(DEFAULT_LIBRARY_ROOT)
    tab1, tab2, tab3 = st.tabs(["Organizar", "Duplicados", "Catalogo Excel"])
    with tab1:
        organizer_tab()
    with tab2:
        duplicates_tab()
    with tab3:
        catalog_tab()


def web_mode_layout() -> None:
    tab1 = st.tabs(["Processar ZIP online"])[0]
    with tab1:
        web_processing_tab()


def render_ui() -> None:
    """Render the main UI (called after page config is set)."""
    try:
        inject_styles()
        render_header()
    except Exception as e:
        logger.error(f"Failed to render header: {e}")
        st.error(f"Erro ao renderizar interface: {e}")
        return

    mode = st.radio(
        "Modo de uso",
        options=["Local no computador", "Web por upload ZIP"],
        horizontal=True,
    )

    if mode == "Local no computador":
        local_mode_layout()
    else:
        web_mode_layout()

    with st.sidebar:
        st.header(APP_NAME)
        st.write(APP_TAGLINE)
        st.caption("Projeto para classificacao, deduplicacao e catalogacao de bibliotecas teologicas.")
        st.markdown("**Pasta padrao**")
        st.code(str(DEFAULT_LIBRARY_ROOT), language="text")
        st.markdown("**Dica de busca no Excel**")
        st.write("Use a coluna `Busca_Normalizada` para termos como `justica`, `alianca`, `teologia biblica`.")
        st.markdown("**Deploy web**")
        st.write("No modo web, envie um ZIP da biblioteca e baixe o ZIP processado ao final.")


def main() -> None:
    """Main entry point - renders the UI."""
    render_ui()


if __name__ == "__main__":
    main()
