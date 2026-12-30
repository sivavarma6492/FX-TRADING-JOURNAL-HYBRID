# FX Trading Journal Hybrid 7.1.10 — Windows Match-Trader sign-in and header hotfix

This release is based on the saved 7.1.9 source and retains the existing app, themes, database, account mapping, read-only connectors, Android architecture, and cloud configuration. No migration or broker credentials were added.

## What changed
- The native Windows Match-Trader toolbar, page and status line occupy independent table-layout rows. The top of the broker's original page is no longer covered by the journal's toolbar. Resize or maximize as usual; the broker controls its own header and account menu.
- The old native WebView2 code synchronously showed a modal provider-confirmation dialog inside NavigationStarting and redirected sign-in popup requests into the main WebView. Microsoft documents the nested message-loop/reentrancy issue: https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/threading-model . These were code-level defects consistent with the reported symptoms, not a reproduced crash diagnosis.
- Explicit broker selection asks for approval outside browser callbacks. Unexpected HTTPS navigation is canceled first, provider-origin approval is deferred until after the callback, and the original link/sign-in may be retried manually. No POST or OAuth callback request is automatically replayed.
- Match-Trader sign-in popups use a separate modeless child WebView2 in the same broker environment/profile. Native close requests affect only the popup; they never close the main journal. The popup retains the browser's opener relationship. Unknown provider domains still require approval. No authentication session, password, cookie or token is extracted or logged.
- Failed broker processes expose Reload recovery; other broker tabs and the journal remain available. The official-site fallback opens the explicitly selected broker entry URL, not a transient authentication callback. Some third-party identity providers restrict embedded authentication; use their official browser flow if required.
- The native host logs only UTC timestamps, event types, exception types and HRESULTs at %LOCALAPPDATA%\FXJournalWeb\native-host.log. The cached host is automatically rebuilt using the existing Microsoft SDK when its source hash changes.

## Install and confirm
1. Use Back up now from the current journal, then close the app.
2. Run FX-Journal-Desktop-Setup-7.1.10.exe over your existing installation (same Windows user; do not uninstall). The installer verifies the files, backs up the existing SQLite database and updates the launchers. The native host recompiles locally on first open using the existing SDK and Windows compiler.
3. Open Hybrid 7.1.10, Match-Trader, FTM sign in. Verify the domain before approving. Verify that the official header, account selector and balance are visible.
4. Sign in on the official provider page. Use supported email/password or mobile QR sign-in. If an authentication window opens, finish authentication there. If a new provider origin was explicitly approved, retry the original sign-in action. If the embedded flow is not supported, use Official site.
5. Switch between accounts using the official account selector if both are associated with the same provider login. For automatic balance/history synchronization, use Link account / balances and a read-only API token for each account as before.
6. If the app still closes, reopen the desktop shortcut and share the last few entries of native-host.log and the time of the failure; do not share credentials, QR codes, tokens or raw auth URLs. If native compilation fails, check native-build.log. A real Windows and FTM login test is still needed.

Windows-focused update. Android's previous 7.1.9 APK remains unchanged; no new Android package is required. No actual Windows runtime or broker-authentication test was performed in this Linux environment.
