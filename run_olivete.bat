@echo off
REM OLIVETE - Organizador de Livros Eletrônicos Teológicos
REM Sistema Premium com Design Elegante + Funcionalidade Completa

setlocal enabledelayedexpansion

cd /d "%~dp0"

REM Kill any running Python/Streamlit processes
taskkill /F /IM python.exe /T 2>nul
taskkill /F /IM streamlit.exe /T 2>nul

REM Wait a moment for processes to terminate
timeout /t 2 /nobreak

REM Set environment variables
set STREAMLIT_SERVER_PORT=8501
set STREAMLIT_SERVER_ADDRESS=127.0.0.1

echo.
echo ==========================================
echo  OLIVETE - Painel Premium
echo  Organizador de Bibliotecas Teologicas
echo ==========================================
echo.
echo Iniciando aplicacao...
echo.

REM Run Streamlit with the OLIVETE app
.venv\Scripts\streamlit.exe run app_olivete.py --server.port 8501

pause
