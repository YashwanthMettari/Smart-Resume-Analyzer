@echo off
CLS
echo ===========================================
echo   Smart Resume Analyzer - Offline Setup
echo ===========================================

REM ----------------------------------------
REM Step 1: Check bundled Python
REM ----------------------------------------
IF NOT EXIST python\python.exe (
    echo ❌ Bundled Python not found!
    echo Please ensure the 'python' folder exists.
    pause
    exit /b
)
echo ✔ Bundled Python detected

REM ----------------------------------------
REM Step 2: Create virtual environment
REM ----------------------------------------
IF EXIST venv (
    echo ⚠ Virtual environment already exists. Skipping creation.
) ELSE (
    echo Creating virtual environment...
    python\python.exe -m venv venv
)

REM ----------------------------------------
REM Step 3: Install dependencies OFFLINE
REM ----------------------------------------
echo Installing dependencies from offline packages...
venv\Scripts\pip install --no-index --find-links=offline_packages -r requirements.txt

IF ERRORLEVEL 1 (
    echo ❌ Installation failed!
    pause
    exit /b
)

REM ----------------------------------------
REM Step 4: Create Desktop shortcut (with icon)
REM ----------------------------------------
echo Creating Desktop shortcut...
powershell -NoProfile -Command ^
"$desktop = [Environment]::GetFolderPath('Desktop'); ^
$shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut($desktop + '\Smart Resume Analyzer.lnk'); ^
$shortcut.TargetPath = '%cd%\start_app.bat'; ^
$shortcut.WorkingDirectory = '%cd%'; ^
$shortcut.IconLocation = '%cd%\app_icon.ico'; ^
$shortcut.Save()"

REM ----------------------------------------
REM Step 5: Create Start Menu shortcut (with icon)
REM ----------------------------------------
echo Creating Start Menu shortcut...
powershell -NoProfile -Command ^
"$startMenu = [Environment]::GetFolderPath('StartMenu'); ^
$shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut($startMenu + '\Programs\Smart Resume Analyzer.lnk'); ^
$shortcut.TargetPath = '%cd%\start_app.bat'; ^
$shortcut.WorkingDirectory = '%cd%'; ^
$shortcut.IconLocation = '%cd%\app_icon.ico'; ^
$shortcut.Save()"


REM ----------------------------------------
REM Setup complete
REM ----------------------------------------
echo.
echo ===========================================
echo   ✔ Setup completed successfully!
echo   Use Desktop icon or Windows Search to run
echo ===========================================
pause
