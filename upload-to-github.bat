@echo off
setlocal
cd /d "%~dp0"

where git >nul 2>nul
if errorlevel 1 (
  echo Git was not found. Install Git for Windows first.
  exit /b 1
)

if not exist ".git" git init
if errorlevel 1 exit /b 1

git remote get-url origin >nul 2>nul
if errorlevel 1 git remote add origin https://github.com/JadaDev/clickerheroes.git

git add .
git diff --cached --quiet
if errorlevel 1 (
  git commit -m "Update Clicker Heroes Editor"
  if errorlevel 1 exit /b 1
) else (
  echo No new changes to commit.
)

git branch -M main
git push -u origin main
if errorlevel 1 exit /b 1

echo Upload complete.
