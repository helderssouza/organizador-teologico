@echo off
REM Stop all TEOliv processes

echo.
echo ========================================
echo Encerrando TEOliv...
echo ========================================
echo.

taskkill /F /IM python.exe /T 2>nul
taskkill /F /IM streamlit.exe /T 2>nul

echo.
echo ✓ Todos os processos foram encerrados!
echo.
pause
