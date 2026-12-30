# Hybrid 7.1.8 verification report — 29 December 2026

| Verification | Result |
|---|---|
| Desktop TypeScript and Vite production build | PASS |
| Paired Android TypeScript and Vite production build | PASS |
| Native launcher configuration tests | PASS — 6 tests; no URL setup; existing settings; Forex Factory purpose; MT5 URL requirement; unsafe URL rejection; provider launch address |
| Match-Trader provider tests | PASS — 9 isolated fixture tests covering duplicate prevention, two brokers with same login, history, migration, risk, retry, token expiry and statement import |
| Hosted authentication/security test | PASS — 1 isolated in-process test |
| Windows payload verification and 7.1.7 upgrade backup | PASS — 3,168 files; temporary SQLite fixture backup verified; original DB and settings unchanged; prior launcher forwarded |
| NSIS Windows installer packaging / archive integrity | PASS — 7-Zip verified 3,173 files |
| Android Java/DEX compilation, packaging, alignment and signing | PASS — v2/v3 signature verified, identical signing certificate to 7.1.7, package com.sivaaho.fxjournal.mobile, versionName 7.1.8, versionCode 42 |
| Windows C# host compilation and actual WebView2 navigation | NOT RUN — Linux build environment; compiled on Windows by existing SDK setup; verify on user's PC |
| Real broker login, two live FTM accounts, provider account switching, order placement | NOT RUN — authorized broker account/device required; no orders sent |
| Physical Android viewer navigation/login and upgrade | NOT RUN — device required |
| Actual cloud deployment / laptop-off sync | NOT RUN — hosting and provider permission required; 7.1.7 configuration preserved |
| Real user database | NOT ACCESSED — temporary database used for migration and backup checks |

No mock market data is used in production. Provider tests use isolated fabricated fixtures only. Prior test report retained in BASE-7.1.7-TEST-REPORT.md. Existing large-bundle and Android deprecated API warnings remain.

Reproduce: python -m unittest discover -s tests -p 'test_native_match_launcher_718.py' -v; python -m unittest discover -s tests -p 'test_matchtrader_717.py' -v; python -m unittest discover -s tests -p 'test_hosted_matchtrader_717.py' -v.
