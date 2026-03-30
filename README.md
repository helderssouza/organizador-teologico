# TEOliv

TEOliv is a local and web-ready app for organizing theological libraries.

It was designed for pastors, seminarians, teachers, students, and collectors who need to process large book collections with consistency and safety.

## What it does

- classifies books into theological areas and subfolders
- renames files into a consistent library pattern
- moves files into the correct destination folders
- detects duplicates
- moves duplicates to `99_DUPLICADOS` instead of deleting them by default
- generates a searchable Excel catalog
- separates English titles into their own structure

## Main modes

### 1. Local mode

Use TEOliv directly on your computer, pointing to a real folder.

Best for:

- full library maintenance
- repeated reorganization
- duplicate cleanup
- catalog generation from a local collection

### 2. Web mode by ZIP upload

Use TEOliv as a real web app by uploading a `.zip` file containing the library.

Best for:

- remote usage in Streamlit Community Cloud
- sharing the tool with other users
- processing libraries without giving direct folder access to the server

The app extracts the uploaded ZIP, processes the files, generates reports, creates the Excel catalog, and returns a processed ZIP for download.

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

TEOliv includes a Streamlit interface with:

- local mode for direct folder processing
- web mode for ZIP upload processing
- organizer tab
- duplicates tab
- Excel catalog tab

## Project structure

- `app.py`: main Streamlit interface
- `streamlit_app.py`: optional cloud entrypoint
- `app_config.py`: app identity and public text
- `organizador_teologico.py`: organization engine
- `deduplicar_teologia.py`: duplicate engine
- `gerar_catalogo_xlsx.py`: Excel catalog generator
- `teoliv_launcher.py`: Windows launcher entrypoint
- `teoliv.spec`: PyInstaller build spec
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

## Build the Windows executable

Use the included build script:

```bash
build_exe.bat
```

The script creates a dedicated `.venv-build`, installs the dependencies, and runs PyInstaller.

If you prefer the manual route:

```bash
python -m venv .venv-build
.venv-build\Scripts\python.exe -m pip install --upgrade pip
.venv-build\Scripts\python.exe -m pip install -r requirements.txt -r requirements-build.txt
.venv-build\Scripts\python.exe -m PyInstaller --noconfirm --clean teoliv.spec
```

The generated app will be available under:

```text
dist\TEOliv\
```

## Deploy as a real web app

For a hosted version, use Streamlit Community Cloud and point it to:

- repository: your GitHub repo
- branch: `main`
- main file path: `streamlit_app.py`

The web deployment should use the ZIP upload mode instead of direct local folder access.

Recommended deployment checklist:

1. Push the repository to GitHub.
2. Open Streamlit Community Cloud.
3. Click `Create app`.
4. Select the repository, branch `main`, and entrypoint `streamlit_app.py`.
5. Confirm that `requirements.txt` is in the repository root.
6. Deploy the app.

For Community Cloud, `requirements.txt` should stay in the repository root or alongside the entrypoint file, which matches Streamlit's current guidance.

## Default local library path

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
Local and web-ready app for organizing theological libraries, managing duplicates, and generating searchable Excel catalogs.
```

Suggested topics:

```text
theology, library, organizer, streamlit, python, catalog, excel, books
```

## Important note

GitHub Pages does not run Python apps like Streamlit.

Use:

- GitHub Pages for presentation and documentation
- Streamlit Community Cloud for the real hosted app
- PyInstaller for the Windows executable
