# Standalone source edition 7.2.1

For a fresh Windows install directly from this source folder, run **Setup-FX-Journal.cmd** and then **Start-FX-Journal.cmd**. See [STANDALONE-SETUP.md](STANDALONE-SETUP.md). No previous journal installer required.

# FX Trading Journal Hybrid 7.1.11 — Persistent Live Charts & Daily Progress

Read [PATCH-7.1.11.md](PATCH-7.1.11.md) for Live Charts retention, Calculator, Daily Habit Tracker and TradeLocker navigation removal. See [TEST-REPORT.md](TEST-REPORT.md) for test results and limitations.

# Windows hotfix 7.1.10

Corrects Match-Trader native toolbar layout and sign-in popup handling. See [PATCH-7.1.10.md](PATCH-7.1.10.md) and [TEST-REPORT.md](TEST-REPORT.md). Windows runtime and real FTM sign-in tests remain pending. Android 7.1.9 remains compatible with the unchanged existing synchronization architecture.

> Hybrid 7.1.9: See [PATCH-7.1.9.md](PATCH-7.1.9.md) for verified account readings, the cleaner terminal toolbar, and account authorization limitations.

**7.1.8 native terminal update:** See [PATCH-7.1.8.md](PATCH-7.1.8.md) for the direct Match-Trader launcher, broker shortcuts, Android support and limitations.

# FX Trading Journal Hybrid 7.1.5 — Professional Trading OS

Version 7.1.5 adds a permanent in-app Forex Factory calendar and market news tab on Windows and an isolated viewer on Android 9+. Version 7.1.4 adds Premium Liquid Panels: real spring-driven panel geometry and full-surface moving reflections across every existing theme. Version 7.1.3 replaces sharp pointer ripples with gentle, theme-aware flowing waves, optional soft shimmer, quiet charts and tables, and calmer default motion. Version 7.1.2 adds a separate optional, pointer-reactive Liquid Glass layer across all 14 existing themes, with mobile tap effects and persistent independent appearance controls. Version 7.1.1 adds optional persistent native Windows WebView2 trading tabs, keeping 7.1.0 intact and avoiding the nested iframe. Version 7.1.0 adds the official broker Trading Workspace for configurable MT5 and Match-Trader web terminals. Version 7.0.8 improves phone layout across all existing pages, with responsive controls, compact calendar readings and exact tap-to-view P/L, and a scroll region separated from the bottom navigation. Version 7.0.7 introduces the two optional Sculpted 3D themes, the adaptive Command Center-style Dashboard, theme-contrast instruments and shared cinematic motion. Version 7.0.6 introduced directional bias and continuous kinetic analytics. Version 7.0.5 introduced the Spotify listening dock and real-broker market research scanner. Version 7.0.4 redesigns seven journal management workspaces with category-specific SAAHO panels. Version 7.0.3 redesigns the three SAAHO workspaces and adds News and a unified Funded Account page. It builds on the 7.0.2 Windows chart connection patch of 7.0.1, which was an in-place patch of 7.0.0, which was an additive release based on the recovered Hybrid 6.7.1 TradingView Charts source and release payload, not a standalone replacement journal. The original layout remains available. Premium Glass is optional. No real trading data, API keys, or signing keys are included.

## Start here
- **PATCH-7.1.5.md** — official in-app Forex Factory.
- **PATCH-7.1.4.md** — premium mouse-responsive liquid panel motion, settings and upgrade.
- **PATCH-7.1.3.md** — Calm Water Edition, appearance settings and upgrade notes.
- **PATCH-7.1.2.md** — all-theme water-like effects, desktop and mobile setup.
- **PATCH-7.1.1.md** — permanent Windows trading terminals, setup and fallback.
- **PATCH-7.1.0.md** — official web terminal workspace, same-account login and sync.
- **PATCH-7.0.8.md** — phone-wide layout improvements, installation and validation.
- **PATCH-7.0.7.md** — Sculpted 3D themes, adaptive Dashboard, motion styling and upgrade notes.
- **PATCH-7.0.4.md** — seven redesigned professional workspaces.
- **PATCH-7.0.3.md** — reference-matched workspaces, news, and funded-account consolidation.
- **PATCH-7.0.2.md** — local chart socket correction, upgrade and verification.
- **PATCH-7.0.1.md** — new grouped sidebar and funded broker account workflow, upgrade and verification.
- **INSTALLATION.md** — Windows and Android installation, 6.7.1 upgrade, rebuild procedures, API configuration.
- **CHANGELOG.md** — implemented changes and existing modules retained.
- **TEST-REPORT.md** — executed tests and unverified areas.
- **KNOWN-LIMITATIONS.md** — open requirements and boundaries.
- **BASE-6.7.1-README.md**, **BASE-6.7.1-VERIFICATION.md** — provenance of the previous source recovery.

## Directory structure
| Path | Contents |
| --- | --- |
| desktop/frontend | Editable React/TypeScript, Vite, Tailwind, Recharts desktop source |
| windows/app/backend | Python/FastAPI, SQLAlchemy, SQLite, Alembic migrations and broker connectors |
| windows/app/dist | Exact packaged 7.1.5 desktop UI |
| windows/upgrade-manifest.json | Hashes of the full packaged Windows release |
| windows/base-upgrade-manifest.json | Hashes of original 6.7.1 runtime payload |
| android/paired-frontend | Editable React/TypeScript phone-paired frontend source |
| android/assets | Packaged Android web assets, offline UI and chart resources |
| android/native-release | Unmodified 6.7.1 native bytecode and disassembly |
| android/native-source-reconstructed | Recovered native Java reference, not guaranteed equivalent to original |
| android/native-source-reference-5.8, android/legacy-offline-source-reference | Prior native and standalone UI sources, retained for development |
| installer | NSIS launcher and installer source |
| tools | Staging, integrity and Android build helpers |
| tests | Isolated backend upgrade/feature tests |
| historical-electron-4.0.2 | Historical Electron source, not the current Windows launcher |

The actual 6.7.1 packaging uses a dedicated private Chromium-family browser app window and bundled Python, rather than the earlier Electron runtime. This architecture remains the fallback; the optional native WebView2 host is added without replacing the existing backend or database.

## Build and test
See INSTALLATION.md. Dependencies are described by npm lockfiles and windows/requirements-release.txt. The Windows runtime and Android signing key are not included in the source archive. The Windows 7.1.2 installer and signed Android 7.1.2 APK are packaged separately. The optional native Windows host compiles on the user PC after consent; existing 7.1.1 native installation is reused. The Android paired UI is updated; native offline mode receives new material styling and retains its previous layouts and features. The original 6.7.1 release payload is necessary if rebuilding Windows with its exact bundled runtime.

## Data
Existing Windows data remains under %APPDATA%\FX-TRADING JOURNAL\data. The migration to revision 0011 adds tables and columns without rewriting historical trades. The installer and backend create backups before upgrading. The previous browser profile is retained for preferences. The Android application uses its existing package identity and release signing certificate; never uninstall to upgrade without a backup.

All new financial displays read journal records or clearly identified saved account snapshots. No fake trades or market prices are shipped.

See PATCH-7.0.7.md for the adaptive dashboard and animation settings; PATCH-7.0.6.md explains Directional Bias.


## 7.1.0 Unified Trading Workspace
See PATCH-7.1.0.md for broker URLs, same-account login, sync setup, Windows in-app terminal and Android limitations. The official remote web terminal handles manual orders; the journal API remains read-only.

## Hybrid 7.1.8 — Multi-Platform Cloud Integration Edition
See [the connection guide](docs/MATCH-TRADER-7.1.8.md), [cloud deployment](cloud-deployment/README.md), [release notes](PATCH-7.1.8.md), and [test report](TEST-REPORT.md). The download includes both existing desktop and Android source configurations.
