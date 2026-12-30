# Universal Broker Edition — 7.2 feature update for installed Hybrid 7.1.11
29 December 2026

## Upgrade scope
The universal desktop Broker Manager is implemented in the existing Windows native
WebView2 shell. It is deliberately distributed as a reversible, in-place update
for exact Hybrid 7.1.11 (original or the earlier broker-isolation hotfix), not a
new whole-app installer. The base version in the journal and installer is still
7.1.11. No database schema, frontend dist, Android build, existing API connector,
MT5 execution bridge or account/risk calculations were changed.

## Features
- New Windows **Brokers** tab, accessible directly and from Match-Trader/MT5.
- Add any provider's public, verified HTTPS web terminal. Select Match-Trader or MT5
  and name the profile, e.g. "FTM 5K #1". No built-in firm list is required.
- Search/filter, rename, edit, open, close, and remove shortcuts.
- Unique profile ID and browser user-data directory per saved account profile,
  even for two accounts at the same provider URL. MT5 and Match-Trader profiles
  have distinct directory namespaces. Not a shared authentication session.
- Profiles and the previously opened tab list survive application restart; the
  browser is lazily opened only when the user selects its tab. Sign in on each
  provider's own terminal; session duration is controlled by that provider.
- The old Match-Trader directory and optional FTM/FundingPips/demo shortcuts
  remain. The official MT5 web access guide is accessible from the manager.
- Existing verified URLs and previous Match-Trader saved shortcuts are imported once
  without deleting existing files. Earlier isolated Match-Trader profile keys are
  preserved for imported profiles. Old shared MT5 browser storage is never copied.
- The existing journal's single-address controls route to the manager if multiple
  profiles share a provider origin; they do not overwrite open terminals.
- Closing/removing one profile does not delete journal records, broker accounts,
  or browser data on disk. To end a session, sign out on the official provider
  terminal before removing it. No credentials are moved between profiles.
- Local registry uses atomic writes and fails closed if its previous file is
  invalid. Cross-provider navigation, explicit origin approval and remote bridge
  restrictions are retained for both supported terminal platforms.

## Usage
1. Create a normal journal backup. Close the window; run Start > Stop Journal.
2. Apply the included Windows compatibility update ZIP, or rebuild using the
   complete source and existing INSTALLATION.md workflow.
3. Reopen the journal; select the top-level **Brokers** tab.
4. Click **Add broker**; enter a recognizable account label, the assigned
   trading platform, and the exact public HTTPS terminal address supplied by the
   firm's dashboard or welcome email. Check the verification box, then save.
5. Select the profile, click **Open terminal**, and sign in on the official page.
6. Repeat for each account; select the correct tab before placing any order.
7. Use **Link journal account** to open existing authorized read-only sync.
   It does not automatically transfer a browser's login into journal API access.

## Provider limitations
Match-Trader lists a selection of integrated brokers at https://match-trader.com/brokers/.
MetaTrader documents the broker-specific web-terminal requirement at
https://www.metatrader5.com/en/trading-platform/web-trading/how-to-connect.
A particular broker may not offer a web terminal, may block embedded WebView2,
or may require MFA or other authentication. Use the official external platform
when required. This is not a universal credential or API gateway; provider
permission, compatible web terminal and valid account are required. No fabricated
data or trading rules. The current native Windows manager is not an Android
implementation.

## Testing
Executed in this development environment: 19 automated Python/source guards
(8 current manager guards, 5 native popup/security/layout guards, 6 existing
launcher/config tests). Source archive integrity and checksum comparisons.
The local Windows update additionally compiles the actual native host and executes
a real C# registry test harness against a temporary directory (migration, multiple
same-origin profiles, MT5, persistence, invalid data, rename and removal), before
it modifies the installed source. That preflight and live WebView2 sign-in were
not run in this development environment. Actual Windows trading/account sync
requires user verification; do not place a real order simply to test switching.

The compatibility update verifies source/manifest hashes, backs up just the
installed source and manifest, uses the existing cached Microsoft WebView2 SDK,
and permits restoring either original 7.1.11 or the preceding broker-isolation
source. The old and new browser profiles and database are not deleted.
