# FX Trading Journal — Hybrid 7.2.1

A personal desktop and Android trading journal with a premium, adaptive interface, native broker workspaces and account-scoped analysis. This repository is the standalone source edition; no earlier FX Journal installation is required to launch Windows.

## Features
- Dashboard, wallet, trade journal and review, calendar, performance and psychology analytics.
- Risk manager, position sizing, funded account tracking, habits, and verified account data.
- Universal Broker Manager on Windows: persistent, isolated MT5 / Match-Trader native terminal profiles.
- Trading Command Workspace: balance, equity, open positions, session clocks, daily checklist and saved Forex Factory calendar import.
- Editable themes, premium motion and responsive mobile UI.
- Optional authorized provider integrations and local or hosted journal operation. Broker sign-in does **not** automatically authorize data synchronization. The journal's connectors are read-only; trading is performed on the provider's official terminal.

## Windows desktop — fresh install from source
Windows 10/11 x64, Python 3.12 x64, .NET Framework 4.8 and Microsoft Edge WebView2 Runtime. Internet access is required for first-time dependency/SDK setup.

1. Clone or extract this repository to a permanent local folder. Back up any existing journal data, close the application and run `Stop-FX-Journal.cmd` if needed.
2. Run `Setup-FX-Journal.cmd`. Approve the official WebView2 SDK setup (Y) for native broker tabs.
3. On later launches use `Start-FX-Journal.cmd`. Optionally run `Create-Desktop-Shortcut.cmd`.
4. For development, open the root in VS Code. In PowerShell the native entrypoint is:
   ` .\.venv\Scripts\python.exe .\windows\app\backend\website.py `
   Vite is an optional browser preview, not the Windows native host.
See [standalone setup](STANDALONE-SETUP.md). Included production assets mean Node.js is not required just to launch the Windows app.

### Rebuild the editable desktop UI
Node.js 24 and npm:
```sh
cd desktop/frontend
npm ci --ignore-scripts --legacy-peer-deps
npm run build
cd ../..
python tools/prepare_desktop_assets.py
```
The last step copies the compiled UI into the source launcher and updates its stored hashes. Run only while the source app is stopped.

## Android
Android 8+ for existing offline/paired journal; native news and Match-Trader viewers require Android 9+. Install Android SDK platform 35, Build Tools 35.0.0 and JDK 17+ to build.

```sh
cd android/paired-frontend
npm ci --ignore-scripts --legacy-peer-deps
npm run build
cd ../..
python tools/prepare_android_assets.py
python tools/build_android.py /path/to/Android/Sdk --editable
```

The result is an **unsigned** APK in `stage/android/`. Use your original signing key to update an existing app; a new key is only suitable for a fresh install. Do not delete an existing app to bypass a signature mismatch. See [Android build and signing](android/BUILD.md). The default compatibility build preserves recovered native bytecode and compiles the current native news/terminal additions, with the updated paired frontend. Reconstructed Java sources and an experimental `--from-source` build option are included; original native project parity has not been verified. No new Android APK or private signing key is committed.

## Repository layout
| Directory | Purpose |
|---|---|
| `desktop/frontend` | React, TypeScript, Vite, Tailwind, Recharts |
| `windows/app/backend` | FastAPI, SQLite, Alembic, providers and C# WebView2 shell |
| `windows/app/dist` | Verified ready-to-run desktop web assets |
| `android/paired-frontend` | Editable paired mobile React UI |
| `android/assets` | Embedded paired and offline mobile assets |
| `android/native-source-reconstructed`, `android/news-native-src` | Native Java source and extensions |
| `android/native-release` | Recovered compatibility DEX and disassembly |
| `tools`, `installer`, `updates` | Packaging helpers and historical Windows update scripts |
| `cloud-deployment` | Optional HTTPS cloud hosting configuration |
| `tests`, `docs`, `.github/workflows` | Tests, documentation, and CI |

## Data and limitations
Personal data is stored outside the source repository under the current Windows user's application-data directory. Back up independently. The root ignore rules exclude common trading-data, credential, environment, session and signing files; review staged changes before every push. With the laptop off, live synchronization requires an authorized continuously running service. Android paired mode depends on the desktop/authorized host; offline cache is not live synchronization. Windows-specific native broker profile isolation is not reproduced as identical Android functionality.

See [release verification](GITHUB-READY-TEST-REPORT.md), [previous limitations](KNOWN-LIMITATIONS.md), and [history](docs/HISTORICAL-README.md). No license is assigned in this bundle: the owner should decide licensing and verify redistribution rights before making the repository public.

## Publish
See [GitHub publishing guide](GITHUB-PUBLISH.md). GitHub Actions contains source validation, a manual runnable Windows source ZIP build and a manual unsigned Android APK build. Workflows are provided but have not run on GitHub yet.
