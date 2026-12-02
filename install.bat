@echo off
echo === Vision Pilot installer ===
python --version || (echo Python 3.9-3.12 is required: https://www.python.org/downloads/ & pause & exit /b 1)
python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo Done! Run it with:  run.bat
pause
