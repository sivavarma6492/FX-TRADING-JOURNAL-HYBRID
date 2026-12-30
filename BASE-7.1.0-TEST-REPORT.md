# 7.1.0 validation
All tests used a temporary profile and data; no real account, password, API key, market feed or order was used.

| Test | Result |
|---|---|
| Desktop TypeScript + Vite build | PASS |
| Paired Android TypeScript + Vite build | PASS |
| Python broker URL validation | PASS, rejected HTTP, local/IP, URL credentials, fragments, token query, nondefault port, encoded path, script scheme |
| Windows installer compilation/extraction | PASS, all 3,161 payload SHA-256 hashes verified |
| Test upgrade path from 7.0.8 directory | PASS, DB and settings byte-identical, SQLite backup verified, old launcher replaced with forwarding launcher |
| Actual packaged local server socket | PASS, validated exact origin wrapper CSP, denied journal API on isolated listener and unauthorized chart-origin discovery, existing TradingView shell served |
| Browser workspace | PASS using a locally intercepted explicitly labeled HTML fixture, not a broker site: official URL validation, save, separate MT5/Match-Trader preferences, reload, nested frame, expand/escape, forget, no horizontal overflow at 360px, no page errors |
| APK asset compilation/packaging | PASS, native bytecode retained, release signature verified and certificate matched existing 7.0.7 |
 
Initial tests found percent-formatting in the static wrapper stylesheet returned HTTP 400; fixed and re-tested. Browser fixture text encoding was also corrected. No market data or orders are simulated by this feature.

## Not verified
Real provider login, browser cookie / embedding policy, order creation/execution/closure, prop firm permissions, actual Windows installation and Android device rendering, actual MT5/Match-Trader account and synchronization, Android new workspace interactions on a physical device. The separate official-site fallback is provided on supported desktop/browser surfaces, with a manual browser route on native Android. No claims of automatic risk enforcement, arbitrary broker embedding or direct mobile execution. Prior mobile tests are described in BASE-7.0.8-TEST-REPORT.md.
