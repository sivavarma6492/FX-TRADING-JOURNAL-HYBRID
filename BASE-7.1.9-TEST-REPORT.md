# Hybrid 7.1.9 — verification report

| Check | Actual result |
| --- | --- |
| Desktop React TypeScript/Vite production build | Passed |
| Paired Android React TypeScript/Vite production build | Passed |
| Existing Match-Trader, hosted, provider rules and native launcher tests | 21 passed (isolated fixtures) |
| New partial-data, permission, rate-limit and nullable metadata tests | 5 passed (isolated fixtures) |
| Installer staged integrity / backup / 7.1.8 transition | 3,168 files verified; temporary SQLite database unchanged byte-for-byte; backup row verified; prior launcher redirected |
| Windows NSIS installer archive integrity | 7-Zip reported Everything is Ok (3,173 files) |
| Android compilation, package and signature | APK built; apksigner v2/v3 verify passed |
| Native Windows C# host runtime, actual Windows installer startup | Not executed — Windows device required |
| Actual FTM and other accounts, broker sign-in and trade history | Not executed — authorized live account required |
| Physical Android upgrade/sign-in | Not executed — device required |
| Cloud laptop-off synchronization deployment | Not executed — hosted service/permissions required |
| Tokenless terminal sign-in → automatic journal data connection | Not implemented — broker-authorized delegated login or supported credential API needed |

No live orders were submitted. No user database or real credentials were used. Test responses are isolated fixtures; production uses official provider APIs. No schema change. Vite reports existing large bundles; Android compile reports deprecated API warnings. The actual browser login and broker authorization are different from test fixture authentication.
