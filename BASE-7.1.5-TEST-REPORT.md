# Hybrid 7.1.5 release checks
- Desktop and paired Android TypeScript/Vite builds: passed.
- Extracted Windows installer: compiled with NSIS and all 3163 payload manifest hashes verified.
- News-only configuration: mock Windows setup preserves prior terminal URLs and appearance preferences; failed cached-host compilation retains old executable; passed.
- Android: ECJ/D8 build, APK signature matches prior 7.1.4, primary DEX unchanged, secondary DEX present, all three inline CSP hashes and ZIP verified.
- Prior 7.1.4 full liquid motion suite retained in BASE-7.1.4-TEST-REPORT.md; not rerun for this rebuilt release.
- Native Windows C# compilation, actual Windows installation, physical Android installation and provider navigation are not verified. Windows host compiles on user's device with Microsoft WebView2 and .NET Framework. Android in-app news requires Android 9 or newer.
- Windows installer unsigned. No real trading credentials or transactions were used.
