# Hybrid 7.1.11 — Persistent Live Charts & Daily Progress

Upgrade over your existing 7.1.10 installation. The journal database, accounts, themes, broker sessions and prior trading records are not reset. An upgrade safety backup is taken before redirecting old launchers.

## Live Charts
The full Live Charts component is mounted lazily once, outside routed sections. Navigation hides the existing chart instead of destroying its iframe. The chart source/revision does not change on panel navigation or an appearance change. Expand/exit changes layout only. Reload asks for confirmation after the chart shell is ready; it also applies the selected theme.

Test: open Live Charts, draw a horizontal level and long/short position box, change timeframe or zoom; visit Journal, Dashboard, Trading Workspace, or any other panel, then return. The same chart frame should still be present with the drawings and zoom. A full app restart, page reload, sign-out, or provider-side reset can still clear unsaved widget drawings. The public TradingView iframe has no authorized cross-origin chart-layout storage interface accessible to the journal. The separate native Android chart Activity retains its previous lifecycle.

The recording shows NSE:NIFTY rejected by the TradingView widget. Some exchanges do not allow the public embedded feed. Use the provider's embedded symbol search for available markets. When unavailable, type the exchange-qualified symbol (e.g., NSE:NIFTY) in the new Symbol unavailable? field and click Open full chart. This opens the official symbol-specific chart separately, without replacing the journal iframe. Market data remains subject to provider entitlement and latency. No price fabrication, proxying, scraping, or promise that an account subscription grants embedded market data.

Official information: https://www.tradingview.com/widget/ (FAQ on unsupported exchanges and widget data).

## Calculator
Account management > Calculator. Arithmetic keypad, parentheses, decimal numbers, percent (postfix division by 100), validation and session history. Keyboard expressions also work. Existing Risk Manager remains available for broker-spec-dependent position sizing.

## Daily Habit Tracker
Analytics > Daily Habit Tracker. Choose a date, check your routine, add or remove personal habits, add a reflection, and save. New dates inherit the latest earlier saved checklist with all checks reset. A 30-day summary distinguishes unlogged days from recorded incomplete days; completion and streaks are derived from saved checklists. The personal routine is shared across journal accounts by design. It is not a profit statistic. Unsaved draft remains in the mounted page while navigating; save before closing. Desktop persists data using per-day records in the existing app_settings SQLite table, covered by database backups; no schema migration necessary. A paired mobile journal with a connected compatible Windows backend can read and save entries through the existing authenticated pairing path. No new cloud service or offline write feature was introduced.

## TradeLocker
Removed its visible navigation and new connection shortcut from Funded Account, and redirected the former route to Trading Accounts. Historical provider records, legacy API implementation and existing database records are preserved intentionally. Existing Match-Trader and MT5 integrations, native terminal tabs, appearance, risk and other journal modules remain.

## Installation
1. Back up the journal using its existing backup option. Close the Windows app and any old journal browser windows (Stop Journal from Start if required).
2. Run FX-Journal-Desktop-Setup-7.1.11.exe as your usual Windows user. Open via the existing desktop shortcut.
3. Verify Hybrid 7.1.11 in the top bar. The optional signed Android APK can upgrade the corresponding existing Android application if its signing identity matches. Pairing still uses the existing backend; use existing connection instructions. 
4. Run the above drawing test, verify the unavailable symbol fallback, save a custom habit checklist and reopen it, and check your broker accounts have not changed.

See TEST-REPORT.md for executed tests and physical-device checks still outstanding.
