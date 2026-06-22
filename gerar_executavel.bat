@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt
python -m pip install pyinstaller
pyinstaller --onefile --windowed main.py
if exist barbearia.db copy /Y barbearia.db dist\barbearia.db
pause
