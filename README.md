# TEOliv

TEOliv is a local app for organizing theological libraries.

It was designed for pastors, seminarians, teachers, students, and collectors who need to process large book collections with consistency and safety.

## What it does

- classifies books into theological areas and subfolders
- renames files into a consistent library pattern
- moves files into the correct destination folders
- detects duplicates
- moves duplicates to `99_DUPLICADOS` instead of deleting them by default
- generates a searchable Excel catalog
- separates English titles into their own structure

## Main features

### Library organizer

- organizes files by theological area
- supports `pdf`, `docx`, `doc`, `epub`, `mobi`, `txt`, and `rtf`
- creates folders automatically
- supports safe dry-run mode
- supports optional web research for difficult classifications

### Duplicate manager

- finds exact binary duplicates by hash
- finds the same book in different extensions
- keeps the preferred format by default
- moves removed copies to `99_DUPLICADOS`
- generates a detailed CSV report

### Excel catalog generator

- creates a final `.xlsx` catalog
- includes filters on the main sheet
- includes summary sheets by area, subfolder, and language
- includes a normalized search column for easier searching
- includes a quarantine sheet for duplicate review

## App interface

TEOliv includes a local Streamlit interface with three main tabs:

- `Organizar`
- `Duplicados`
- `Catalogo Excel`

## Project structure

- `app.py`: Streamlit interface
- `app_config.py`: app identity and public text
- `organizador_teologico.py`: organization engine
- `deduplicar_teologia.py`: duplicate engine
- `gerar_catalogo_xlsx.py`: Excel catalog generator
- `.streamlit/config.toml`: local theme settings

## Requirements

- Python 3.11 or newer recommended

## Installation

```bash
pip install -r requirements.txt
```

## Run locally

```bash
streamlit run app.py
```

On Windows, you can also use:

```bash
run_app.bat
```

## Default library path

By default, the app uses:

```text
C:\organizador_teologico\Teologia
```

You can change the paths directly in the interface.

## Publishing on GitHub

This repository is prepared to publish the code, not the personal library itself.

The `.gitignore` excludes:

- `Teologia/`
- generated wheels and temporary folders
- local caches and virtual environments

## Recommended GitHub setup

Suggested repository name:

```text
teoliv
```

Suggested short description:

```text
Local app for organizing theological libraries, managing duplicates, and generating searchable Excel catalogs.
```

Suggested topics:

```text
theology, library, organizer, streamlit, python, catalog, excel, books
```

## Important note

TEOliv is a local app. It is not a hosted public website for your files.

People can use it by cloning the repository and running it on their own machines.
