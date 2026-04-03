@echo off
REM TEOliv - Theological Library Organizer
REM Run this to start the application

cd /d %~dp0

echo Iniciando TEOliv...
echo.

REM Check if venv exists, activate it
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
    echo Ambiente virtual ativado.
) else (
    echo AVISO: Ambiente virtual nao encontrado
    echo Execute: python -m venv .venv
)

REM Run the app
streamlit run app.py

REM If something goes wrong, show error
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERRO: A aplicacao encerrou com erro %ERRORLEVEL%
    echo.
    pause
)
