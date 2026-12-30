# Provider Rule Monitor — 7.1.6

Open **Funded Account → Connect account**, link an existing MT5, cloud MT5, Match-Trader or TradeLocker journal account, then open **Account overview → Provider Rule Monitor**. The monitor suggests the firm using the actual mapped broker/server name (or your profile label if unavailable). Firm and plan suggestions are not proof of a contract. Select the exact program, evaluation stage or funded stage, original allocation, and current phase/payout-cycle start. Confirm against your agreement. The resulting account-specific configuration survives restarts; it does not replace existing manual rules, history or payouts. Desktop account analysis refreshes every minute while the monitor is visible, using saved trade and broker observations only. Pair your phone to view the saved analysis; refresh when the desktop is reachable.

## Reviewed public baseline programs (28 December 2026)

- Funded Trader Markets: 1-Step Nitro, 2-Step Plus, Instant Standard, Instant Pro and Instant Plus.
- Atlas Funded: core 1-Step, 2-Step and Access. The Access plan has trailing equity rules; exact peak and official payout status are unavailable.
- FundedNext: Stellar 2-Step.
- Alpha Capital Group: Pro 8% and Pro 10%, evaluation phases only.
- FTMO: 2-Step.
- FundingPips: 2-Step Standard 8% and 10% evaluation-target variants.

Sources are shown per program. These are public baselines, not a live rule API or official confirmation. Signed terms, old/large accounts, promotions, add-ons, payout cycles, deductions, special risk restrictions and revised rules may differ. FTM is a simulated prop-firm provider, not a live broker. Its terms prohibit unauthorized scraping and framing: https://fundedtradermarkets.com/terms-conditions. No scraping, provider-dashboard login or credential collection is performed. The existing platform connections are read-only journal data connections; none exposes a universal authenticated prop-firm rule contract endpoint. New providers would need a documented and authorized rules/entitlements API or a validated rule file.

## Other firms and exact contract overrides

Use **Import own rule file** to load a small UTF-8 JSON document (max 32 KB) prepared from an authorized provider export or your signed terms. This is the journal's portable schema, **not** a claim that brokers offer the same export format. This example has no actual limits; replace placeholders and set only verified fields. Blank/null means unavailable or not specified. Do not include your account ID, password, API token or personal data.

```json
{
  "provider": "Your provider",
  "program": "Exact program name",
  "phase": "funded",
  "source_url": "https://example.com/rules",
  "source_date": "2026-12-28",
  "rules": {
    "daily_pct": null,
    "daily_basis": "unknown",
    "overall_pct": null,
    "drawdown": "unknown",
    "target_pct": null,
    "min_days": null,
    "qualified_pct": null,
    "consistency_pct": null,
    "consistency_basis": "unknown",
    "split_display": "Not confirmed",
    "reward_cycle": "Not confirmed",
    "reset_zone": "unknown",
    "reset_hour": 0,
    "min_hold_seconds": null,
    "notes": []
  }
}
```

Valid phase values: phase1, phase2, funded. Daily basis: initial, reset_balance, reset_equity, reset_higher, unknown. Drawdown: static, trailing_balance, trailing_lock, trailing_equity, unknown. Consistency basis: net_profit (best realized day / net cycle P/L), nitro_evaluation (target extension), lifetime_best_day (not calculated), unknown. Reset zones: America/New_York, UTC, Europe/Prague, unknown. Min days 0 means none; null means unspecified. For unknown timezone, no day-level estimates are generated. Import only the exact account terms; the imported source is marked user-provided and is never requested over the network. The URL must be a public HTTPS provenance link without query strings, credentials, or fragments. The date is the date on which you checked the document, not proof of authenticity.

## What the monitor calculates

- Actual imported closed net P/L since the confirmed cycle start, scoped to a single linked account.
- Recorded daily P/L, best-day share of net cycle profit, and qualified profitable days when a known reset timezone and qualifying threshold are available. These use journal closures, not provider-authoritative metrics or observed intraday equity.
- Nominal initial-allocation daily and total loss limits, and static floor/distance only when applicable. Daily remaining is withheld because the provider's exact reset reading is missing. Trailing floors are not estimated from incomplete history.
- Short-duration profitable closures as a review indicator (not a deducted payout, official restriction outcome or proof of breach).
- Profit target progress and published payout split/cycle text; no official eligibility, account breach or payout approval is inferred.
- All rules remain estimates until confirmed by the firm. Closed-trade totals may omit executions, withdrawals, voided profit, fees or other events. Match-Trader/MT5 login is not proof of firm, plan or contract.

No new database migration is required. The configuration is saved in the existing AppSetting table and bound to profile/account identity. Back up your database before installing as usual. For exact dashboard parity, ask the provider for access to its documented account-specific rule and status endpoints.
