# Hybrid 7.1.11 — Verification report

Executed in the build environment:
- Desktop TypeScript typecheck and Vite production bundle: PASS.
- Paired Android frontend TypeScript typecheck and Vite production bundle: PASS.
- python tests/test_habits_7111.py: PASS (2 real temporary SQLite + FastAPI tests: history, completion streak, carry-forward checklist, update, invalid data, preservation of unrelated trade and preference records).
- Full backend lifespan against an isolated temporary SQLite database: PASS. Existing migration chain through 0011 applied, habit GET/PUT returned 200, streak computed, schema remains 0011. No schema change introduced for this release.
- node tests/test_chart_calculator_7111.cjs: PASS. Arithmetic precedence, decimal/percentage calculations, input validation, widget config with qualified NSE symbol, official provider host, source-level stable mounting structure and updated routes in both frontends. Not an actual visual widget/browser test.
- python tests/test_native_signin_7110.py: 5 existing source guards passed.
- Windows installer compiled from original release runtime with new frontend and backend, 3,170 payload hashes verified. NSIS binary archive integrity passed with 7-Zip.
- Upgrade test using a temporary old 7.1.10 installation: PASS. Original SQLite bytes unchanged, verified readable backup, old launcher repointed and original preserved.
- Android APK compile/alignment/signature verification: PASS; package version 7.1.11, version code 45; v2/v3 signature verified. Existing native chart Activity lifecycle unchanged.
- No live market data or login credentials were used in tests.

Pending actual device testing:
- Windows installation/run on a physical Windows PC and chart drawing/zoom preservation using the live embedded TradingView widget. Chromium/WebView2 runtime unavailable in this Linux build environment; we verified route structure and compiled bundles only, not actual widget rendering.
- Real NSE symbol availability remains provider controlled; external official chart can require sign-in or data rights.
- Android physical-device upgrade, paired habit write, UI responsiveness and provider login.
- Existing real MT5 / Match-Trader accounts and balances need user verification on the upgraded device. No claim of live broker testing.
