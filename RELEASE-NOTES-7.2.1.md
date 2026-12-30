# FX Trading Journal Hybrid 7.2.1

**Universal Broker & Command Workspace Edition**

This source release combines the existing trading journal with a standalone Windows setup, multi-account broker workspaces and the updated paired Android interface.

## Highlights

- Standalone Windows setup and desktop shortcut; no earlier FX Journal installation required.
- Persistent, isolated MetaTrader 5 and Match-Trader broker profiles in the native Windows host.
- Account-specific Trading Command Workspace: balance/equity freshness, open positions when available, risk readings, position sizing, session clocks and daily checklist.
- Dashboard, trade journal, analytics, funded account tracker, psychology, Daily Habit Tracker, calculator and saved calendar import.
- Preserved responsive layout, 14 theme presets, sculpted 3D cards and configurable liquid-glass motion.
- Compiled desktop UI and updated embedded paired Android assets.
- GitHub Actions workflows for source validation and manual release builds.

## Windows installation

1. Extract the Windows standalone ZIP to a permanent folder.
2. Install Python 3.12 x64 and Microsoft Edge WebView2 Runtime if missing. Windows 10/11 x64, .NET Framework 4.8 and internet access are required for setup.
3. Back up your current journal and close its windows before running `Setup-FX-Journal.cmd`. Choose Y to set up the native broker tabs.
4. Launch subsequently with `Start-FX-Journal.cmd`. Use `Create-Desktop-Shortcut.cmd` if desired.

See the included setup guide. This is a runnable source package, not a signed MSI or EXE installer.

## Android

Build the current Android APK using the repository's **Android unsigned APK** workflow. Sign the artifact with your own private key before installation. The latest APK compilation and physical-device verification are pending. Do not upload an older APK as 7.2.1. Use the same original signing key for updates to an existing installation.

## Verification and limitations

Production React builds, embedded mobile asset checks, isolated local server startup and migration, eight broker isolation static tests and sixteen workspace model assertions passed in prior source validation. Windows native/device testing, latest APK build and signing, and live authorized brokerage connectivity require verification. Journal connectors are read-only by default; official terminal sign-in and journal data synchronization are separate. Continuous sync while the PC is off requires a supported always-on service.

Keep personal trading records, broker sessions and credentials, and signing keys out of public repositories and release assets.
