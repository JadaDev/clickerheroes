@echo off
setlocal
cd /d "%~dp0src"

where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher was not found.
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" py -3.11 -m venv .venv
if errorlevel 1 exit /b 1

".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 exit /b 1

".venv\Scripts\python.exe" make_icon.py
if errorlevel 1 exit /b 1

".venv\Scripts\python.exe" -m PyInstaller --noconfirm --onefile --windowed --name "Clicker Heroes Editor" --icon "icon.ico" --add-data "icon.ico;." --add-data "icon.png;." --collect-all customtkinter --collect-all tkinterdnd2 editor.py
if errorlevel 1 exit /b 1

copy /Y "dist\Clicker Heroes Editor.exe" "..\Release\Clicker Heroes Editor.exe" >nul
if errorlevel 1 exit /b 1

echo Built Release\Clicker Heroes Editor.exe
