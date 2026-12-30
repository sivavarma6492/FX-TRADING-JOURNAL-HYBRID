# FX Trading Journal Hybrid 7.1.7
## Multi-Platform Cloud Integration Edition — provider connection guide

This update extends the existing Hybrid 7.1.6 application. It does not replace the journal, themes, MT5, TradeLocker, or the native terminal workspace. This is a read-only journal connector; all trading remains in your provider's authorized platform. USD is the supported Match-Trader account currency in this release; other currencies are rejected instead of being displayed as USD.

### Connect any compatible broker or prop firm

1. Open the broker's official Match-Trader platform and sign in there. Select the exact trading account you want to track.
2. Find **API Access** in the platform. Generate a token with read-only permissions for the account; allow read access to account, history, positions and (where permitted) ledgers, instruments and pending orders. Token scopes and availability are controlled by the provider.
3. In this journal choose **Match-Trader → API connection**. Enter the token in the password-style field, and optionally enter the expected account number and the exact broker display name. Never use your Match-Trader password. The connector calls the fixed official HTTPS API, not your browser terminal URL.
4. Tick read-only consent and choose **Test connection**. The backend retrieves the identity and account summary. This does not save the token or import history.
5. Confirm the displayed broker/account and click **Connect and import**. Start with 7 or 30 days if your trading history is large; progressively import older time windows, up to 365 days per supported preset.
6. Your linked account appears in Trading Accounts and Funded Account → Connect account. Confirm the firm, exact account product and stage, and configure verified rules. Account history imported through this connector is distinct from MT5 and other brokers.
7. If token expiration/revocation returns 401 or a broker revokes permission (403), create a replacement read-only token, select **Replace token / reconnect** on the corresponding account and test it. A token for a different identity is rejected. A temporary connectivity failure causes the worker to wait and retry with backoff. Disconnect deletes the stored credential, not journal history. To remove a journal account and its trades, first disconnect, then use the existing Trading Accounts deletion flow; it requires confirmation and makes a backup.

The documented Trader API is JWT bearer authenticated per account. Tokens can be revoked and are valid for at most one year. There is no documented automatic renewal/password login for this Trader API. Broker permission is necessary even for a read-only token. A valid trading website login does not prove API permission.

Official documentation:
- https://app.theneo.io/match-trade/trader-api
- https://app.theneo.io/match-trade/trader-api/account/get-account
- https://app.theneo.io/match-trade/trader-api/platform-details/get-platform-details
- https://app.theneo.io/match-trade/trader-api/history/get-ledgers
- https://app.theneo.io/match-trade/trader-api/market-data/get-symbols

### If FTM or another firm has no API Access

Ask the broker: “Does my specific Match-Trader account support the official Trader API? Can you enable read-only account access and confirm the permitted resources?” Neither FTM nor any other broker is assumed to grant access. The current account's permissions cannot be verified here without an authorized token. Do not share passwords or tokens in chat and do not use private website session endpoints.

Use **Match-Trader → Import statement (no API)** instead.
- Export your actual closed-position history from the authorized terminal or account portal, where available.
- Download the blank journal CSV template. Map the actual exported fields to the template (the broker's raw export layout is not assumed to be universal).
- A unique ID per closed execution/partial close, direction BUY/SELL, lots, entry/exit prices, timezone-aware ISO timestamps, net P/L, actual signed commission and swap are required. Optional fields are stop loss, take profit and gross P/L. Use explicit zeros only for actual zero costs; no synthetic trades.
- Example timestamp format: 2026-12-28T10:15:00Z. If your export uses local times, convert using the report's documented timezone. Do not guess.
- Fill in the actual account name, broker display name, ID and original USD allocation; choose the mapped file, validate, review counts/P&L, confirm import.
- Identical repeat rows are skipped; conflicting IDs, malformed data and invalid amounts are rejected without partial database writes.
- The account is a **statement-only** manual account, never connected/live. It can be linked to the funded tracker. Import newer statements as needed. Do not import the same account into both statement and API accounts: identity-based overlap checks block exact broker/login matches, but human-entered broker aliases can differ. Reconcile/back up before moving from statement to API.
- Statements are not automatically synchronized. No password scraping, unsupported private API, or fabricated connection is used.

### Reading and risk limitations

The connector reads balance, equity, margin, free funds, floating P/L, open positions, separate closed-execution IDs (including partial exits) and optionally pending orders, symbols and cash ledgers where API permission is available. Optional denied data is labelled unavailable. Ledgers with stable IDs are stored separately; the provider ledger view is not an automatic reconciliation of the Wallet or firm payouts. Additional historical imports may need shorter ranges because the provider's API caps returned records and applies request limits.

Risk Manager includes Match-Trader account selection and recent/saved readings. Daily P/L and allowance are UTC journal estimates; cash flows, firm reset timezone, bespoke equity baselines and incomplete history can make a broker's actual limit different. Overall drawdown is a recorded-history estimate, not a firm breach. Per-position stop-risk estimate is restricted to known USD-quoted forex contracts with both actual stop and contract-size data, excludes costs/conversion, and other instruments remain unknown. Use the existing manual specification calculator for other instruments. Enable/disable threshold notifications at 50/75/90/100 percent per API account; configured limits come from the existing Risk Manager. There is no execution or automatic risk protection. Review the exact firm's plan, verified source URL and date in the existing funded tracker. The trading API does not establish a firm's contractual payout eligibility, breach status, or program rules. Existing provider-reference templates are retained; the user must verify account-specific terms.

### Hosted sync

See ../cloud-deployment/README.md. This repository ships the deployment configuration, not a running cloud service. Once a private server is deployed and an authorized API account is connected there, its background polling can continue regardless of the Windows laptop. Use the same hosted web journal on Android and desktop. Existing Android paired/direct modes are preserved but not a seamless two-way cloud-native merge. The cloud and local databases are separate until you explicitly migrate a copy. Neither the desktop nor a phone needs to run MT5 for a Match-Trader API account.
