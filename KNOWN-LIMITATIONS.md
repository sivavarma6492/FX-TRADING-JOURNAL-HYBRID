# Hybrid 7.1.11 limitations

Chart persistence is during the Windows journal session and not permanent third-party drawing storage. Restricted embedded quotes are still controlled by TradingView and exchange rights. Android native chart lifecycle is unchanged; paired habit storage needs an accessible backend. Actual Windows/Android device and broker tests remain pending. See TEST-REPORT.md.

## 7.1.9 — current limitations

No verified broker-approved single-sign-on handoff is available to this journal. Ordinary website login does not link a journal account. Authorized read-only Trader API tokens are still required for live sync, or use an official statement import. Broker-direct credential API requires documented authorized configuration. USD-only account import; local sync needs a running journal service. Native Windows host compilation and real broker/device integration remain unverified.

**7.1.8 native terminal update:** See [PATCH-7.1.8.md](PATCH-7.1.8.md) for the direct Match-Trader launcher, broker shortcuts, Android support and limitations.

## 7.1.5
Official provider website access requires internet and provider availability; external publishers are blocked. No automatic news alerts, scraped data or offline news feed. Actual Windows C# compile and physical device acceptance remain untested.

## 7.1.4 — Premium Liquid Panels
- Actual card geometry changes via bounded CSS translation, scale, rotation and varying corner radii; the light field is a procedural canvas overlay, not real liquid physics or screen-space refraction. Card text moves slightly with the card but nothing changes the trading values or layout flow.
- For secure, readable interactions, forms and third-party embeds are excluded. Quiet charts/tables prevents direct data-surface motion and suppresses geometry deformation on containing cards. Entire scrollable pages, sticky toolbar shells and partially clipped cards are not deformed. Other local cards and controls remain responsive.
- Subjective comfort and physical Windows WebView2/Android motion performance require device testing; use lower intensity or performance mode if preferred. Appearance settings remain local.

## 7.1.3 — Calm Water
- The effect is a stylized Canvas 2D wave at the bottom of interactive surfaces, not physical fluid simulation or screen distortion. It does not animate price values or broker pages. Quiet mode excludes chart and table surfaces by default.
- Existing theme and enabled state persist; prior high intensity, speed and reflection settings are reduced once to calmer defaults. They remain adjustable.
- Physical Windows and Android rendering, device performance and subjective comfort need the user's assessment. Soft shimmer or Off is available for lower motion; OS reduced-motion settings are respected.

## 7.1.2 — Liquid Glass
- The water-like effect uses a decorative Canvas 2D overlay rather than full physics or screen-space refraction; charts and text stay stationary. It is not used on external provider pages or third-party iframes.
- Effects are local appearance preferences and do not automatically synchronize between separate devices or browser profiles. Native Windows 7.1.1 host/profile path is unchanged.
- Physical Windows WebView2 and Android device performance/installation, accessibility on physical devices, real provider sessions and live trading remain unverified here. Lower settings or disable the effect if needed.

## 7.1.1 (Windows-only native host)
- Native host is source shipped and compiles on Windows after explicit setup consent. Windows WebView2 Runtime and .NET Framework 4.8 are prerequisites. Actual Windows compilation, provider login, session retention and order execution are not verified here.
- Verified public URLs and isolated browser profiles persist, but provider session expiry, cross-domain login and popups may require ordinary browser fallback. No site restriction is disabled; changing addresses unloads that platform intentionally.
- Provider browser-local settings/session policy determines what survives closing the entire app. Android stays on 7.1.0. Local MT5 terminal and read-only sync still required as before.
- This is not a replacement MT5 or Match-Trader platform; the provider handles every manual order. The journal does not enforce remote broker orders.

## 7.1.0 broker terminal limitations
- No broker has been verified with real credentials. In-app login/trading depends on provider embedding permission, session/browser requirements, prop firm rules and terminal availability. Fallback opens the real site in a separate tab/window without bypassing restrictions.
- Native installed MT5 UI is not embedded. Local MT5 history sync still requires a running authorized terminal. Match-Trader sync requires authorized API access.
- No broker order API, journal-side order enforcement or AI execution is added. The provider handles all manual orders. On Android paired mode, configure the address then open it in your chosen system browser; no third-party site is loaded in the privileged native WebView.

# 7.0.8 mobile scope
- Browser viewport tests cover desktop and paired React frontends; the physical Android WebView, OEM font scaling, system keyboard, native bridge, actual MT5 and chart network behavior need device verification.
- Extremely long calendar amounts are abbreviated on narrow tiles; tapping a day displays the exact recorded amount. Wide ledgers intentionally scroll horizontally within the table.
- Direct/offline native mode has separate existing functionality and receives sizing safeguards, not a replacement by all paired professional modules.

# 7.0.5 patch
- Spotify embedding is dependent on Spotify, browser, Internet connection, regional/catalog availability and sign-in/plan restrictions. No OAuth library sync, credential entry, playlist scraping, downloading or Spotify Premium entitlement is implemented. Native paired Android saves/copies the link for external Spotify playback; offline native bytecode/screens remain unchanged.
- Setup engine requires the connected real Windows MT5 terminal, selected matching account, supported exact broker symbol and sufficient closed candles. No TradingView widget candles are read, no direct Match-Trader or TradeLocker research feed is added, no simulation, no cloud/VPS introduced. A paired Android device needs its supported connection to the Windows journal. Existing hosted broker connections are unchanged.
- Research strategy is unbacktested, not a proven edge or a confidence probability. Levels are hypothetical, expire quickly and do not account for slippage, event risk or funded rules. Model explanation may be wrong and is not an execution instruction. AI is never called automatically, and external services may charge.
- External AI explanation is Windows-only; use the configured provider key/model or local Ollama. User explicitly consents to each request.
- Actual Spotify playback, real live MT5 candles, paid AI model responses, physical Windows/Android installs and device-visible animation rendering are not verified in this environment.

# 7.0.4 workspace update
- Windows and Android paired mode include seven updated workspaces. Existing native Android offline/direct screens are unchanged.
- External services, broker permissions, live data availability and pairing requirements remain unchanged.
- Mixed-currency financial amounts are separated or withheld; no exchange-rate conversion is added.
- Funded progress uses configured rules and known records, not an official eligibility guarantee.
- The design follows the reference and established SAAHO panels; physical Windows/Android appearance and pixel fidelity are not verified in this environment.
- No new schema migration.

# 7.0.3 patch notes
- Reference design images supplied by the user guide panel layout, colors, typography and controls. The actual page adapts to selected theme, screen width and saved font size. No screenshots, synthetic chart prices, illustrative market calls or pretend scores are used as data.
- Risk history charts closed-trade realized drawdown, not intraday equity or historical risk percentages for which the journal has insufficient data. Position calculator uses broker specification or explicit manual input; warnings do not execute orders.
- Psychology mood/focus/stress values come from self-reported check-ins; discipline score comes from recorded reviews, not diagnostic inference. Personal check-ins are not per-account.
- AI chat uses journal history only. Chart and on-demand quotes are separate; live chart data is not automatically supplied to AI. External feed and API availability require device/credential testing.
- Forex Factory embeds and external pages may be delayed, unavailable or restricted. The fallback is a user-selected official calendar export; it is not live. Android paired mode cannot embed a third-party site inside the privileged native WebView.
- New design is in Windows/paired Android. Native offline Android screen code remains the recovered release, not a fully rewritten native app.
- Real Windows launch, rendering and Android installation were not validated on physical devices here.

## Earlier limitations (retained where applicable)
# 7.0.2 patch limitation

The dedicated loopback chart and phone gateway are verified at HTTP level, but a physical Windows browser, live external TradingView data, and physical Android pairing still require user-device testing. The Android 7.0.1 app is unchanged.

# Known limitations and remaining master-prompt scope

7.0.0 is a substantial additive upgrade, not a claim that every item in the master brief is complete.

- Theme customization is local per device; cross-device synchronized theme preferences were not added. Existing layouts are preserved and only Premium Glass has the new grouped sidebar. Some existing screens retain their original layout and visual components.
- Dashboard customization covers KPI and chart groups. Account archive is organizational, not deletion; archived accounts remain in historical aggregates and sync scope as appropriate. Switching performance view does not change the trading terminal's active brokerage account.
- Wallet relies on saved broker snapshots and recorded cash events. It never sums unlike currencies; values may be unavailable or stale. User-recorded cash movements can overlap broker cash entries; avoid double entry. No money transfer/custody.
- Prop profiles use configurable rule descriptions and source/date; structured automated calculation and automatic linkage to funded accounts are not fully implemented. Use the existing funded tracker for configured numerical rule tracking. Estimates are not broker-confirmed eligibility.
- Existing journal edit/filter/export, screenshots, strategy classification, psychology, trade imports are preserved. New CSV import and all requested journal refinements are not implemented. Strategy reference images are references, not a dedicated upload system. Review extends existing details; historical live-data chart entry/exit markers are not included. No fake candles.
- Psychology retains existing daily check-ins and review functionality; not every requested new habit or behavioral analysis feature was implemented. AI report analysis does not fetch live market data; real provider validation remains outstanding.
- Risk manager is read-only monitoring/calculation. Closed-trade count is not an entry-count limit; positions without stop information cannot produce confirmed risk exposure. No automatic blocking or closing orders. A local journal cannot enforce mobile MT5 risk limits when the laptop is off.
- Previous native Android DEX retained intentionally. Direct/offline mode retains original features, while new professional screens are paired-mode features. Some new collections cache in paired offline snapshots; individual reviews and changes require the desktop connection. No new mobile-to-mobile MT5 access, hosted service or cloud subscription supplied.
- Existing Windows dedicated browser-app launcher is preserved rather than replacing it with Electron, which would risk breaking existing local data and connectivity. Native Java source is reconstructed, not the original latest native project. The current APK is a signed web-asset upgrade. Real Windows/Android smoke tests remain pending.
- Community is not enabled. No external publishing, hosting purchase, live trading execution, or credentials have been introduced.
- New UI references the video visually but uses its own distinct journal design, not a copy of the referenced proprietary application.

## Hybrid 7.0.6
- Directional Bias is computed from the journal's closed BUY/SELL history and applies the account/date filter. It is not a market forecast.
- Continuous HUD elements are decorative. TradingView's external widget still controls its own rendering; no fabricated candles or values are added.
- The Android paired React workspace receives the full visual upgrade. Existing standalone/offline-native screens retain their prior layouts and capabilities.
- Isolated local Chromium and extracted installer tests do not replace tests on a real Windows laptop, Android device, or broker account.

## Hybrid 7.0.7
- Animated instruments and sweep effects are decorative and do not indicate a live quote or signal. Real market data remains provider-dependent. Native offline Android screens receive the sculpted material theme but not the React-based HUD layout. External TradingView widget internals remain provider-controlled. The 3D treatment is an original CSS material design inspired by the supplied visuals, not literal 3D models or a recreation of another app.
- Local Chromium appearance and layout checks are not substitutes for physical Windows and Android device testing.

## 7.1.6 Provider Rule Monitor
Reviewed public baselines are not automatically synchronized with provider rule changes, and exact agreements, reset equity, live trailing watermarks, official payouts and account breach status are unavailable through existing trading APIs. Unsupported programs require a validated rule file. Provider-specific authorized API adapters require that provider's documentation and permission. Windows live provider and Android device regression tests must be executed on the user's devices.

## 7.1.8 limitations
- FTM and any other Match-Trader broker must enable the official account-specific API access. No broker credential or live endpoint was tested. The documented token is manually replaced, not renewed with a website password.
- Match-Trader USD accounts supported only. Provider-specific ledger records are separate from Wallet reconciliation. Statement export formats vary; CSV mapping is explicit and not automatic from arbitrary HTML/PDF reports.
- Prop firm contract rules/payout status are not automatically exposed through the Trader API; verified references and manually configured rules remain essential. Risk and starting balance calculations are estimates; pending orders, historical metadata, and symbol access depend on provider permissions.
- Cloud deployment configuration is included, but no hosted instance, payment or live phone/laptop-off test is included. The Android native direct and paired/offline modes remain previous architecture. Cross-device hosted browser access uses one server DB and no repeated desktop pairing; local/cloud two-way merging or a new cloud-native offline cache is not implemented.
- Large history requests may require shorter windows due to broker limits; no guarantee of complete older history. Windows hardware and actual Android device testing are pending.
