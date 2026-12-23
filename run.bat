@echo off
setlocal
rem Resolve project files beside this script so launch works from any current directory.
set "PROJECT_DIR=%~dp0"
set "VENV_PYTHON=%PROJECT_DIR%.venv\Scripts\python.exe"
set "PYTHONPATH=%PROJECT_DIR%;%PYTHONPATH%"

if not exist "%PROJECT_DIR%app.py" goto project_missing
if not exist "%PROJECT_DIR%requirements.txt" goto project_missing

rem Create a project-local environment on first launch using Python 3.14.
if not exist "%VENV_PYTHON%" (
  py -3.14 --version >nul 2>nul
  if not errorlevel 1 (
    py -3.14 -m venv "%PROJECT_DIR%.venv"
  ) else (
    python -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 14) else 1)" >nul 2>nul
    if errorlevel 1 goto python_missing
    python -m venv "%PROJECT_DIR%.venv"
  )
  if errorlevel 1 goto setup_failed
)
if not exist "%VENV_PYTHON%" goto setup_failed

"%VENV_PYTHON%" -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 14) else 1)" >nul 2>nul
if errorlevel 1 goto wrong_python

echo Installing or checking Lingua dependencies...
"%VENV_PYTHON%" -m pip install -r "%PROJECT_DIR%requirements.txt"
if errorlevel 1 goto dependencies_failed
"%VENV_PYTHON%" -m pip check
if errorlevel 1 goto dependencies_failed
"%VENV_PYTHON%" -c "import flask, requests, dotenv, app"
if errorlevel 1 goto import_failed

echo Starting Lingua. This Command Prompt must remain open while you use the app.
start "" /b powershell.exe -NoProfile -Command "$ready=$false; for($i=0; $i -lt 45; $i++){ try { $r=Invoke-WebRequest -UseBasicParsing http://127.0.0.1:5000/ -TimeoutSec 1; if($r.StatusCode -eq 200){$ready=$true;break} } catch {}; Start-Sleep -Seconds 1 }; if($ready){ try { Start-Process 'http://127.0.0.1:5000' } catch { Write-Host 'Could not open the browser automatically. Visit http://127.0.0.1:5000' } } else { Write-Host 'ERROR: Lingua did not respond within 45 seconds. Review the Flask output.' }"
"%VENV_PYTHON%" "%PROJECT_DIR%app.py"
if errorlevel 1 goto flask_failed
goto end

:project_missing
echo ERROR: app.py or requirements.txt is missing beside run.bat.
goto failed
:python_missing
echo ERROR: Python 3.14 was not found. Install Python 3.14 and enable the Python Launcher or PATH.
goto failed
:wrong_python
echo ERROR: Lingua needs Python 3.14.x. Install Python 3.14 and retry.
goto failed
:setup_failed
echo ERROR: Could not create the virtual environment. Check Python installation and folder permissions.
goto failed
:dependencies_failed
echo ERROR: Dependency installation failed. Check internet access and the output above.
goto failed
:import_failed
echo ERROR: Flask or app.py could not be imported. See the traceback above.
goto failed
:flask_failed
echo ERROR: Flask stopped with an error. Review the output above.
goto failed
:failed
echo.
pause
exit /b 1
:end
endlocal
