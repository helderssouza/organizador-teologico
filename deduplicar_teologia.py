from __future__ import annotations

import argparse
import csv
import hashlib
import logging
import os
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from organizador_teologico import SUPPORTED_EXTENSIONS, infer_author_and_title, normalize_text


LOGGER = logging.getLogger("deduplicar_teologia")
EXCLUDED_ROOT_FOLDERS = {"99_DUPLICADOS"}
EXTENSION_PRIORITY = {
    ".pdf": 100,
    ".epub": 90,
    ".mobi": 80,
    ".docx": 70,
    ".doc": 60,
    ".rtf": 50,
    ".txt": 40,
}


@dataclass(frozen=True)
class DuplicateDecision:
    duplicate_type: str
    keep_path: Path
    remove_path: Path
    reason: str
    book_key: str
    keep_hash: str
    remove_hash: str


def configure_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(level=level, format="%(levelname)s | %(message)s")


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def collect_supported_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        try:
            relative = path.relative_to(root)
        except ValueError:
            continue
        if relative.parts and relative.parts[0] in EXCLUDED_ROOT_FOLDERS:
            continue
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            files.append(path)
    return sorted(files)


def build_book_key(path: Path) -> str:
    author, title = infer_author_and_title(path.stem)
    return f"{normalize_text(author)}|{normalize_text(title)}"


def rank_file(path: Path) -> tuple[int, int, int, str]:
    suffix = path.suffix.lower()
    priority = EXTENSION_PRIORITY.get(suffix, 0)
    # Prefer canonical names, then larger files, then shorter paths.
    is_cataloged = 1 if path.name.startswith("[") else 0
    size = path.stat().st_size
    return (priority, is_cataloged, size, str(path).lower())


def choose_best_file(paths: list[Path]) -> Path:
    return sorted(paths, key=rank_file, reverse=True)[0]


def detect_exact_duplicates(files: list[Path]) -> list[DuplicateDecision]:
    hash_groups: dict[str, list[Path]] = {}
    for path in files:
        file_hash = sha256_file(path)
        hash_groups.setdefault(file_hash, []).append(path)

    decisions: list[DuplicateDecision] = []
    for file_hash, paths in hash_groups.items():
        if len(paths) < 2:
            continue
        keeper = choose_best_file(paths)
        for candidate in paths:
            if candidate == keeper:
                continue
            decisions.append(
                DuplicateDecision(
                    duplicate_type="hash_identico",
                    keep_path=keeper,
                    remove_path=candidate,
                    reason="Mesmo hash SHA-256",
                    book_key=build_book_key(keeper),
                    keep_hash=file_hash,
                    remove_hash=file_hash,
                )
            )
    return decisions


def detect_cross_extension_duplicates(files: list[Path], exact_removed: set[Path]) -> list[DuplicateDecision]:
    book_groups: dict[str, list[Path]] = {}
    for path in files:
        if path in exact_removed:
            continue
        book_groups.setdefault(build_book_key(path), []).append(path)

    decisions: list[DuplicateDecision] = []
    for book_key, paths in book_groups.items():
        if len(paths) < 2:
            continue

        unique_suffixes = {path.suffix.lower() for path in paths}
        if len(unique_suffixes) < 2:
            continue

        keeper = choose_best_file(paths)
        keeper_hash = sha256_file(keeper)
        for candidate in paths:
            if candidate == keeper:
                continue
            candidate_hash = sha256_file(candidate)
            decisions.append(
                DuplicateDecision(
                    duplicate_type="mesmo_livro_extensoes_diferentes",
                    keep_path=keeper,
                    remove_path=candidate,
                    reason=f"Mesmo autor/titulo; mantido formato preferido {keeper.suffix.lower()}",
                    book_key=book_key,
                    keep_hash=keeper_hash,
                    remove_hash=candidate_hash,
                )
            )
    return decisions


def unique_decisions(decisions: list[DuplicateDecision]) -> list[DuplicateDecision]:
    chosen: dict[Path, DuplicateDecision] = {}
    priority = {
        "hash_identico": 2,
        "mesmo_livro_extensoes_diferentes": 1,
    }
    for decision in decisions:
        current = chosen.get(decision.remove_path)
        if current is None or priority[decision.duplicate_type] > priority[current.duplicate_type]:
            chosen[decision.remove_path] = decision
    return sorted(chosen.values(), key=lambda item: str(item.remove_path).lower())


def ensure_quarantine_dir(root: Path) -> Path:
    quarantine = root / "99_DUPLICADOS"
    quarantine.mkdir(parents=True, exist_ok=True)
    return quarantine


def unique_destination(base_dir: Path, relative_path: Path) -> Path:
    destination = base_dir / relative_path
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        return destination

    stem = destination.stem
    suffix = destination.suffix
    counter = 1
    while True:
        candidate = destination.with_name(f"{stem} ({counter}){suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def windows_safe_path(path: Path) -> str:
    raw = str(path.resolve())
    if os.name != "nt":
        return raw
    if raw.startswith("\\\\?\\"):
        return raw
    if raw.startswith("\\\\"):
        return "\\\\?\\UNC\\" + raw[2:]
    return "\\\\?\\" + raw


def write_report(report_path: Path, rows: list[dict[str, str]]) -> None:
    """Write report as Excel file with filtering and formatting."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    
    fieldnames = [
        "tipo",
        "arquivo_mantido",
        "arquivo_removido",
        "motivo",
        "book_key",
        "hash_mantido",
        "hash_removido",
        "acao",
        "destino_removido",
        "status",
    ]
    
    # Change extension from .csv to .xlsx
    xlsx_path = report_path.with_suffix('.xlsx')
    
    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Duplicados"
    
    # Write headers with formatting
    header_fill = PatternFill(start_color="143642", end_color="143642", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    
    for col_num, fieldname in enumerate(fieldnames, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.value = fieldname
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    
    # Write data
    for row_num, row in enumerate(rows, 2):
        for col_num, fieldname in enumerate(fieldnames, 1):
            cell = ws.cell(row=row_num, column=col_num)
            cell.value = row.get(fieldname, "")
            cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    
    # Set column widths
    column_widths = {
        "tipo": 15,
        "arquivo_mantido": 30,
        "arquivo_removido": 30,
        "motivo": 20,
        "book_key": 30,
        "hash_mantido": 20,
        "hash_removido": 20,
        "acao": 15,
        "destino_removido": 30,
        "status": 15,
    }
    
    for col_num, fieldname in enumerate(fieldnames, 1):
        ws.column_dimensions[get_column_letter(col_num)].width = column_widths.get(fieldname, 15)
    
    # Add autofilter
    ws.auto_filter.ref = f"A1:{get_column_letter(len(fieldnames))}{len(rows) + 1}"
    
    # Save workbook
    wb.save(xlsx_path)
    LOGGER.info("Relatorio de duplicados salvo em %s", xlsx_path)
    
    # Keep original report_path for compatibility (it will be .xlsx now)
    report_path = xlsx_path


def process_duplicates(root: Path, dry_run: bool, delete: bool) -> Path:
    files = collect_supported_files(root)
    LOGGER.info("Arquivos suportados encontrados: %s", len(files))

    exact = detect_exact_duplicates(files)
    exact_removed = {decision.remove_path for decision in exact}
    cross_extension = detect_cross_extension_duplicates(files, exact_removed)
    decisions = unique_decisions(exact + cross_extension)

    LOGGER.info("Duplicados detectados: %s", len(decisions))
    quarantine_dir = ensure_quarantine_dir(root) if not delete else root / "99_DUPLICADOS"

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = root / f"relatorio_duplicados_{timestamp}.xlsx"
    rows: list[dict[str, str]] = []

    for decision in decisions:
        action = "simular_exclusao" if delete else "simular_mover_para_duplicados"
        destination_text = ""
        status = "dry_run"

        if dry_run:
            LOGGER.info("[%s] %s -> manter %s", decision.duplicate_type, decision.remove_path.name, decision.keep_path.name)
        else:
            if not decision.remove_path.exists():
                action = "ignorado_arquivo_ausente"
                status = "arquivo_ausente"
                LOGGER.warning("[%s] Ignorado %s porque o arquivo ja nao existe.", decision.duplicate_type, decision.remove_path)
                rows.append(
                    {
                        "tipo": decision.duplicate_type,
                        "arquivo_mantido": str(decision.keep_path),
                        "arquivo_removido": str(decision.remove_path),
                        "motivo": decision.reason,
                        "book_key": decision.book_key,
                        "hash_mantido": decision.keep_hash,
                        "hash_removido": decision.remove_hash,
                        "acao": action,
                        "destino_removido": destination_text,
                        "status": status,
                    }
                )
                continue

            if delete:
                os.unlink(windows_safe_path(decision.remove_path))
                action = "excluido"
                status = "ok"
                LOGGER.info("[%s] Excluido %s | mantido %s", decision.duplicate_type, decision.remove_path.name, decision.keep_path.name)
            else:
                relative_path = decision.remove_path.relative_to(root)
                destination = unique_destination(quarantine_dir, relative_path)
                shutil.move(windows_safe_path(decision.remove_path), windows_safe_path(destination))
                action = "movido_para_99_DUPLICADOS"
                destination_text = str(destination)
                status = "ok"
                LOGGER.info("[%s] Movido %s -> %s | mantido %s", decision.duplicate_type, decision.remove_path.name, destination.name, decision.keep_path.name)

        rows.append(
            {
                "tipo": decision.duplicate_type,
                "arquivo_mantido": str(decision.keep_path),
                "arquivo_removido": str(decision.remove_path),
                "motivo": decision.reason,
                "book_key": decision.book_key,
                "hash_mantido": decision.keep_hash,
                "hash_removido": decision.remove_hash,
                "acao": action,
                "destino_removido": destination_text,
                "status": status,
            }
        )

    write_report(report_path, rows)
    LOGGER.info("Relatorio salvo em %s", report_path)
    return report_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Encontra e remove/move arquivos duplicados da biblioteca teologica.")
    parser.add_argument("--root", default="C:\\organizador_teologico\\Teologia", help="Pasta raiz da biblioteca.")
    parser.add_argument("--dry-run", action="store_true", help="Apenas simula as acoes.")
    parser.add_argument("--delete", action="store_true", help="Exclui os duplicados em vez de movelos para 99_DUPLICADOS.")
    parser.add_argument("--verbose", action="store_true", help="Mostra logs detalhados.")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    configure_logging(args.verbose)
    root = Path(args.root)
    LOGGER.info("Modo dry-run: %s", "ATIVADO" if args.dry_run else "DESATIVADO")
    LOGGER.info("Acao final: %s", "EXCLUIR" if args.delete else "MOVER PARA 99_DUPLICADOS")
    process_duplicates(root=root, dry_run=args.dry_run, delete=args.delete)


if __name__ == "__main__":
    main()
