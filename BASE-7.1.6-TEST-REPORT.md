# 7.1.6 testing
- Backend isolated provider-rule tests: passed five tests validating broker detection, account isolation, persisted configuration, validation, DST grouping, static floor estimates, stale readings, custom import and catalog scope.
- Existing manual rules and trade records are unmodified by this configuration. No new migration.
- Build and device status: see release validation notes; real Windows MT5/TradeLocker/Match-Trader or Android pairing were not tested in this Linux environment.

- Desktop React TypeScript check and Vite build: passed.
- Android paired React TypeScript check and Vite build: passed.
- Android unsigned APK build, zip integrity, primary DEX preservation, secondary DEX inclusion, inline paired UI/CSP hashes, release signing verification and certificate match with 7.1.5: passed. Java compiler reported a pre-existing deprecated window API warning.
- Windows NSIS build and extraction: passed. 3,164 SHA-256 manifest entries matched extracted payload; bundled provider monitor and backend module present. No Windows execution test was performed.
- Previously shipped external integrations were retained; no provider rules API, signed-contract retrieval or current market/broker connection was tested.
