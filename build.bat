@echo off
echo.
echo ===================================================
echo   Compilando RamalConverter para executavel .exe
echo ===================================================
echo.
python -m PyInstaller --onefile --windowed --add-data "app/ui/logo.ico;app/ui" --icon=app/ui/logo.ico --exclude-module torch --exclude-module scipy --exclude-module torchvision --exclude-module torchaudio -n RamalConverter app/main.py
echo.
echo ===================================================
echo   Compilacao Concluida! Novo EXE gerado na pasta dist/
echo ===================================================
echo.
pause
