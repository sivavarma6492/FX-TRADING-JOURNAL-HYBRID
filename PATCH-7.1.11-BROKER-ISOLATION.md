# Hybrid 7.1.11 — Match-Trader broker isolation hotfix
29 December 2026

## Root cause
The previous Windows native shell had one Match-Trader BrokerPage and a single
WebView2 user-data directory, which were reused for both providers. Configuring or
opening a different firm replaced that page. This is a native terminal routing and
session isolation issue, not proof of incorrect journal-account API mapping.

## Changes
- FTM and FundingPips have separate native tabs with their own persistent
  WebView2 profiles, keyed by SHA-256 of the canonical HTTPS provider origin.
- A dedicated Match-Trader directory tab and saved shortcuts also route into
  isolated provider tabs. Other verified public provider URLs are supported.
- Switching back to an opened provider selects its existing WebView2 rather than
  navigating/recreating it. Saving another address does not destroy open tabs.
- A known different trading provider cannot load into an existing provider's
  session; user-initiated public links route separately. Existing authorization
  rules, same-profile authentication popups and native failure handling remain.
- Saved shortcuts are refreshed before use and only retain public terminal URLs.
- Original browser profile and existing data remain intact; no session copying.
- The version label deliberately remains 7.1.11 for a small, reversible patch.
  The payload integrity manifest now contains the new C# source digest.

## Validation
Executed successfully in the development environment:
- tests/test_native_broker_isolation_7111.py (7 source/cache checks)
- tests/test_native_signin_7110.py (5 source security/layout checks)
- tests/test_native_match_launcher_718.py (6 mocked launcher/configuration checks)

Not tested here: compilation on Windows, native UI execution, real provider login,
orders, persistent provider cookies after restart, or live account API sync.
The standalone Windows patch requires a local compiler check before writing.
Use the existing source rebuild workflow in INSTALLATION.md for a full installer.
The full source ZIP is not an installer and contains no real credentials.

## Acceptance on Windows
1. Back up the journal, then close it and use Stop Journal.
2. Apply the separate 7.1.11 Broker Fix hotfix or rebuild using this source.
3. Open Match-Trader; choose FTM, confirm its official terminal domain, and sign in.
4. Choose FundingPips, confirm the exact address from its dashboard or welcome
   email, and sign in. The separate FTM tab must still be present.
5. Go to Journal, Forex Factory, FTM, FundingPips, and back. Each previously opened
   provider should preserve its own terminal state. Verify account numbers before
   placing any orders. Do not place trades merely to test switching.
6. Restart FX Journal and reopen each provider; reauthenticate if required by
   that firm's own session policy. Two accounts at the same firm continue to use
   its own account selector; a separate profile is assigned per provider origin.
7. Link journal balances/history separately through an authorized supported API.
   Nothing in this patch reads session tokens, enables order execution by the
   journal, alters trade history, or changes the Android client.

If FundingPips uses a different official domain for your particular program,
save that verified URL as a custom provider instead of using the pinned shortcut.
