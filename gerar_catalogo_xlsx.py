from __future__ import annotations

import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
VENDOR_DIR = ROOT_DIR / "xlsx_lib"
if str(VENDOR_DIR) not in sys.path:
    sys.path.insert(0, str(VENDOR_DIR))

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from organizador_teologico import KNOWN_SUBTHEMES, SUPPORTED_EXTENSIONS, infer_author_and_title, normalize_text


TEOLOGIA_ROOT = ROOT_DIR / "Teologia"
EXCLUDED_ACTIVE_ROOTS = {"99_DUPLICADOS"}
HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(color="FFFFFF", bold=True)


def collect_files(root: Path, include_quarantine: bool) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        relative = path.relative_to(root)
        if relative.parts and relative.parts[0] in EXCLUDED_ACTIVE_ROOTS and not include_quarantine:
            continue
        if relative.parts and relative.parts[0] == "99_DUPLICADOS" and include_quarantine:
            files.append(path)
            continue
        if not include_quarantine:
            files.append(path)
    return sorted(files)


def detect_language(relative_path: Path) -> str:
    parts = list(relative_path.parts)
    if len(parts) >= 2 and parts[0] == "09_IDIOMAS":
        return parts[1]
    return "Português"


def detect_area_and_subfolder(relative_path: Path) -> tuple[str, str]:
    parts = list(relative_path.parts[:-1])
    if not parts:
        return "", ""
    if parts[0] == "09_IDIOMAS" and len(parts) >= 4:
        area = parts[2]
        subfolder = parts[3] if len(parts) >= 4 else ""
        return area, subfolder
    if parts[0] in {"99_A_CLASSIFICAR", "99_DUPLICADOS"}:
        if len(parts) >= 3:
            return parts[1], parts[2]
        if len(parts) >= 2:
            return parts[1], ""
        return parts[0], ""
    area = parts[0]
    subfolder = parts[1] if len(parts) >= 2 else ""
    return area, subfolder


def infer_subtheme_from_name(path: Path) -> str:
    stem = path.stem.strip()
    if stem.endswith(")"):
        opening = stem.rfind("(")
        if opening != -1:
            candidate = stem[opening + 1 : -1].strip()
            if candidate in KNOWN_SUBTHEMES or candidate == "Geral":
                return candidate
    return ""


def build_record(path: Path, root: Path) -> dict[str, str]:
    relative = path.relative_to(root)
    language = detect_language(relative)
    area, subfolder = detect_area_and_subfolder(relative)
    author, title = infer_author_and_title(path.stem)
    subtheme = infer_subtheme_from_name(path) or subfolder or "Geral"
    search_parts = [
        language,
        area,
        subfolder,
        subtheme,
        author,
        title,
        path.stem,
        str(relative.parent),
    ]
    return {
        "Idioma": language,
        "Area": area,
        "Subpasta": subfolder,
        "Subtema": subtheme,
        "Autor": author,
        "Titulo": title,
        "Extensao": path.suffix.lower(),
        "Nome_Arquivo": path.name,
        "Pasta_Relativa": str(relative.parent),
        "Caminho_Completo": str(path),
        "Tamanho_KB": f"{path.stat().st_size / 1024:.1f}",
        "Busca_Normalizada": normalize_text(" | ".join(search_parts)),
    }


def write_sheet(ws, rows: list[dict[str, str]]) -> None:
    if not rows:
        ws.append(["Sem dados"])
        return

    headers = list(rows[0].keys())
    ws.append(headers)
    for row in rows:
        ws.append([row[key] for key in headers])

    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    widths = {}
    for row in ws.iter_rows(values_only=True):
        for index, value in enumerate(row, start=1):
            text = "" if value is None else str(value)
            widths[index] = min(max(widths.get(index, 0), len(text) + 2), 60)

    for index, width in widths.items():
        ws.column_dimensions[ws.cell(row=1, column=index).column_letter].width = width


def build_summary_rows(records: list[dict[str, str]], key_name: str) -> list[dict[str, str]]:
    counts = Counter(record[key_name] or "(vazio)" for record in records)
    return [{"Agrupamento": key, "Quantidade": str(count)} for key, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))]


def write_instructions(ws) -> None:
    lines = [
        ("Como usar",),
        ("1. Use os filtros da linha 1 da aba Biblioteca para pesquisar por Area, Subpasta, Autor, Titulo ou Idioma.",),
        ("2. A coluna Busca_Normalizada ajuda a encontrar palavras sem acento, por exemplo: justica, alianca, teologia biblica.",),
        ("3. Para consultas mais específicas, combine filtros. Exemplo: Area = 01_BIBLICO e Subpasta = Teologia_Biblica.",),
        ("4. A aba Duplicados_Quarentena mostra o que foi movido para 99_DUPLICADOS.",),
    ]
    for line in lines:
        ws.append(line)
    ws["A1"].font = Font(bold=True, size=14)
    ws.column_dimensions["A"].width = 120


def create_workbook(active_records: list[dict[str, str]], quarantine_records: list[dict[str, str]]) -> Workbook:
    workbook = Workbook()
    default_ws = workbook.active
    workbook.remove(default_ws)

    instructions_ws = workbook.create_sheet("Como_Usar")
    write_instructions(instructions_ws)

    library_ws = workbook.create_sheet("Biblioteca")
    write_sheet(library_ws, active_records)

    area_ws = workbook.create_sheet("Resumo_Areas")
    write_sheet(area_ws, build_summary_rows(active_records, "Area"))

    subfolder_ws = workbook.create_sheet("Resumo_Subpastas")
    write_sheet(subfolder_ws, build_summary_rows(active_records, "Subpasta"))

    language_ws = workbook.create_sheet("Resumo_Idiomas")
    write_sheet(language_ws, build_summary_rows(active_records, "Idioma"))

    quarantine_ws = workbook.create_sheet("Duplicados_Quarentena")
    write_sheet(quarantine_ws, quarantine_records)

    return workbook


def create_catalog_xlsx(output_root: Path | None = None) -> Path:
    active_files = collect_files(TEOLOGIA_ROOT, include_quarantine=False)
    quarantine_files = collect_files(TEOLOGIA_ROOT, include_quarantine=True)

    active_records = [build_record(path, TEOLOGIA_ROOT) for path in active_files]
    quarantine_records = [build_record(path, TEOLOGIA_ROOT) for path in quarantine_files]

    workbook = create_workbook(active_records, quarantine_records)
    final_root = output_root or TEOLOGIA_ROOT
    output_path = final_root / f"catalogo_biblioteca_teologica_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    workbook.save(output_path)
    return output_path


def main() -> None:
    output_path = create_catalog_xlsx()
    print(output_path)


if __name__ == "__main__":
    main()
