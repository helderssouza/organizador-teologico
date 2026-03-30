@echo off
setlocal
cd /d "%~dp0"

if not exist "dist\TEOliv\TEOliv.exe" (
    echo O executavel nao foi encontrado em dist\TEOliv\TEOliv.exe
    echo Rode build_exe.bat antes de gerar o pacote portatil.
    exit /b 1
)

".venv-build\Scripts\python.exe" package_portable_zip.py

if errorlevel 1 exit /b %errorlevel%

echo Pacote portatil gerado em dist\TEOliv-portable.zip
endlocal
