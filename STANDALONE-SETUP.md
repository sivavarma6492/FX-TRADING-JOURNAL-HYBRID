# Hybrid 7.2.1 — Standalone Source Edition

This source checkout is independently runnable on Windows, without an existing FX Journal installer.
The older runtime/schema label remains 7.1.11 to avoid unnecessary database migrations. The source
edition includes the Universal Broker Edition and the 7.2 Trading Command Workspace.
The compiled frontend in windows/app/dist is included. Node.js is only needed for editing/rebuilding
React source, not for first-time launch.

## Clean Windows setup
1. Extract the complete ZIP into a permanent folder (not inside the ZIP viewer).
2. Install Python 3.12 x64, Windows 10/11 x64, .NET Framework 4.8 and Microsoft Edge WebView2 Runtime
   if not already present. Internet is needed for pip and one-time SDK setup.
3. If an older journal is running, back up its data, close its window and run Stop-FX-Journal.cmd.
4. Run Setup-FX-Journal.cmd. It creates a project-local .venv, installs pinned release dependencies
   and checks them. Select Y to enable native broker tabs and consent to the official SDK download.
   The SDK and compiled native host are cached under your normal Windows user profile. If native
   setup fails, inspect the log; ordinary browser mode is still available.
5. The complete journal opens with the native Brokers, MetaTrader 5, Match-Trader and Forex Factory
   tabs. Click Brokers > Add broker / trading profile to register verified public provider URLs.
   The native terminal does not require an installed previous FX Journal.
6. For future launches, run Start-FX-Journal.cmd. To make a Windows desktop icon,
   run Create-Desktop-Shortcut.cmd. Keep the source folder in place.
7. For explicitly retrying native setup, close the app, stop the source service, and run
   Start-FX-Journal.cmd --setup-native.

## VS Code
Open the extracted root directory, then from PowerShell run:
    .\Setup-FX-Journal.cmd
Or after setup:
    .\.venv\Scripts\python.exe .\windows\app\backend\website.py
Do not start Vite or run_server.py for native desktop mode. These are alternative development tools,
not dependencies of the desktop launcher. Browser preview can still be run using the old instructions.

## Data and recovery
The launcher deliberately retains the established per-user data directory:
    %APPDATA%\FX-TRADING JOURNAL\data
Native broker registry and user profile folders remain in:
    %LOCALAPPDATA%\FXJournalWeb
If present, these are used rather than reset. On a new Windows account or new PC they are created fresh.
No database, actual account IDs, broker passwords, user browser sessions, Python executable, or previous
installed binary is bundled. Back up personal files separately, and re-authenticate with providers.
A web-terminal sign-in does not itself enable journal data synchronization.

## What changed / 404 prevention
An explicit checkout-relative frontend path, protected static asset serving, startup verification of the
authenticated root and actual compiled files, and a source revision check prevent silently opening an
older running backend with the same internal version. A missing page now fails startup with diagnostics
before launching the native journal. The previous 7.1.11 installer is not a prerequisite. The exact
cause of the user's Windows-only 404 was not reproduced in Linux.
Startup log: %LOCALAPPDATA%\FXJournalWeb\startup.log
Native compilation: %LOCALAPPDATA%\FXJournalWeb\native-build.log (when compilation fails)
No live broker connection, Windows WebView2 compilation, or native GUI test was performed on this host.
