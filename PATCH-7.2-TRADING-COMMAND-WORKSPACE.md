# Hybrid 7.2 — Trading Command Workspace

This feature update extends the existing 7.1.11 fixed Universal Broker Edition.
Installed runtime version stays 7.1.11 for compatibility with its signed/revision-checked updater.
No schema changes or new broker authentication mechanisms.

## Changes
- Trading Workspace is now an account-specific command center with balance, equity, floating P/L,
  account freshness, open positions, risk monitoring and links to existing isolated broker profiles.
- Existing Terminal setup is available inside the new workspace.
- Position calculator uses the existing risk calculation endpoint, with matched MT5 specifications
  or user-supplied verified instrument specifications.
- Daily checklist is persisted locally, separately by account and date.
- Session clocks use time-zone/DST-aware local timing, and are indicative.
- Import saved Forex Factory calendar JSON; open the real provider page using the existing native shell.
- Responsive theme-aware glass styling and reduced-motion support. Existing themes preserved.
- Windows host adds just the scoped "show-brokers" command to the existing native message handler.
- Desktop and paired Android React frontend changes included. No new native Android APK.

## Verification
- Desktop TypeScript and Vite build: PASS.
- Paired mobile frontend TypeScript/Vite build: PASS.
- Model assertions: PASS (16: identity, freshness, simulation rejection, risk, timezone/DST/weekend).
- Chromium browser test: PASS (isolated test-only payloads; switching, native dispatch, checklist,
  calculation, calendar import, navigation, mobile layout and offline state).
- Temporary installation test: PASS (checksums, install, repeat install, restore, unknown revision refusal,
  unchanged data fixture).
- Native Windows C# compiler and broker registry preflight: required on user's machine before install;
  not executed in this Linux environment. Actual broker account and phone APK not tested.

See updates/trading-workspace/README.txt for safe installation. Use the original unmodified
Universal Broker Windows folder as the baseline for the updater test:
`python tests/test_workspace_updater.py path/to/baseline/windows updates/trading-workspace`.
For the browser test: build the frontend, install Python Playwright and use a compatible Chromium
installation, then run `FXJ_CHROMIUM=/path/to/chromium python tests/test_trading_workspace_browser.py`.
Use `node tests/test_command_workspace_model.mjs` for the model test.

The connector, existing broker sync settings and broker permits still determine available data.
No automatic order execution, no verified live account claims, no cloud service.
