@echo off
cd /d "%~dp0"

if not exist ".build_venv\Scripts\python.exe" (
    python -m venv .build_venv
)

".build_venv\Scripts\python.exe" -m pip install --upgrade pip
".build_venv\Scripts\python.exe" -m pip install -r requirements.txt pyinstaller
".build_venv\Scripts\pyinstaller.exe" --clean --noconfirm ProntuarioPorVoz.spec

copy /Y ".env.example" "dist\ProntuarioPorVoz\.env.example" >nul

echo.
echo Build concluido em dist\ProntuarioPorVoz
echo Configure OPENAI_API_KEY em um arquivo .env ao lado de ProntuarioPorVoz.exe.
