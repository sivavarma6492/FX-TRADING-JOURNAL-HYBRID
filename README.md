<div align="center">

# FX Trading Journal

### Hybrid 7.2.1 · Universal Broker & Command Workspace Edition

**Trade smarter. Review better. Build discipline.**

A cross-platform trading management workspace for journaling, account tracking, performance analytics, risk monitoring and funded-account management — built for Windows and Android.

![Edition 7.2.1](https://img.shields.io/badge/EDITION-7.2.1-7851d3?style=for-the-badge)
![Platforms Windows and Android](https://img.shields.io/badge/PLATFORMS-WINDOWS%20%7C%20ANDROID-2189aa?style=for-the-badge)
![Stack React and FastAPI](https://img.shields.io/badge/STACK-REACT%20%2B%20FASTAPI-1b9a78?style=for-the-badge)
![Status device testing pending](https://img.shields.io/badge/STATUS-DEVICE%20TESTING-f0b44b?style=for-the-badge)

**[Download](#downloads) · [Features](#key-features) · [Screenshots](#interface-gallery) · [Run locally](#run-on-windows) · [Documentation](#documentation)**

<img src="docs/screenshots/dashboard-lavender-historical.png" alt="Historical FX Trading Journal dashboard in Lavender 3D with no connected accounts" width="100%">

<sub>Retained dashboard design, captured from the owner's earlier Hybrid 7.0.7 preview. Not a fresh capture of 7.2.1.</sub>

</div>

## Overview

FX Trading Journal brings a personal trade journal, account management, market research, review and risk tools into one organized workspace. The Windows desktop edition combines a local FastAPI service, a SQLite database, a React interface and a native WebView2 host. The Android companion supports a responsive paired interface and existing offline capabilities.

The application can be used independently of a broker for manual journaling. Authorized, supported connectors can read account information and import trading history. Actual trade execution occurs through the broker's official terminal, not a simulated journal order form.

## Key features

| Workspace | Capabilities |
| :--- | :--- |
| **Dashboard & Command Center** | Account performance, balance and equity, realized P/L, win rate, profit factor, drawdown, directional performance, funded allocation, calendar and animated metric instruments. |
| **Universal Broker Manager (Windows)** | Persistent native MetaTrader 5 and Match-Trader terminal profiles; separate browsing sessions for different account profiles, including accounts at the same broker. |
| **Trading Command Workspace** | Account selection, balance and equity freshness, open positions when available, risk readings, position calculator, session clocks and a daily checklist. |
| **Trade Journal & Review** | Manual records, screenshots, tags, notes, filters, review, CSV export and supported broker imports. |
| **Trading Accounts & Wallet** | Multiple account profiles, currency-aware balances, expenses, payouts and account performance. |
| **Funded Account Tracker** | Configurable rules, progress, drawdown monitoring, payouts and verified rule sources when available. |
| **Risk Manager** | Position sizing, exposure, account-specific limits and read-only warnings; no automatic enforcement of external orders by default. |
| **Live Charts & News** | TradingView widgets, persistent in-session chart workspace, native Forex Factory viewer on supported hosts and saved calendar import. Provider data availability varies. |
| **Analytics & Psychology** | Performance analysis, trading sessions, trade review, discipline, emotional check-ins and reports. |
| **Daily Habit Tracker & Calculator** | Daily routines, reflections, progress, arithmetic and percentage calculations. |
| **AI Trading Assistant** | Optional configured OpenAI, Claude or Ollama analysis, using the authorized data available to the journal. |
| **Appearance & Mobility** | 14 theme presets, sculpted 3D, configurable liquid glass, theme-aware motion, font scaling, responsive layouts and reduced-motion support. |
| **Data & Backup** | Local SQLite storage, backups, paired mobile access and optional authorized remote hosting. |

## What's new in Hybrid 7.2.1

- Standalone Windows source setup: no earlier journal installation required.
- Native Universal Broker Manager for multiple persistent, isolated MT5 and Match-Trader account profiles.
- Account-specific trading command workspace with freshness indicators, position tools and session clocks.
- Startup verifies the included frontend and authenticated local assets before opening the journal, rather than silently opening an incompatible earlier backend.
- Preserved existing data location, settings, premium themes and previous journal modules.
- Updated production assets for the Windows and paired Android interfaces.
- Windows setup and desktop-shortcut scripts, Android build configuration and GitHub Actions validation.

See [Standalone Setup](STANDALONE-SETUP.md) and [Workspace update notes](PATCH-7.2-TRADING-COMMAND-WORKSPACE.md).

## Interface gallery

These are historical screenshots of the retained visual system: the dashboard, command center and mobile previews are from Hybrid 7.0.7, supplied in the owner's recording; the liquid appearance previews are from Hybrid 7.1.4. Financial figures are test or example values, not live account results or performance claims. Fresh 7.2.1 native-device screenshots are pending.

| Sculpted 3D · Lime | Command Center · Lavender |
| :---: | :---: |
| <img src="docs/screenshots/dashboard-lime-historical.png" alt="Lime dashboard historical preview" width="480"> | <img src="docs/screenshots/command-center-historical.png" alt="Lavender command center historical preview" width="480"> |
| Raised clay cards and metric instruments | Portfolio and directional performance |

| Clean Glass | Classic Navy |
| :---: | :---: |
| <img src="docs/screenshots/liquid-clean.png" alt="Clean glass appearance controls, version 7.1.4" width="480"> | <img src="docs/screenshots/liquid-classic.png" alt="Classic navy appearance controls, version 7.1.4" width="480"> |
| Light frosted surfaces | Dark navy surfaces |

<div align="center">
<img src="docs/screenshots/mobile-dashboard-historical.png" alt="Historical responsive mobile dashboard" width="300">

**Mobile dashboard preview — Hybrid 7.0.7**

<sub>Earlier responsive interface shown for design reference. Paired Android assets have since been rebuilt, but the latest APK requires compilation, signing and device testing.</sub>
</div>

## Downloads

Visit [Releases](https://github.com/sivavarma6492/FX-TRADING-JOURNAL-HYBRID/releases) for packages after they are published.

| Package | Purpose |
| :--- | :--- |
| Windows standalone ZIP | Extract the project and run the included setup script; no previous installation needed. |
| Android APK | Build using the Android workflow; sign with the appropriate private key before installation. |
| Source code ZIP | Download from the repository's Code menu or a tagged GitHub release. |

Windows source and compiled web assets are included; no prebuilt signed Windows installer or new signed Android APK is claimed. See [Actions](https://github.com/sivavarma6492/FX-TRADING-JOURNAL-HYBRID/actions) for manual build workflows and [Android build instructions](android/BUILD.md).

## Technology stack

| Layer | Technology |
| :--- | :--- |
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Visualizations | Recharts, theme-aware CSS motion |
| Backend | Python 3.12, FastAPI, Uvicorn |
| Storage | SQLite, SQLAlchemy, Alembic |
| Windows | C# native WebView2 shell and local Python launcher |
| Android | Java companion, responsive paired React interface, embedded offline assets |
| Broker data | Authorized MetaTrader 5 and Match-Trader integrations; manual accounts |
| Charting | TradingView provider-hosted widgets |
| Optional AI | OpenAI, Anthropic Claude and local Ollama |
| Automation | GitHub Actions |

## Architecture

```mermaid
flowchart TD
    W["Windows desktop\nWebView2 host"] --> UI["React / TypeScript journal"]
    W --> T["Official MT5 / Match-Trader terminals\nIsolated broker profiles"]
    UI --> API["Local FastAPI backend"]
    A["Android companion"] -->|Paired access when host is available| API
    A --> CACHE["Existing offline data"]
    API --> DB[("SQLite journal")]
    API --> C["Authorized read-only broker connectors"]
    API --> R["Risk, analytics and funded rules"]
    DB --> B["Backup and restore"]
    C --> P["Broker services"]
    T --> P
    H["Optional continuously hosted service"] -.->|Authorized remote sync| API
```

Terminal authentication and journal synchronization are separate. Access to provider data depends on supported APIs and permissions. The optional hosted service is not provisioned by this repository.

## Run on Windows

### Requirements

Windows 10/11 x64, Python 3.12 x64, .NET Framework 4.8, Microsoft Edge WebView2 Runtime and internet access for first-time setup. Git and VS Code are optional tools for development. Node.js is only required for editing and rebuilding the React frontend.

### 1. Download the source

```powershell
git clone https://github.com/sivavarma6492/FX-TRADING-JOURNAL-HYBRID.git
cd FX-TRADING-JOURNAL-HYBRID
```

Or extract the Windows standalone ZIP and open the extracted project folder.

### 2. First-time setup

Back up any previous journal, close its windows, and stop its service before setup.

```powershell
.\Setup-FX-Journal.cmd
```

Approve the Microsoft WebView2 SDK setup (Y) if you want the native broker tabs. The setup creates a local Python environment, installs dependencies and opens the journal.

### 3. Daily launch and shortcut

```powershell
.\Start-FX-Journal.cmd
```

Optional desktop shortcut:

```powershell
.\Create-Desktop-Shortcut.cmd
```

To stop the journal service after closing its windows:

```powershell
.\Stop-FX-Journal.cmd
```

The native window includes broker profile management when native setup succeeds. Do not use Vite alone if you need native trading tabs.

### Development setup

Open the root folder in VS Code. The native Python launcher can also be started after setup:

```powershell
.\.venv\Scripts\python.exe .\windows\app\backend\website.py
```

Rebuild the desktop frontend with Node.js 24 and npm:

```powershell
cd desktop/frontend
npm ci --ignore-scripts --legacy-peer-deps
npm run build
cd ../..
python tools/prepare_desktop_assets.py
```

Stop the running app before replacing compiled assets.

## Android build

Android 8+ for the existing companion; native news and Match-Trader viewers require Android 9+. Use Python 3.12, Node.js 24, JDK 17+ and Android SDK platform 35 / Build Tools 35.0.0.

```powershell
cd android/paired-frontend
npm ci --ignore-scripts --legacy-peer-deps
npm run build
cd ../..
python tools/prepare_android_assets.py
python tools/build_android.py "$env:ANDROID_HOME" --editable
```

The output is an unsigned APK under `stage/android/`. The default compatibility build retains recovered native bytecode and compiles the current native extensions. The reconstructed full Java build is experimental. Use your existing private signing key for an in-place update; a different key cannot replace the installed app. Back up before updating and test on a physical device. See [Android build and signing](android/BUILD.md).

## Repository structure

| Directory | Contents |
| :--- | :--- |
| `desktop/frontend` | Editable desktop React interface |
| `windows/app/backend` | FastAPI, database migrations, providers, native host |
| `windows/app/dist` | Included production UI for the Windows launcher |
| `android/paired-frontend` | Editable paired mobile interface |
| `android/assets` | Embedded paired and offline assets |
| `android/native-source-reconstructed` | Reconstructed native Java source |
| `android/news-native-src` | Current native terminal/news extensions |
| `android/native-release` | Recovered compatibility bytecode and disassembly |
| `tools`, `installer`, `updates` | Build helpers and historical update tooling |
| `cloud-deployment` | Optional hosted backend configuration |
| `tests`, `docs`, `.github/workflows` | Tests, documentation and build workflows |

## Validation

| Verification | Result |
| :--- | :--- |
| Windows React & TypeScript production build | Passed |
| Paired Android React production build | Passed |
| Embedded Android desktop payload and CSP hashes | Passed |
| Standalone local backend startup and SQLite migration | Passed in isolated Linux test |
| Native broker isolation static tests | 8 passed |
| Command workspace model assertions | 16 passed |
| Windows native compile/installation on physical PC | Owner device verification required |
| Latest Android APK build, signing and physical installation | Not verified here |
| Real broker authentication and live synchronization | Authorized account/device verification required |
| GitHub Actions | Workflows included; check repository for actual run results |

Read [GitHub-ready test report](GITHUB-READY-TEST-REPORT.md), [standalone verification](STANDALONE-TEST-REPORT.md) and [known limitations](KNOWN-LIMITATIONS.md). Test fixture values are not live trading records.

## Privacy, integrations and limitations

- Journal readers are read-only by default. Broker trading takes place on the provider's official terminal; journal risk warnings do not guarantee enforcement of external trades.
- Broker login does not automatically authorize the journal's data connections. Individual brokers, servers and account types determine supported access.
- TradingView data may be delayed or restricted. Session clocks are indicative, not official broker hours.
- With a laptop powered off, continuous synchronization requires an authorized, always-on service; local cache is not a live feed.
- Funded rules require verified account-specific sources or manual configuration. Do not treat estimates as official breach or payout decisions.
- Keep broker credentials, API keys, signing keys, session folders, personal databases and backups out of Git.
- Existing Windows user data is stored separately under `%APPDATA%\FX-TRADING JOURNAL\data`, and native profile state under `%LOCALAPPDATA%\FXJournalWeb`. Back up privately before changing devices.
- Android native host behavior is not identical to Windows. Offline and paired capabilities differ.
- Review dependency/asset redistribution rights and decide licensing before distributing. No license is assigned by this source bundle.

## Documentation

- [Standalone Windows setup](STANDALONE-SETUP.md)
- [Android build and signing](android/BUILD.md)
- [Universal Broker update](PATCH-7.2-UNIVERSAL-BROKER-EDITION.md)
- [Trading Command Workspace update](PATCH-7.2-TRADING-COMMAND-WORKSPACE.md)
- [GitHub publishing guide](GITHUB-PUBLISH.md)
- [Change log](CHANGELOG.md)
- [Known limitations](KNOWN-LIMITATIONS.md)
- [Test results](GITHUB-READY-TEST-REPORT.md)
- [Screenshot provenance](docs/screenshots/README.md)

## Roadmap

- Physical Windows and Android verification and reproducible signed releases.
- Expanded authorized provider and broker integrations.
- Improved performance analytics and mobile usability.
- Optional, secure always-on synchronization and recovery diagnostics.

---

<div align="center">

**FX Trading Journal · Hybrid 7.2.1**  
A personal trading management software project by Siva Varma.

</div>
