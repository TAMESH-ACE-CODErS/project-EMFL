@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3.12 -m venv .venv
  if errorlevel 1 (
    python -m venv .venv
  )
) else (
  python -m venv .venv
)
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -m pip install --upgrade pip
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
) else (
  echo .venv python not found; check Python 3.12
)
if not exist ".env" copy ".env.example" ".env"
echo Setup complete.
