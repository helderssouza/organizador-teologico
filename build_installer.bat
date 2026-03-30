@echo off
setlocal
cd /d "%~dp0"

if not exist "dist\TEOliv\TEOliv.exe" (
    echo O executavel nao foi encontrado em dist\TEOliv\TEOliv.exe
    echo Rode build_exe.bat antes de gerar o instalador.
    exit /b 1
)

if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" "installer\TEOliv.iss"
    exit /b %errorlevel%
)

echo Inno Setup nao encontrado em "C:\Program Files (x86)\Inno Setup 6\ISCC.exe".
echo Instale o Inno Setup 6 e rode este script novamente.
exit /b 1
