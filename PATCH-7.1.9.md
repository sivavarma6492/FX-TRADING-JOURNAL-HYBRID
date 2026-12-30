# Hybrid 7.1.9 — Verified Account Readings / Cleaner Match-Trader Launcher

## What's changed
- The FTM shortcut opens the supplied actual trading platform URL (https://platform.fundedtradermarkets.com/) rather than FTM's marketing site. Use the broker's own login, QR or MFA controls.
- Other brokers: select from the official directory or open an explicitly saved shortcut. The Windows native toolbar no longer lists auto-generated account URLs. Saved broker shortcuts can be cleared without deleting accounts, histories or credentials.
- The Windows native toolbar has FTM sign in, Other brokers, Saved brokers, Link account / balances, and browser navigation. Link account returns to the journal connection page.
- The matched broker, account ID, balance and equity are obtained from the authorized Trader API. Optional position, history, pending, symbol and cash-ledger errors no longer discard a valid summary. Unknown optional numbers stay unknown. Trade history checkpoint advances only when actual history succeeds; retries respect rate limits.
- Connection cards show verified summary, separate history refresh date, permission diagnostics and account-specific Dashboard link. Dashboard identifies the correct broker instead of claiming the reading came from MT5.
- Accept a pasted Bearer prefix, tolerate nullable platform URL when authenticated broker identity is available, and preserve the existing database schema.

## Important: terminal sign-in is not journal authorization
The official Trader API requires a per-account token created under API Access. Trading on the official Match-Trader page may use the broker's ordinary credentials; for data integration, one-time authorization in the journal is still necessary. The current public APIs do not document an automatic handoff of a signed-in web terminal session to a third-party journal. Credential-based Platform API is a separate product and would require broker-authorized configuration and documented login endpoints. FTM's permission for that integration is not verified. No browser credentials, QR codes, cookies or session tokens are extracted. No native order execution from the journal connector.

## Connect
1. Open Match-Trader > FTM sign in or Other brokers.
2. Sign in on your actual provider; choose your trading account.
3. For data sync use API Access to create a read-only Trader API token with account and relevant history permissions. Do not put a token in GitHub, chat, or URL fields.
4. Click Link account / balances in the native tab; Test connection, verify identity/financial reading, then Connect and save balance. Repeat for each account. Existing tokens remain stored securely; no token is requested on every sync. Expired/revoked tokens need replacement.
5. Use the account's View this account on Dashboard button. If some data is missing, check the specific permission warning and retry; imported history is retained.

Without API authorization, use the official terminal and permitted statement imports. Sync while laptop is off requires the previously included separately hosted backend. USD-only Trader API account import remains an existing limitation.

## Validation
21 prior isolated backend tests and 5 focused partial-response tests passed. These fixtures do not use real broker accounts. Desktop/paired React build and package results are reported separately. Windows WebView2, broker sign-in, native tab and actual account authorization must be checked on Windows. Native Windows host source compiles on the target PC with the existing setup; it was not compiled/executed here. No verified live FTM connection has been performed. No schema change.
