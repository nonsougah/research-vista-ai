@echo off
setlocal
cd /d "%~dp0"
echo Starting Research Vista AI...
if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo Created .env from .env.example. Add your GEMINI_API_KEY before running research.
)
where conda >nul 2>nul
if errorlevel 1 (
  echo Conda was not found. Open Anaconda Prompt, activate research-vista, and run the backend command in README.md.
  pause
  exit /b 1
)
start "Research Vista Backend" cmd /k "cd /d ""%~dp0"" && call conda activate research-vista && python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8001"
if not exist "frontend\node_modules" (
  echo Installing frontend packages for the first run...
  pushd frontend
  call npm install
  if errorlevel 1 (
    echo Frontend dependency installation failed.
    pause
    exit /b 1
  )
  popd
)
start "Research Vista Frontend" cmd /k "cd /d ""%~dp0frontend"" && npm run dev -- --host 127.0.0.1"
timeout /t 4 >nul
start "" "http://127.0.0.1:5173"
endlocal
