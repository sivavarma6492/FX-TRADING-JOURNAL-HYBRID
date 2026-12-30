# FX Trading Journal Hybrid 7.1.3 — Calm Water Edition validation

Tests used isolated temporary journal data, local HTTP, Chromium and release payloads, not real broker accounts, credentials or trading orders.

| Executed test | Result |
|---|---|
| Desktop and paired Android TypeScript/Vite | PASS; existing bundle-size warnings |
| All 14 themes in rendered Appearance Studio | PASS; actual changing canvas pixels, upper 65% of the preview card clear |
| Water style and preference migration | PASS; select Calm waves, Soft shimmer or Classic ripples; style persists; prior excessive intensity/speed/reflection capped while saved skin and Off state retained |
| Quiet charts and tables, hover delay | PASS; quiet table fixture suppression; enable/disable; brief hover does not flash |
| Disable, reduced motion, performance mode | PASS; persistent controls, actual suppression, canvas pixel cap, idle suspension |
| Journal dashboard, sidebar and Trading Workspace | PASS; actual visual motion; no JS errors |
| Mobile touch (Chromium 390px) | PASS; wave and no horizontal overflow |
| Generated standalone Android appearance asset | PASS; actual tap and visible wave in Chromium |
| Native workspace regression | PASS; safe URL checks, isolated configuration, origin/session/consent guards, existing chart listener, mock native bridge contract, saved addresses and last platform, 360px browser fit |
| Upgrade 7.1.2 to 7.1.3 | PASS; byte-identical database and settings, verified backup, retained native workspace storage and host path |
| Windows NSIS installer | PASS; compiled, extracted and 3,163 payload SHA-256 hashes verified |
| Android APK | PASS; signed, certificate matches actual 7.1.2 APK; package com.sivaaho.fxjournal.mobile, versionName 7.1.3, versionCode 37; unchanged DEX, correct UI assets, ZIP integrity and three embedded inline CSP hashes verified |

The calm rendering is a decorative overlay; it does not modify data, draw fictional trade activity or distort the screen. No new migration of trading records is required. See BASE-7.1.2-TEST-REPORT.md for prior release results. Screenshots use actual browser rendering with temporary sample appearance content.

## Physical device verification outstanding
Actual Windows installation and WebView2 rendering, actual Android install-over-existing and physical WebView performance, provider login and retained broker sessions, live MT5/broker synchronization and orders, and personal perception of comfort require the user's devices. The simulated browser touch test does not substitute for a physical Android test. The Windows installer is unsigned. The APK uses the existing signing identity.
