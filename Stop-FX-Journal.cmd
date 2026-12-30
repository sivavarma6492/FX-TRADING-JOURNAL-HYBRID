@echo off
setlocal
echo Close your Journal and broker windows before stopping the service.
if not exist "%LOCALAPPDATA%\FXJournalWeb" exit /b 0
type nul > "%LOCALAPPDATA%\FXJournalWeb\stop"
echo Stop requested. Wait for the source terminal to finish before opening again.
timeout /t 3 /nobreak > nul
