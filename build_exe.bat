@echo off
setlocal
cd /d "%~dp0"
set PYTHONNOUSERSITE=1

if not exist ".venv-build\Scripts\python.exe" (
    python -m venv .venv-build
)

".venv-build\Scripts\python.exe" -m pip install --upgrade pip
".venv-build\Scripts\python.exe" -m pip install -r requirements.txt -r requirements-build.txt
".venv-build\Scripts\python.exe" -m PyInstaller --noconfirm --clean teoliv.spec

endlocal
