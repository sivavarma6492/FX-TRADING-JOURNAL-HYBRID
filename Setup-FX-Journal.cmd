@echo off
setlocal
cd /d "%~dp0"
title FX Journal 7.2.1 - standalone source setup
echo Requires Windows 10/11 x64, Python 3.12 x64, Internet and Edge WebView2 Runtime.
echo No earlier FX Journal install is required. Existing journal data is retained.
echo First close every running FX Journal window and run Stop-FX-Journal.cmd.
py -3.12 -c "import struct; assert struct.calcsize('P') == 8"
if errorlevel 1 (
  echo Install 64-bit Python 3.12, then run this file again.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv
  if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -m pip install -r "windows\requirements-release.txt"
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip check
if errorlevel 1 goto failed
echo.
echo The official Microsoft WebView2 SDK is required for native Brokers, MT5 and Match-Trader tabs.
echo The setup downloads the SDK from official NuGet if needed and verifies Microsoft's native loader signature.
choice /C YN /M "Enable the permanent native Windows terminal tabs now"
if errorlevel 2 (
  call "%~dp0Start-FX-Journal.cmd"
  exit /b
)
".venv\Scripts\python.exe" "windows\app\backend\website.py" --setup-native
if errorlevel 1 goto failed
exit /b 0
:failed
echo Setup did not finish. Check the errors above and the startup log.
pause
exit /b 1
