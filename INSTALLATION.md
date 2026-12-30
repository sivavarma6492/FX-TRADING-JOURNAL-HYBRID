# Current standalone source install (7.2.1)

Use [STANDALONE-SETUP.md](STANDALONE-SETUP.md) first. No previous installer is needed to run the included source launcher. Historical installer/rebuild information follows.

# Hybrid 7.1.11 upgrade

Close the journal and run FX-Journal-Desktop-Setup-7.1.11.exe. The installer preserves the database and creates a verified upgrade backup. Android paired build: FX-Journal-Android-7.1.11.apk. See [PATCH-7.1.11.md](PATCH-7.1.11.md).

## 7.1.10 Windows hotfix (current)

Install FX-Journal-Desktop-Setup-7.1.10.exe over 7.1.9 without uninstalling. Back up first, close the journal, and follow [PATCH-7.1.10.md](PATCH-7.1.10.md). Existing Android 7.1.9 remains unchanged.

## 7.1.9 upgrade (current)

1. Back up your journal from the existing app. Close it and any old journal windows.
2. Run FX-Journal-Desktop-Setup-7.1.9.exe as the same Windows user; do not uninstall the previous version. The installer backs up the SQLite database and forwards the old journal launcher.
3. Open the desktop shortcut. In Match-Trader choose FTM sign in, or Other brokers. Use Link account / balances to manage authorized read-only data connections. See PATCH-7.1.9.md.
4. On Android install the 7.1.9 APK over the compatible previously signed build after backup; do not uninstall to bypass a signature error. Paired/hosted journal uses updated account UI; existing separate native direct mode remains.
5. Verify your account identity, actual balances and imported history. Neither the real Windows installation nor live account synchronization was tested here.

Historical installation notes follow.

**7.1.8 native terminal update:** See [PATCH-7.1.8.md](PATCH-7.1.8.md) for the direct Match-Trader launcher, broker shortcuts, Android support and limitations.

# Installation / rebuild / configuration

## Windows: upgrade from Hybrid 6.7.1 through 7.1.4
1. In the current journal, use Back up now and keep an external copy of important data, attachments, and preferences. Do not uninstall it.
2. Close the journal window. Use Start > Stop Journal if the local service remains running. The 7.0 installer is designed to stop only the known journal service, not MT5.
3. Extract the supplied Windows ZIP, run FX-Journal-Desktop-Setup-7.1.5.exe, and install for the same Windows user.
4. Open the desktop shortcut. If startup fails, check %LOCALAPPDATA%\FXJournalWeb\startup.log and upgrade-7.1.5.log. Do not delete the data directory or old installation.
5. Open Appearance > Liquid Glass in all themes and select Premium liquid panels (recommended). The existing theme, original layout and enable/disable choice are retained. Quiet charts & tables is on by default.
6. Confirm account list, journal history, settings, and balances against your previous build before relying on reports or risk monitoring.

This installer has not been executed on a real Windows machine in this environment. It is unsigned, so Windows may show a publisher warning; download only from the provided release and verify the checksum. Edge or Chrome is recommended for the dedicated browser app window. A previous Windows executable is retained for diagnosis. Do not launch an older backend against an upgraded database; use a separate test profile or explicitly restore a verified pre-upgrade copy with the old release if rollback is required.

The installer creates a SQLite snapshot in the data/backups directory before switching launchers; the backend also creates a separate migration backup. Account credentials, settings, screenshots and other files remain in the normal existing data/profile locations.

## Android 7.1.5 (in-app news; official trading remains external on mobile)
Back up existing journal data. Install the supplied APK over the previous signed release, not after uninstalling. Its signing certificate matches the 6.7.1 APK used for this upgrade. If Android refuses the update, do not uninstall to bypass the warning; check package/signing compatibility first. Enable install from your selected trusted source only as needed. Verify your previously saved data and pair using the existing desktop link. New professional modules are available in paired mode; native direct/offline mode retains its previous modules with additional narrow-screen layout safeguards. Physical Android installation and upgrade require device testing.

## Live Charts
The Windows chart uses a separate explicit loopback listener. If the local chart service is unavailable, use Reload or restart the journal. If the external chart provider is unavailable, check your Internet connection. Android uses its existing isolated native TradingView chart launcher.
Open Trading Terminal / Live Charts; the official embedded TradingView chart defaults to OANDA:XAUUSD. Use its own built-in symbol, timeframe and indicator controls, where supported. Internet access is necessary. Data may be delayed depending on provider, instrument and entitlement. The chart is isolated from private journal credentials; there is no embedded full trading portal, no broker order interface, no artificial price fallback. A TradingView subscription does not grant general external market data API access.

## News and economic calendar
See PATCH-7.1.5.md. Windows News can enable the native Forex Factory tab, Android 9+ uses an isolated viewer. The provider controls availability. Weekly JSON import remains available.

## Broker connectivity
MT5, TradeLocker and Match-Trader use the existing read-only connection screens. The optional new Trading Workspace opens the official broker web terminal for manual trading independently of those read-only connectors. Verify broker/server/login and the correct journal account before syncing. Reuse your legitimate provider access, not shared passwords. Desktop-local MT5 requires a running supported Windows terminal. When the laptop is off, live synchronization needs a supported hosted connector or continuous authorized service; existing cloud configuration remains available but this release does not supply new hosting or pay for services. Direct mobile access to the MT5 app is not provided.

## AI
The existing Ollama integration is retained for compatible local models. In the desktop AI assistant, select Claude or OpenAI, enter a valid API key and model identifier from your provider, save, then choose an account and explicitly consent before sending a report analysis. Windows Credential Manager/keyring stores the credential, not renderer code. The cloud providers may charge for usage. Only journal summaries, selected request text and applicable psychology summaries are sent; do not put secrets in the prompt. This feature has no execution capability and no separate real-time market feed. Provider responses are unverified informational output. No user keys or live provider calls were used in release tests.

## Source rebuild

Desktop frontend:
    cd desktop/frontend
    npm ci
    npm run typecheck
    npm run build

Windows installer:
1. Install Python 3.12 x64, NSIS and 7-Zip.
2. Obtain the original FX-Journal-Hybrid-Windows-6.7.1-TradingView-Charts.zip from your Library, extract the installer with 7-Zip, then locate its versions/6.7.1 payload.
3. From project root, execute:
    python tools/prepare_windows.py "/path/to/extracted/versions/6.7.1" --editable
   Omit --editable to use the shipped compiled 7.1.5 UI. The helper validates the original runtime against the retained manifest.
4. From installer directory execute:
    makensis launch.nsi
    makensis root.nsi
    makensis forward.nsi
5. From project root execute:
    python tools/refresh_windows_manifest.py
6. From installer directory execute:
    makensis installer.nsi
   The installer is generated in stage. The helper writes no actual installed DB. Build/test in a separate Windows profile before using it with personal data.

Android:
Install JDK and Android SDK platform 35 / build-tools 35.0.0. The native bytecode is exactly the previous 6.7.1 DEX; new behavior is primarily a web asset upgrade.
    cd android/paired-frontend
    npm ci
    npm run build
    cd ../..
    python tools/prepare_android_assets.py
    python tools/build_android.py "/path/to/Android/Sdk" --editable
Omit the asset-preparation step and --editable to use the shipped APK assets. The result is unsigned. Sign with your existing legitimate keystore for in-place updates; a different signing key cannot update the previous app. No private key or password is included.

Backend tests:
Install compatible Python dependencies in an isolated virtual environment using windows/requirements-release.txt as release inventory (Windows-only MT5 package may be unavailable on Linux). Run python tests/test_professional.py. Fixtures use a temporary database only. See TEST-REPORT.md.


## Spotify listening panel and market research
See PATCH-7.0.5.md for how to use the headphones button, paste a share link, configure the existing model, connect an actual MT5 account, choose exact broker symbols and scan. All market analysis is read-only; market snapshots need the connected Windows terminal. AI commentary is explicitly requested on Windows; the scanner can be read from a paired device when its backend supports the new endpoint. No account trading permissions are added. Appearance > Premium graph & icon motion controls the new animation layer; the older interface animation option stays separate.

## Adaptive Dashboard motion
Appearance Studio → Premium graph & icon motion → Cinematic HUD. Theme-specific contrast adaptation is automatic. Subtle transitions and the off setting preserve compact display. See PATCH-7.0.7.md.

### New 3D appearance
Open Appearance Studio → Sculpted 3D · Lime or Sculpted 3D · Lavender. Switch back to any existing theme whenever you want. No database migration is required for this visual upgrade.


## 7.1.4 Premium Liquid Panels
See PATCH-7.1.4.md for panel motion, previous styles and quiet data-surface controls.

## 7.1.1 Permanent Windows Trading Workspace
See PATCH-7.1.1.md for the optional native setup and prerequisites; existing native configuration is retained.

## Historical 7.1.0 Unified Trading Workspace
See PATCH-7.1.0.md for broker URLs, same-account login, sync setup, Windows in-app terminal and Android limitations. The official remote web terminal handles manual orders; the journal API remains read-only.

Android rebuild now requires javac or --ecj PATH and SDK d8. The original DEX is retained and the news classes have a second DEX.

## Upgrade to 7.1.6
Back up the existing journal with Backup and Restore, shut the journal down, then run the 7.1.6 installer. Do not uninstall or delete the existing data directory. For the phone, install the signed upgrade APK over the existing app and pair/refresh as necessary. See docs/provider-rule-import.md.

## Upgrade to Hybrid 7.1.8
Create a backup from your current app. Close it fully. Run the 7.1.8 installer over the existing Windows install (do not uninstall first). The app makes an additional backup before upgrading database revision 0010 to 0011. The new migration adds separate tables, keeping the existing trades/account/theme records. Android: install the matching signed APK over the previous app and preserve its data; do not uninstall. The Android physical-device upgrade still needs validation.

The Match-Trader connector requires the official read-only Trader API account token. If the API Access menu is unavailable, use the statement import option. See [provider guide](docs/MATCH-TRADER-7.1.8.md) and [cloud deployment guide](cloud-deployment/README.md). Use the existing MT5 connector as before. The cloud and local journals do not automatically merge and hosting is not activated by installing the desktop program.
