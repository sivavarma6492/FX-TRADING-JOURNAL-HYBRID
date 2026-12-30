@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Please complete Setup-FX-Journal.cmd first.
  pause
  exit /b 1
)
set "FXJ_SOURCE_DIR=%CD%"
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $d=$env:FXJ_SOURCE_DIR; $w=New-Object -ComObject WScript.Shell; $p=Join-Path ([Environment]::GetFolderPath('Desktop')) 'FX Journal Source.lnk'; $s=$w.CreateShortcut($p); $s.TargetPath=Join-Path $d '.venv\Scripts\pythonw.exe'; $s.Arguments=([string][char]34)+(Join-Path $d 'windows\app\backend\website.py')+([string][char]34); $s.WorkingDirectory=$d; $s.IconLocation=(Join-Path $d 'windows\FXJournal.ico'); $s.Save(); Write-Host ('Created '+$p)"
if errorlevel 1 (
  echo Shortcut creation failed. You can still use Start-FX-Journal.cmd.
  pause
  exit /b 1
)
echo Keep this project folder in its current location. The shortcut uses the source files.
pause
