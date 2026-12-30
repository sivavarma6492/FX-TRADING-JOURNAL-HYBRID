# Standalone Source 7.2.1 verification
Date: 2026-12-30.
- Original 7.2 source: clean source startup returned 200 when tested in an isolated Linux user profile.
  The exact Windows WebView2 404 shown by the user was not reproduced. The revised launcher avoids
  relying only on app mounting and verifies the local UI before opening a native window.
- Created new Python 3.12 venv and installed the release dependency inventory on Linux, excluding
  Windows-only MetaTrader5 and pywin32-ctypes, and unused NumPy. FastAPI 0.168.4, Starlette 1.11.2,
  Uvicorn 0.58.0, SQLAlchemy 2.0.59 and Alembic 1.20.1 were installed.
- New standalone regression test: PASS. Started actual HTTP server with empty APPDATA/LOCALAPPDATA,
  no prior installed executable, no prior WebView2 SDK or native profiles, and the packaged production
  frontend. New database migrated through schema 0011 and passed SQLite integrity check.
- Authenticated launch path and root HTML 200, compiled JS/CSS byte-match, manifest and account
  endpoint 200, unauthenticated root/assets/API 403, nonexistent asset and unknown API 404,
  source revision mismatch prevented reuse. Native settings status readable.
- Production frontend compiled assets are unchanged from prior verified 7.2 build.
- Native Windows C# compilation, Microsoft SDK download, Windows command/shortcut execution,
  actual broker authentication and Android APK: not tested here; require Windows/device verification.
- No real account, trade execution or private user data used.
