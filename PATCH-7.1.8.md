# Hybrid 7.1.8 — Native Multi-Broker Terminal
Date: 29 December 2026

This update modifies Hybrid 7.1.7 in place and preserves its UI, themes, liquid glass, charts, news, journal, funded rules, MT5 and Match-Trader read-only API, statement import and cloud deployment configuration. No database migration or new cloud service is required by the launcher itself.

## Windows
- Install the 7.1.8 setup over the existing installation after closing FX Journal. Back up the journal first. Existing native host users: reopen the desktop shortcut; the cached Microsoft WebView2 SDK is used to compile the new host automatically on Windows. If native setup is not installed, go to Trading Workspace → Match-Trader, approve the one-time Microsoft SDK setup, and open the permanent terminal. No URL is required.
- Open the Match-Trader top tab. Without a saved address, it opens Match-Trader's official broker directory. Select the compatible provider, then navigate to its official login/trading platform. The shortcut chooser includes the official directory, the demo platform (demo only), and FTM's official website. It does not claim that the FTM marketing website is a trading login.
- Browser controls: Back, Forward, Reload, Brokers (home), Open official site. Save broker stores only the current verified public domain as a local shortcut. Remove deletes a shortcut, not an account. The most recently pinned domain is used on subsequent startup when no explicit legacy terminal address is saved.
- The current native page stays open when switching to Journal, MT5, or Forex Factory. An existing saved Match-Trader terminal address continues to work and takes precedence over pinned shortcuts at startup. Provider cookies use the existing separate Match-Trader WebView2 profile.
- API-linked accounts appear both under Trading Workspace and in the native broker chooser when the authenticated journal supplies validated platformUrl values. Launching one navigates to the official platform, not to an automatically authenticated account. Use the provider's own account dropdown to select the exact trading account. Two accounts at one broker may share a login/session or require separate sign-ins depending on the broker.
- Advanced custom URL is optional for firms not listed or redirects that are not supported. Only public HTTPS URLs without query or fragment are accepted for saved addresses. Cross-domain navigation requires domain confirmation. TLS, login, broker restrictions and order execution remain under the provider's control. Do not bypass blocked embedded sign-in; use the official broker client if needed.

## Android
Install the signed 7.1.8 APK over the existing same-package app. Android 9+ supports the new Match-Trader viewer: Trading Workspace → Match-Trader → Open Match-Trader in app. The viewer runs in its own Android process and WebView data directory with no journal JavaScript bridge. It opens the official directory or saved broker shortcut, has Back/Forward/Reload/Brokers and Save/Remove, and retains cookies subject to provider expiry. Returning to the journal closes the Android viewer; the provider page and session resume by reopening the saved shortcut when cookies remain valid. It does not guarantee multiple simultaneous sessions, provider popup/MFA support or automatic account switching. Android 8 retains prior direct mode but cannot open the new isolated viewer. Existing direct API mode is separate.

## Authenticity and limitations
Official directory: https://match-trader.com/brokers/
Official demo: https://demo.match-trader.com/app/trade (not a live/funded account login)
FTM official website: https://www.fundedtradermarkets.com/
Provider FAQ: https://www.fundedtradermarkets.com/faq/category/trading-platforms
The official Match-Trader directory explains that live logins require the broker-provided link. Some brokers are absent from the directory and require a provider-supplied link or app. No universal Match-Trader account login exists across all broker deployments. Neither directory nor shortcuts link trade data; this requires a separately authorized Trader API token or statement import. No API credentials are transmitted to the native web viewer. Cloud configuration is preserved, not deployed.
