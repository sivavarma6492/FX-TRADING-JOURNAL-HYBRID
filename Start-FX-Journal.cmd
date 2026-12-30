@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo First run Setup-FX-Journal.cmd to install the dependencies.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" "windows\app\backend\website.py" %*
if errorlevel 1 (
  echo Could not start the journal. See %%LOCALAPPDATA%%\FXJournalWeb\startup.log
  pause
  exit /b 1
)
