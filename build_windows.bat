@echo off
setlocal
cd /d "%~dp0"

echo ==========================================
echo       WanderWise Windows EXE Builder
echo ==========================================
echo.

where py >nul 2>nul
if errorlevel 1 (
    echo ERROR: The Python Launcher was not found.
    echo Install Python 3.10 or newer from https://www.python.org/downloads/
    echo Make sure the Python Launcher is selected during installation.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating build environment...
    py -3 -m venv .venv
    if errorlevel 1 goto :build_failed
)

call ".venv\Scripts\activate.bat"
if errorlevel 1 goto :build_failed

echo Installing build dependencies...
python -m pip install --upgrade pip
if errorlevel 1 goto :build_failed

python -m pip install -r requirements-build.txt
if errorlevel 1 goto :build_failed

echo.
echo Building the standalone Windows application...
python -m PyInstaller --noconfirm --clean WanderWise.spec
if errorlevel 1 goto :build_failed

if not exist "dist\WanderWise.exe" (
    echo ERROR: PyInstaller finished but WanderWise.exe was not found.
    goto :build_failed
)

copy /Y "README.md" "dist\README.txt" >nul
copy /Y "BUILD_WINDOWS.md" "dist\BUILD_WINDOWS.txt" >nul

echo.
echo ==========================================
echo BUILD SUCCESSFUL
echo ==========================================
echo Your application is:
echo %CD%\dist\WanderWise.exe
echo.
echo Double-click WanderWise.exe to run it.
echo Share the EXE and README with your users.
echo The database is created separately in each Windows user's Local AppData.
echo.
pause
exit /b 0

:build_failed
echo.
echo BUILD FAILED.
echo Read the error messages above, check BUILD_WINDOWS.md, and try again.
pause
exit /b 1
