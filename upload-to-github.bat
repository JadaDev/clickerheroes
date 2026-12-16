@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo ========================================
echo Clicker Heroes - GitHub Upload Tool
echo ========================================
echo.

:: Check for Git
where git >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Git was not found. Please install Git for Windows first.
  echo Download from: https://git-scm.com/download/win
  pause
  exit /b 1
)
echo [OK] Git found.

:: Initialize git repo if needed
if not exist ".git" (
  echo.
  echo [STEP 1] Initializing new Git repository...
  git init
  if errorlevel 1 (
    echo [ERROR] Failed to initialize Git repository.
    pause
    exit /b 1
  )
  echo [OK] Git repository initialized.
) else (
  echo.
  echo [STEP 1] Git repository already exists.
)

:: Configure git user if not set (required for commits)
git config user.email >nul 2>nul
if errorlevel 1 (
  echo.
  echo [STEP 2] Configuring Git user email...
  git config user.email "github@jadadev.com"
  git config user.name "JadaDev"
)
echo [OK] Git user configured.

:: Set remote origin if not set
git remote get-url origin >nul 2>nul
if errorlevel 1 (
  echo.
  echo [STEP 3] Setting remote origin...
  git remote add origin https://github.com/JadaDev/clickerheroes.git
  if errorlevel 1 (
    echo [ERROR] Failed to set remote origin.
    pause
    exit /b 1
  )
  echo [OK] Remote origin set.
) else (
  echo.
  echo [STEP 3] Remote origin already set to:
  git remote get-url origin
)

:: Check current status BEFORE adding
echo.
echo [STEP 4] Checking current Git status...
git status --short
echo.

:: Add all files
echo [STEP 5] Adding all files to Git...
git add -A
if errorlevel 1 (
  echo [ERROR] Failed to add files.
  pause
  exit /b 1
)

:: Check status AFTER adding
echo.
echo [STEP 6] Checking Git status AFTER adding files...
git status --short
echo.

:: Count staged files
for /f %%i in ('git diff --cached --name-only ^| find /c /v ""') do set STAGED_COUNT=%%i
echo Staged files: !STAGED_COUNT!

if "!STAGED_COUNT!"=="0" (
  echo.
  echo [WARNING] No files were staged for commit!
  echo.
  echo Checking what files exist in this folder:
  dir /b /s
  echo.
  echo Checking .gitignore:
  if exist ".gitignore" type .gitignore
  echo.
  echo [FIX] Trying to force-add all files...
  git add -A -f
  git status --short
)

:: Commit if there are changes
git diff --cached --quiet
if errorlevel 1 (
  echo.
  echo [STEP 7] Committing changes...
  git commit -m "Upload Clicker Heroes Editor - %date% %time%"
  if errorlevel 1 (
    echo [ERROR] Failed to commit.
    pause
    exit /b 1
  )
  echo [OK] Changes committed.
) else (
  echo.
  echo [INFO] No new changes to commit.
)

:: Set branch to main
echo.
echo [STEP 8] Setting branch to main...
git branch -M main
if errorlevel 1 (
  echo [ERROR] Failed to rename branch.
  pause
  exit /b 1
)
echo [OK] Branch set to main.

:: Check if remote has any commits
echo.
echo [STEP 9] Checking remote status...
git log --oneline origin/main -n 1 >nul 2>&1
set REMOTE_HAS_COMMITS=!errorlevel!

if !REMOTE_HAS_COMMITS!==0 (
  echo [INFO] Remote has existing commits. Pulling first...
  git pull origin main --allow-unrelated-histories
  if errorlevel 1 (
    echo [WARNING] Pull failed. Trying force push...
  )
) else (
  echo [INFO] Remote is empty. First push.
)

:: Push to GitHub
echo.
echo [STEP 10] Pushing to GitHub...
echo This may ask for your GitHub credentials...
git push -u origin main --force
if errorlevel 1 (
  echo.
  echo [ERROR] Failed to push to GitHub.
  echo.
  echo Make sure you have:
  echo   1. Write access to https://github.com/JadaDev/clickerheroes
  echo   2. Git credential manager configured, or
  echo   3. A valid GitHub personal access token
  echo.
  echo To configure credentials, run:
  echo   git config --global credential.helper manager
  echo.
  pause
  exit /b 1
)

echo.
echo ========================================
echo [SUCCESS] Upload complete!
echo ========================================
echo.
echo Repository: https://github.com/JadaDev/clickerheroes
echo.
pause

