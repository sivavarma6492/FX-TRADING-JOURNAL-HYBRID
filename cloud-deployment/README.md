# Private cloud deployment — optional, single-user journal

**Do not deploy unless you own or are authorized to administer the server and understand the costs.** This is the supplied configuration, not a provisioned service. It has not been deployed to a live VPS or tested against an actual broker. No paid service is purchased by this upgrade.

## Prerequisites

- A continuously running Linux host with Docker Engine and Docker Compose v2, sufficient RAM and storage to build the React frontend and store journal data, a private firewall and persistent disks.
- Your own domain/subdomain with its DNS A/AAAA record correctly pointing to the host. Open TCP 443 and 80 for Caddy certificate issuance/redirect; do not expose container port 8000.
- A Match-Trader broker that grants account-scoped read-only Trader API tokens. If access is denied, statements remain the legitimate non-live fallback. No MT5 terminal runs for Match-Trader.
- Costs vary by hosting provider, usage, storage, backups and domain. Obtain a current hosting quote yourself before purchasing. A paid MetaApi account is optional and separate; it is not needed for the Match-Trader worker.

## Setup

From the extracted **source** checkout on the server:

```sh
cd cloud-deployment
cp .env.example .env
chmod 600 .env
mkdir -m 700 secrets
# Generate a 32-byte URL-safe Fernet key, never print or paste it into the application.
python3 -c 'import secrets,base64; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())' > secrets/credential.key
# The container runs as UID/GID 10001 (read-only mount).
sudo chown 10001:10001 secrets/credential.key
sudo chmod 400 secrets/credential.key
```

Edit .env on the server: choose your actual DNS host, HTTPS origin (no path), personal admin name and a strong unique 12+ character password for first startup. If you use a restrictive umask, ensure the mount remains readable by container UID 10001. Keep .env and secrets out of GitHub, cloud screenshots, backups sent to third parties, and chat.

```sh
docker compose build
docker compose up -d
docker compose logs --tail=60 journal
```

The hosted service refuses startup without a valid HTTPS origin, vault key and initial admin login (or an existing password hash). Sign in via HTTPS, not the raw port. After the first successful login remove FXJ_ADMIN_PASSWORD from .env and recreate the journal container using `docker compose up -d --force-recreate journal`. The existing password hash persists.

Open the same HTTPS URL on Windows and Android and sign in with the journal admin login. In the Match-Trader connection page test and connect a read-only token **on this hosted journal**. Credentials are encrypted at rest with the mounted Fernet key (separate from the SQLite persistent volume). The app requires the logged-in session and configured Origin for changing a Match-Trader connection. The rest of the hosted application is read-only except specifically allowed account switching, funded records and risk limits. Hosted mode is designed for one trusted admin, not an internet multi-tenant SaaS. Use a strong password, firewall/VPN access restrictions, OS patching and backups.

The worker polls on the running server roughly every 90 seconds per loop; actual cadence depends on accounts/request duration. It honors Retry-After and exponential backoff for incremental failures; expired/revoked credentials require a new token. No streaming is assumed. The server stores historical records; when disconnected, saved readings are labelled. Local Android offline data works through the existing paired/offline architecture, not a newly implemented complete cloud offline cache. The HTTPS browser view needs internet. It can be added to the phone home screen from the browser if supported, without a desktop pairing code.

### Migrating existing records (optional, one authoritative journal)

Never copy a running SQLite file using ordinary file copy. Create a verified journal backup first. Stop the cloud service and local journal before any migration. Use the existing SQLite backup on a separate copy and transfer it privately, with screenshots/certificates if needed. If using Docker volumes, obtain the mount using `docker volume inspect`; ensure files are owned by UID 10001. Preserve an untouched local backup. On first cloud startup the existing database is upgraded with a pre-migration backup. Any copied login hash persists, and Windows keyring tokens are not portable: enter authorized credentials again on the cloud instance. Do not run independent import workers against the same account simultaneously. No bidirectional merge is included. MT5 Windows-local integration remains local; using it with the hosted journal when the laptop is switched off requires a separately authorized supported service.

### Operations / rollback

Back up the persistent journal-data volume and securely back up the encryption key separately. A lost key makes hosted saved tokens unusable; reissue tokens if necessary. Rotate the key with an explicit re-enrolment plan. Revoke tokens through the broker as well as using Disconnect in the app. A file delete cannot guarantee removal from old backups or storage snapshots. Do not expose the data directory or vault via a public file server.

To update, back up and rebuild, then recreate containers. Migration 0011 adds provider sync events and ledger records only; downgrade it only on a test copy (drops the new tables). Use the verified pre-upgrade backup to roll back production safely; retained previous releases will not understand revision 0011.

Docker image build, TLS certificate issuance, live Match-Trader API and physical device/laptop-off behavior still require deployment verification. Unit tests use isolated in-process test server and fixture data only. If the documented dependency versions are not available from your package registry, install compatible versions in a test environment and rerun tests; do not downgrade blindly.
