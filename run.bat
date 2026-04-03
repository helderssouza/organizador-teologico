@echo off
REM TEOliv - Theological Library Organizer
REM Simple launcher

setlocal enabledelayedexpansion

cd /d "%~dp0"

REM Kill any existing instances silently
taskkill /F /IM python.exe /T >nul 2>&1
taskkill /F /IM streamlit.exe /T >nul 2>&1
timeout /t 2 /nobreak >nul

REM Set environment for Streamlit
set PYTHONNOUSERSITE=1
set STREAMLIT_SERVER_PORT=8501
set STREAMLIT_SERVER_ADDRESS=127.0.0.1
set STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

REM Try to use Python from venv
if exist ".venv\Scripts\python.exe" (
    set PYTHON=.venv\Scripts\python.exe
) else (
    set PYTHON=python
)

REM Verify Python exists
%PYTHON% --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Python nao encontrado!
    pause
    exit /b 1
)

echo.
echo ========================================
echo TEOliv - Organizador de Bibliotecas
echo ========================================
echo.
echo Iniciando em: http://127.0.0.1:8501
echo.

REM Launch Streamlit
%PYTHON% -m streamlit run app_clean.py --server.port 8501 --server.address 127.0.0.1 --logger.level=warning

REM If Streamlit exits with error
if errorlevel 1 (
    echo.
    echo ERRO ao iniciar a aplicacao!
    echo.
    echo Possíveis solucoes:
    echo 1. Feche outras instancias do TEOliv
    echo 2. Reinstale os pacotes: pip install -r requirements.txt
    echo 3. Reinicie o computador
    echo.
    pause
)

endlocal
