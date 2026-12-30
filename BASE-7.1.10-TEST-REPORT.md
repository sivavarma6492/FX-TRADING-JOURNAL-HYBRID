# Hybrid 7.1.10 — Test report

| Check | Result |
| --- | --- |
| Desktop React TypeScript/Vite production build | Passed |
| Native source regression checks (layout rows, deferred approval, popup, close/recovery, restricted credentials, no replay) | 5 passed; source checks, not native execution |
| Native launcher settings/URL validation tests | 6 passed |
| Match-Trader, hosted integration and provider rules tests | 38 passed (isolated fixtures) |
| Installer staged integrity | 3,168 files verified |
| 7.1.9 upgrade logic | Passed in temporary install: existing SQLite file byte-for-byte unchanged, backup row verified, preference file retained and legacy launcher redirected |
| Installer packaging | NSIS build passed; 7-Zip test: Everything is Ok, 3,173 files |
| Actual C# compilation, Windows installation, WebView2 layout, sign-in, popup and recovery | Not executed — Windows and installed Microsoft SDK/runtime required |
| Actual FTM authentication, both accounts, live balance/trades | Not executed — authorized account required |
| Android APK | Unchanged (7.1.9); no new Android release |

No user data, real credentials, market orders or live broker API calls were used. No database migration. Existing Vite bundle-size and Starlette deprecation warnings remain. The source changes target likely causes but the user's crash was not reproduced in this environment.
