# FX Trading Journal Hybrid 7.1.7 — verification report

Date: 28 December 2026. All automated provider samples are isolated synthetic fixtures used only in tests. No external account was connected and no orders were sent. Actual prior user database was not accessed or modified.

| Verification | Result |
|---|---|
| Desktop React/TypeScript build | PASS — tsc --noEmit and Vite production build |
| Android paired React/TypeScript build | PASS — tsc --noEmit and Vite production build |
| Provider and funded tests | PASS — 15 pytest tests (test_matchtrader_717.py, test_hosted_matchtrader_717.py, test_provider_rules.py) |
| Account-scoped identity across two brokers with same login | PASS — isolated fixture |
| Connection test without storing token | PASS — isolated fixture |
| Duplicate close imports and stable-ID ledger deduplication | PASS — isolated fixture |
| Invalid/expired token; 403; 429 Retry-After; 503 retry, checkpoint preservation and reconnect | PASS — isolated fixture |
| Replace token cannot bind to a different account; disconnect preserves trades | PASS — isolated fixture |
| Statement preview, repeat import and conflicting ID rejection | PASS — isolated fixture |
| Risk thresholds deduplicated, unknown stop risk preserved; funded rules account isolation | PASS — isolated fixture |
| Migration 0010 → 0011, rollback 0011 → 0010, existing trade preserved | PASS — temporary SQLite fixture |
| Hosted login mandatory, secure session cookie, unauthorized and wrong-origin mutations refused | PASS — in-process FastAPI hosted mode |
| Hosted encrypted vault persists ciphertext and deletes secret | PASS — temporary filesystem fixture |
| Windows NSIS package build | PASS — installer built; staging manifest 3,168 files verified |
| Windows installer archive integrity | PASS — 7-Zip test passed, 3,173 files |
| Android APK build, alignment and signing | PASS — package com.sivaaho.fxjournal.mobile, versionCode 41, version 7.1.7; apksigner v2/v3 verification and same certificate as 7.1.6 |
| Browser desktop and 390px mobile layout smoke test | BLOCKED — Chromium executable missing (Playwright launch fails), not passed; test script supplied |
| Real FTM / other Match-Trader broker authentication and endpoint responses, live historical and pending synchronization | NOT RUN — requires an authorized real read-only account token |
| Actual MT5 terminal, native Windows app install/start, Windows upgrade with live user DB | NOT RUN — Windows/MT5 required |
| Physical Android install, upgrade, native direct mode and cached data behavior | NOT RUN — Android device required |
| Docker image build/deploy, certificate issuance, cloud polling with laptop off | NOT RUN — Docker/host/provider permission required. Hosted auth/vault tested only in process |
| Trading rule accuracy and official breach/payout eligibility | NOT VERIFIED against individual broker contract; journal estimates and source-backed/manual rule configuration only |

Warnings: Vite reports the existing large JS bundle; Android compiles with a deprecated existing window-insets method; Starlette marks the httpx TestClient interface deprecated. No user data was used.

Reproduce automated tests from source checkout with a Python 3.12 environment and compatible backend requirements:
`python -m pytest -q tests/test_matchtrader_717.py tests/test_hosted_matchtrader_717.py tests/test_provider_rules.py`
Expected 15 passing tests. Test only with an isolated database. Source docs contain the external requirements and limitations.
