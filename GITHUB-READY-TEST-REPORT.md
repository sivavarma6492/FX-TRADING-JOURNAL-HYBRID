# GitHub-ready Hybrid 7.2.1 validation

Date: 2026-12-30.

- Desktop clean npm ci and TypeScript/Vite production build: PASS.
- Android paired frontend: repaired the existing dependency lock, npm install + TypeScript/Vite build: PASS.
- Android npm ci dependency/lock dry run: PASS.
- Rebuilt Windows runnable assets and integrity hashes from the React source: PASS.
- Embedded current Android command workspace in the real in-APK asset payload (rather than only the separate frontend build). Paired and existing offline/terminal files retained. Inline script CSP hash verification and workspace markers: PASS for checked-in and staged payloads.
- Standalone backend and UI startup with empty per-user directories (no earlier install), SQLite migration integrity and protected routes: PASS.
- Broker isolation static regression tests: 8 passed; account/risk/session model assertions: 16 passed.
- Node build retained existing bundle-size and dependency deprecation warnings. No claim of a complete dependency vulnerability audit.
- Android SDK and javac are unavailable in this Linux workspace. Android APK compilation, source-only Java rebuild, signing and physical-device installation have NOT been verified. Default Android build keeps the recovered compatible DEX; alternate reconstructed Java build is experimental. No old signing private key is included.
- Windows native C# WebView2 compile/launch, normal Windows installation, and live connections remain to be tested by the owner.
- GitHub Actions workflow files are included; no deployment or push to the user's repository has been performed.
- Source package contains necessary checked-in compiled desktop/mobile payloads and compatibility DEX. Excluded runtime environments, caches, personal databases, sign-in sessions and signing keys. Review existing remote history and redistribution rights before public publishing.
