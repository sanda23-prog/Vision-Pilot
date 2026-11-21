@echo off
cd /d "%~dp0"
set "LOG=%~dp0setup_log.txt"
set "PY=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
echo VisionPilot setup started %date% %time% > "%LOG%"

echo ============================================
echo   VisionPilot setup - leave this running
echo   (10-20 min). Progress: setup_log.txt
echo ============================================

rem ---------- 1. Python 3.11 ----------
"%PY%" -c "import encodings, venv" >nul 2>nul
if errorlevel 1 (
    echo [1/4] Installing Python 3.11 - no admin needed, a progress window will show...
    echo STEP1 installing python >> "%LOG%"
    winget install -e --id Python.Python.3.11 --scope user --force --accept-package-agreements --accept-source-agreements --override "/passive InstallAllUsers=0 Include_test=0 Include_doc=0 Include_launcher=0 PrependPath=0" >> "%LOG%" 2>&1
)
"%PY%" -c "import encodings, venv" >nul 2>nul
if errorlevel 1 (
    echo Python 3.11 install did not finish.
    goto :fail
)
echo [1/4] Python 3.11 OK
echo STEP1 OK >> "%LOG%"

rem ---------- 2. Virtual environment ----------
if exist venv\Scripts\python.exe (
    venv\Scripts\python.exe -c "import encodings" >nul 2>nul || rmdir /s /q venv
)
if not exist venv\Scripts\python.exe (
    echo [2/4] Creating virtual environment...
    "%PY%" -m venv venv >> "%LOG%" 2>&1
)
if not exist venv\Scripts\python.exe goto :fail
set "VPY=%~dp0venv\Scripts\python.exe"
"%VPY%" -m pip install --upgrade pip >> "%LOG%" 2>&1
echo [2/4] Virtual environment OK
echo STEP2 OK >> "%LOG%"

rem ---------- 3. PyTorch (CPU) ----------
echo [3/4] Installing PyTorch CPU (about 200 MB, several minutes)...
"%VPY%" -m pip install torch --index-url https://download.pytorch.org/whl/cpu >> "%LOG%" 2>&1 || goto :fail
echo STEP3 OK >> "%LOG%"

rem ---------- 4. Everything else ----------
echo [4/4] Installing OpenCV, MediaPipe, YOLO and the rest...
"%VPY%" -m pip install -r requirements.txt >> "%LOG%" 2>&1 || goto :fail
echo STEP4 OK >> "%LOG%"

echo Checking everything imports...
"%VPY%" -c "import cv2, mediapipe, torch, ultralytics, pyautogui, pyttsx3; print('ALL GOOD')" >> "%LOG%" 2>&1 || goto :fail
echo SETUP_COMPLETE >> "%LOG%"
echo.
echo ============================================
echo   ALL GOOD! Press F5 in VS Code to run.
echo ============================================
pause
exit /b 0

:fail
echo SETUP_FAILED >> "%LOG%"
echo.
echo Something went wrong - details are in setup_log.txt
pause
exit /b 1
