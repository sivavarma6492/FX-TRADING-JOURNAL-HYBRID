# Hybrid 7.1.2 — Liquid Glass validation

Tests executed with temporary journal data and Chromium; no real trading accounts, financial data, credentials or orders accessed.

| Test | Result |
|---|---|
| React TypeScript and Vite desktop build | PASS, existing bundle-size warning |
| Paired Android React TypeScript and Vite build | PASS, existing bundle-size warning |
| All 14 themes | PASS, actual canvas pixels present and changing over time on each skin; selected intensity persisted across theme switches |
| Disable effects and reduced motion | PASS, canvas hidden and effect remains disabled after reload |
| Performance mode and idle | PASS, canvas pixel budget enforced, overlay cleared after idle; non-interactive pointer events and aria-hidden verified |
| Real desktop journal navigation | PASS, dashboard metric, sidebar and Trading Workspace effects without page JS exceptions |
| Mobile Chromium 390px viewport with touch | PASS, touch ripple visible and no horizontal overflow |
| Actual generated Android standalone appearance asset | PASS, tap ripple visible in Chromium (not physical Android) |
| Existing native workspace frontend/backend regression | PASS, URL validation, independent settings, route auth/origin/consent guards, existing chart listener, saved URL/selection/forget and mock native message contract |
| Upgrade from 7.1.1 | PASS, previous database/settings byte-identical and SQLite snapshot verified, prior launcher forwarded, saved native workspace retained |
| Windows NSIS installer | PASS, compiled and extracted, 3,163 payload SHA-256 hashes verified |
| Signed Android APK | PASS, package identity com.sivaaho.fxjournal.mobile, version 7.1.2 (36), prior signing certificate matches 7.0.7, unchanged DEX, ZIP integrity, effect code in paired and standalone assets and inline-script CSP hashes verified |

Initial phone test selected a hidden desktop sidebar label; corrected the locator. A second mobile test found touch pointer-out removed the ripple immediately; corrected the touch-specific pointer-out handling. Then reran all theme, mobile and native-workspace tests against the final rebuilt package.

The tests verify a mouse/touch-reactive decorative layer, not a physical fluid model or changes to prices, charts or broker content. No backend or data migrations needed.

## Still requires physical device testing
Actual Windows install/WebView2 rendering and the 7.1.1 native host login, provider-session retention and trading, physical Android install-over-existing and Android WebView/device performance, actual broker synchronization and orders. No real provider login or order was performed. Existing browser fallback remains. Settings do not cross separate browser profiles/devices automatically.
