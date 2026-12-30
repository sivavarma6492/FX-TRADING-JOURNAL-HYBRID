# Hybrid 7.1.1 test report

All tests used temporary data, test public-domain URL strings, and a browser bridge test fixture. No real broker login, financial account or transaction was accessed.

| Test | Result |
|---|---|
| Desktop TypeScript/Vite production build | PASS; existing large bundle warning remains |
| URL validation and settings normalization | PASS: insecure/local/IP/credential-bearing URLs rejected; distinct verified public URLs, allowlisted appearance values retained; error fallback checked |
| Upgrade from 7.1.0 using the extracted payload | PASS: 3,163 manifest entries; SQLite backup verified, source DB and settings byte-identical, old launcher forwarded |
| Actual local server | PASS: authentication/session and same-origin request guards, setup consent check, saved settings, existing separate TradingView chart listener |
| Chromium frontend test | PASS: save two URLs independently, reject bad address, open sends expected native messages (test bridge only), navigate to Dashboard and back, restore last selection, reload, forget one URL, other persists, 360px width and no JS page errors |
| NSIS installer compiled | PASS |
| Extracted installer file verification | PASS: 3,163 payload hashes verified |

## Not tested
Windows WebView2 host compilation, pinned SDK download/signature verification on Windows, actual Windows installation, top-level native provider rendering, real provider login/popup/redirect support, order execution, session persistence on actual WebView2, manual trade synchronization and real account mapping require testing on the user's Windows laptop. Neither MT5 nor Match-Trader trading was attempted. No Android APK is built in this release. The source remains retained.

The real Windows build path includes a user-approved first-run compiler and Microsoft SDK download; the installer does not bundle a pre-compiled native executable. This patch intentionally adds no fake data or automatic order API. See PATCH-7.1.1.md for prerequisites and fallback.
