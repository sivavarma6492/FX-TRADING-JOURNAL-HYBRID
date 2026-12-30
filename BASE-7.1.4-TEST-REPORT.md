# FX Trading Journal Hybrid 7.1.4 — Premium Liquid Panels validation

All tests use temporary local profiles and fixture data, not real trading accounts or orders.

| Executed verification | Result |
|---|---|
| Desktop / paired Android TypeScript and Vite | PASS, preexisting large-bundle warnings |
| All fourteen existing skins | PASS, actual browser canvas pixels across the upper and lower panel change as the pointer moves; actual DOM translation, nonuniform scale and corner curvature change |
| Actual two-axis pointer tracking | PASS, the card visibly moves in X and Y, radius and width change, then previous geometry restores after idle |
| Existing preference upgrade and persistence | PASS, 7.1.3 edge-wave defaults migrate to the new full-panel effect, prior skin and disabled choice remain |
| Previous styles, quiet data surfaces, hover delay | PASS, classic ripple, shimmer and edge-wave options remain functional, quiet table disables response, quick hover delay |
| Disable/reduced motion/performance | PASS, canvas pixel cap, persisted controls, idle suspension, dashboard/sidebar and workspace animation and no page JS errors |
| Mobile at 390px and generated Android standalone Appearance | PASS, actual touch-driven DOM geometry and visible wave in Chromium; no horizontal overflow in paired UI |
| Windows upgrade and native workspace | PASS, database byte-identical, verified backup, settings and native workspace retained; URL validation, configuration, local HTTP session/origin/consent checks and native bridge mock contract |
| Windows NSIS installer | PASS, compiled and extracted; 3,163 payload SHA-256 checks |
| Android signed APK | PASS, package com.sivaaho.fxjournal.mobile, version 7.1.4, versionCode 38, same certificate as 7.1.3, unchanged native DEX, ZIP integrity and new fluid renderer in embedded theme/appearance/paired assets; three inline CSP hashes checked |

An initial render test saw a repeated frame under a glass-heavy theme in headless Chromium. The renderer was optimized to avoid synchronous per-frame DOM layout measurements, the test now moves the pointer between two interior positions and confirms genuinely changed pixels and radius, and all fourteen theme tests were rerun on the final build.

The full-surface optical layer is procedural; the actual DOM card geometry is animated. This is not a fluid simulation or distortion of market data. Quiet chart/table surfaces, embedded provider pages and sticky shell containers are intentionally protected.

## Not verified on physical devices
Actual Windows install and WebView2 performance, physical Android installation/motion comfort, real provider sessions, broker synchronization and trading orders. Native Windows installer is unsigned. The APK retains the previous Android signing certificate. Test on your equipment before relying on the update.
