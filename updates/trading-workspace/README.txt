FX JOURNAL — Trading Command Workspace (Hybrid 7.2 feature update)
Requires your working Hybrid 7.1.11 Universal Broker Edition with the replacement fix.

1. Back up your journal using its existing Back up now feature.
2. Close FX Journal. Use Windows Start > Stop Journal, then wait a few seconds.
3. Extract this entire ZIP into a new folder.
4. Run Install-Trading-Workspace.cmd from that folder. Do not uninstall your existing journal.
5. If all checks pass, open your normal FX Journal desktop shortcut.
6. Select Trading Workspace in the sidebar. Select a linked account using the account picker.
   MT5 profiles / Match-Trader profiles open the existing broker profile manager.
   Terminal setup opens the original terminal setup screen.
7. To undo the update, stop the journal and run Restore-Previous-Workspace.cmd from this same folder.

The updater checks exact installed revision and SHA-256 hashes, compiles the native host
and runs the broker registry preflight on your Windows PC before modifying anything.
It backs up touched application files, not trading data; use your journal's backup separately.
It does not modify the database, accounts, history, credentials or browser profile directories.
The scripts are not code-signed. Review their contents and only run the trusted extracted files.
No administrator privileges, cloud service or payment required.

Account data depends on existing working data connectors, not web-terminal sign-in alone.
Unknown/stale data is labeled, not filled with invented values. No new order execution.
The calculator uses actual MT5 symbol metadata when the selected account matches
the connected terminal; otherwise enter verified contract/tick details manually.
Calendar data is user-imported saved Forex Factory JSON, with the official site shortcut.
Session times are indicative, not broker opening hours. Checklist is stored on this device.
Tests: desktop and paired frontend builds, model checks, isolated browser checks,
and temporary-install update/restore checks. Native Windows preflight is run on
installation. No live broker account, Windows GUI, or newly built Android APK tested.
