# CloudBeaver profiles

Choose the canonical [OIDC gateway profile](reference/apps/cloudbeaver.md), its [MariaDB-admin variant](reference/apps/cloudbeaver-mariadb-admin.md), or the [direct Authentik forward-auth profile](reference/apps/cloudbeaver-forward-auth.md). The forward-auth variant runs one Community container on backend TCP 8978 and requires the separate `recovery_password` secret; the gateway variants use OIDC policy inputs. Each page explains workspace/account ownership, required inputs and first-installation/later-transition limits.

## Connections and dedicated administration

See the selected profile's requirements and [Connect apps](guides/connect-apps.md#database-connections). Select managed PostgreSQL or MariaDB administration only when you need its powerful account privileges. Listing a database connection alone does not grant those privileges or initialize the database. A retained move to forward authentication preserves the existing recovery identity/password and verifies the old gateway before retiring it; health or redirect success does not prove either a fresh browser login or local recovery login.

## Saved credentials and retained state

See [Cloud workspace/inputs](reference/apps/cloudbeaver.md#connections-accounts-and-private-inputs) and [Secrets, data and configuration](secrets.md). Saved managed credentials are plaintext at rest in the protected workspace; no encrypted-at-rest guarantee is claimed.
