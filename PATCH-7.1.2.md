# FX Trading Journal Hybrid 7.1.2 — Liquid Glass Edition

## All 14 existing themes
The optional pointer-reactive Liquid Glass layer works independently of the selected skin: Sculpted 3D Lime, Sculpted 3D Lavender, Premium Glass, Professional Light, Professional Dark, Classic Navy, Pastel Clay, Clean Glass, Aurora Glass, Prism 3D Glass, Skyline Glass, Pearl Glass, Legacy Classic and Midnight Glass. No theme or layout is replaced. It adapts its water rings and glass reflections to the selected mode/accent, including light surfaces.

### Use it
1. Back up your journal and close previous journal windows. Install the 7.1.2 Windows setup over your existing installation. Do not uninstall.
2. Open Appearance Studio and locate **Liquid Glass effects**.
3. **Liquid Glass in all themes** is enabled with conservative defaults. Move your mouse over a card, sidebar item, chart surface, control or the sample panel. On touch devices, tap to create an expanding ripple (scrolling does not continuously animate). 
4. Adjust ripple intensity (0–100%), animation speed (15–100%) and reflection amount (0–100%). Use performance mode for a lower pixel/frame budget or disable the option. The independent effect preferences survive theme switches and reloads.
5. Reduced-motion OS/browser preferences disable the effect. Reset liquid effects restores effect defaults only.

The moving reflections and irregular wave fronts are rendered by a single transparent, bounded Canvas 2D overlay. This is a decorative water-like effect, not real fluid simulation, real-time scene refraction or a transformation of text, prices or charts. It creates no network requests and is idle when the pointer is idle. Existing animated charts/instruments remain unchanged. Scroll, tab/route switching, window blur and reduced-motion settings stop/clear the layer. It does not intercept click events or touch gestures. Performance mode lowers frame rate, pixel cap and wave count; actual hardware performance varies.

Official broker web terminals and third-party chart iframes remain separate from the journal and aren't restyled or accessed. 7.1.1's native Windows host path and profiles are reused; the new effect never runs on the official provider pages. Changes apply to the journal and Android's paired React front end, standalone Appearance and terminal wrapper, and the legacy/local pages that already load the theme script. Android native bytecode remains the same.

## Upgrade
- Existing journal data, account mappings, theme selection, database schema, settings and backup/restore remain in place. No schema changes.
- Prior saved MT5/Match-Trader terminal URLs and isolated native profiles stay in their existing local directory. If the native host was enabled in 7.1.1, 7.1.2 reuses it; no new SDK setup is required solely for this appearance patch.
- First-time native setup and provider compatibility still have the same WebView2 requirements/limitations described in PATCH-7.1.1.md.
- Android: install the signed 7.1.2 APK over your existing 7.1.0/7.0.x installation, after backing up. Package ID stays the same and release certificate matched the existing 7.0.7 signed release in validation. Never uninstall to force an upgrade.

See TEST-REPORT.md for executed tests; actual Windows or Android hardware and provider login remain unverified in the build environment.
