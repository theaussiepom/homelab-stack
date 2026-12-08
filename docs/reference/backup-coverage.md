# Application backup coverage

[Configure PBS backups](../backup.md) · [PBS client profile](backup-profiles.md) · [Profile catalogue](README.md)

This catalogue states what each application needs for recovery. It does not report installed protection or a verified restore. App bindings connect profile storage roles to actual guest volumes or root-filesystem paths. Only bound optional roles produce paths. HomeLab lists generated runtime files individually; public source and Git cannot replace private credentials or encryption keys.

- **files** identifies configuration files for capture. Verify the actual path and file ownership when preparing the installation.
- **application-export** requires consistent application state. A live job uses the profile's supported export from a stable file view. The legacy mode requires explicit permission to pause the app; copying its changing directory is insufficient.
- **database-export** requires the database’s native export procedure. Its live engine directory is excluded from selected file capture.
- **transient** and **rebuildable** explicitly exclude a role from selected application recovery. Exclusion neither deletes the original data nor excludes an entire volume from native full-guest backup.
- **external-recordings** excludes only Scrypted's separately mounted persistent recording store from its local-state capture. It does not classify recordings as rebuildable or claim an independent recording backup.

## Native databases

| Producer | Required native recovery set | Configuration retained separately |
| --- | --- | --- |
| PostgreSQL | Preserve compatible native backups or logical exports, roles and globals, extensions, locale and version metadata, and keys. Verify the actual restored databases. | `/etc/postgresql` |
| MariaDB | Select the framework live InnoDB export through site `backup.job.capture.database_live`, with minimum required schemas. It includes additional non-system schemas, separates application SQL from users/grants and plugin metadata, and refuses incompatible engines. Verify compatible isolated recovery and continued writes; database-only recovery does not include consumers’ files. See the [framework capture contract](https://github.com/theaussiepom/homelab/blob/d1baf706420e7ca553b85854b5e8cd0596a5b6c2/docs/reference/backup.md#live-mariadb-export). | `/etc/mysql` |
| InfluxDB | Preserve a native backup, organization, bucket and authentication information, and version and engine metadata. Verify queries and writes after restore. | `/etc/influxdb` |

Each database owns its credentials and the procedure that keeps its export consistent. Another app's database connection is not a backup producer. A configured root `backup.job` runs the supported native producers: the legacy mode coordinates a pause window, while [live capture](#live-capture-methods) follows database dependencies and records independent recovery closures. Bare `backup:` installs no timer. Testing restores and maintaining the NAS and PBS server remain site responsibilities.

## Application recovery notes

| App | Authoritative recovery material and consistency limits |
| --- | --- |
| Home Assistant | Preserve configuration, `.storage`, authentication, fabric and pairing records, other private state, compatible custom integrations and patches, and selected media. Recover an external recorder separately when selected. An existing SQLite database needs consistent capture. |
| Node-RED | Preserve flows, credentials, the credential-encryption key, settings, modules and persistent context from one usable generation. Keep private API and OpenID Connect inputs independently recoverable when the guest does not retain them. |
| Bitwarden | `/etc/bitwarden` includes attachments and application protection files. Match it to the MariaDB generation and required environment and encryption files; a database-only copy cannot recover the vault. Logs are excluded. |
| Authentik | Preserve the matching PostgreSQL generation, secret key, application files, media, custom templates and certificates. Coordinate file capture with the database backup so the restored generation is consistent. |
| MQTT | Preserve broker configuration, passwords and certificates, retained messages, durable sessions and quality-of-service persistence. Use a capture procedure that keeps the broker’s state consistent; do not publish synthetic device commands as a backup test. |
| MQTT Explorer | Preserve saved connections and user-interface state, plus the separately managed broker account. Capturing the GUI does not back up the broker. |
| Zigbee2MQTT | Preserve keys, devices, groups, databases and state, together with existing coordinator backups, hardware and firmware identity, and backup age. Routine capture must not issue radio or non-volatile-memory commands, reset the coordinator or activate a duplicate coordinator. |
| Pi-hole | Preserve configuration, private state and a native copy of `gravity.db`. Live capture excludes query-history `pihole-FTL.db` and its journals from the configuration role as well as the separately classified query-history volume. The actual FTL path must match those exclusions. DNS stays running in live mode. |
| Unbound | Preserve configuration, private control and server keys, and trust-anchor state. Device nodes, chroot nodes and cache can be rebuilt. The mixed runtime `var` role needs capture that accounts for the service’s changing state; do not guess which files matter. |
| Music Assistant | Preserve provider identities, authentication and private app state, including consistent SQLite or native artifacts. A backup test must not issue playback or player commands. |
| PegaProx | Preserve configuration, encryption keys, accounts and consistently captured encrypted SQLite data and other state. Application logs are excluded; database files alone cannot restore the key. |
| CloudBeaver | Preserve the workspace, saved connections, private settings and ownership records for generated accounts. Managed database contents must be backed up by their native database producers. |
| Traefik | Preserve ACME accounts and certificates, managed static and dynamic configuration, and required provider and trust inputs. Keep the renewal and account identities. Public route definitions that can be regenerated are separate rebuild inputs. |
| Zabbix | Preserve the PostgreSQL recovery set, managed runtime configuration, agent pre-shared keys, Proxmox token and trust inputs, and required InfluxDB data when selected. Recovery does not imply rotating each guest’s credentials. |
| WiNet | Preserve managed options and runtime configuration, plus the required inverter and MQTT credentials. This profile has no separate storage volume; it still has protected configuration. |

Database-only copies, one SQLite export taken while it is running, file-integrity checks and a successful PBS upload establish different facts. None alone proves that the related application and database can be restored together. Site verification must establish matching generations and independently recoverable credentials and keys. The profile’s capture classification does not claim that every vendor recovery export or service restore has already been performed.

## Live capture methods

The profile's `backup.live_capture` is a capability, not an automatic change
to an existing site. Select `backup.job.capture.file_views: zfs` and prepare
the dedicated restricted host capability described by the
[framework live-backup contract](https://github.com/theaussiepom/homelab/blob/d1baf706420e7ca553b85854b5e8cd0596a5b6c2/docs/reference/live-backup.md).
The existing [complete backup example](../../site.backup.example.yaml) keeps
legacy selection; the framework's linked live example demonstrates the opt-in.

| Profiles | Selected method and recovery boundary |
| --- | --- |
| Home Assistant variants | Export captured local Recorder SQLite with its WAL when no MariaDB relation is declared. With MariaDB, recover that native database separately and exclude stale local Recorder files. Configuration and media remain selected files. |
| Music Assistant variants | Native SQLite copies of `auth.db` and `library.db`; preserve provider/authentication files alongside them. Exclude only the transient `.cache/pulse_capture` runtime subtree. The two database copies are not one database transaction. |
| PegaProx | Native SQLCipher copy of `pegaprox.db` with the matching managed runtime key, using the installed image's connector. Exclude transient `syslog.db` and journals. No key generation or plaintext fallback. |
| Scrypted | Native LevelDB copy of the captured `scrypted.db` directory using the installed image's library. Excluded NAS recordings remain outside this archive; no plugin/server startup or camera commands. |
| MQTT | One persistence signal, then require a fresh persistence file before the file snapshot. The broker stays running; a stale file fails without retrying the signal. |
| Bitwarden / Authentik | File views plus references derived from the preceding native database export. Required local files must exist and predate that export. Same-guest pairing and changes during the interval refuse; this is not a distributed transaction. |
| Node-RED variants | Capture persisted flows, credentials, settings and files. Memory context is not recoverable from a file archive. Filesystem context includes only its last flushed state; validate the configured store and flush interval separately. |
| Zigbee2MQTT | Capture existing data and coordinator-backup files. Check backup age and hardware identity during recovery; no fresh radio backup, restart or coordinator commands are issued. |
| Traefik, Unbound, WiNet, MQTT Explorer, Renovate, Zabbix | Selected configuration/state files from a stable view. External databases retain their native producers; runtime-only memory is not included. |
| CloudBeaver variants | Explicit pause exception for the H2 workspace. Resume immediately after its local capture, before waiting on another guest or uploading. |

### Music runtime exclusion

Both Music Assistant profiles exclude `.cache/pulse_capture` relative to their bound `data` role in live mode. The [upstream capture helper](https://github.com/music-assistant/server/blob/2.10.14/music_assistant/helpers/pulse_capture.py) creates a private PulseAudio daemon socket and PCM FIFOs there, removes the runtime tree on shutdown, and removes stale pipes when launching a new daemon. These process communication endpoints are recreated rather than restored. The exclusion leaves provider/authentication files, SQLite databases, other cache paths and similarly named sibling directories selected. Unexpected sockets or devices anywhere else still fail the existing backup intake check.

This is a literal path exclusion through the existing live-capture contract, not a directory cleanup or a playback operation. Updating the library selection changes coverage through normal CD; readiness and a later scheduled capture remain separate target evidence. Source tests exercise real FIFO/socket entries and preserve the refusal outside the selected subtree; they do not prove a new capture or restore on a deployed Music instance.

### First installation

Prepare the restricted host key, owning ZFS file datasets, supported installed
formats and dedicated staging capacity before enabling a schedule. Raw native
database volumes and excluded recordings cannot supply file views. Profile
validation and offline compilation do not verify host permissions, snapshot
visibility or a service restore.

### Later deployments

Ordinary CD updates backup tooling and coverage without replacing application
images or data. Start a cutover with `schedule.enabled: false`; qualify a
controlled capture, encrypted readback and isolated restore before enabling
the schedule through CD. Preserve existing keys, failed records and PBS
history. There is no fallback pause for an unsupported live method.

## Exact profile storage dispositions

Every registered variant is listed below. Paths are application mount targets, not site allocations; the compiler derives the real source from each binding.

### authentik

[Application reference](apps/authentik.md) · [Definition](../../apps/authentik.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `media` — `/data/media` | state | application-export |
| `templates` — `/templates` | configuration | files |
| `certs` — `/certs` | configuration | files |
| `data` — `/data` | state | application-export |

### bitwarden

[Application reference](apps/bitwarden.md) · [Definition](../../apps/bitwarden.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `data` — `/etc/bitwarden` | state | application-export |
| `logs` — `/var/log/bitwarden` | Excluded: transient | None |

### cloudbeaver-forward-auth

[Application reference](apps/cloudbeaver-forward-auth.md) · [Definition](../../apps/cloudbeaver-forward-auth.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `workspace` — `/opt/cloudbeaver/workspace` | state | application-export |

### cloudbeaver-mariadb-admin

[Application reference](apps/cloudbeaver-mariadb-admin.md) · [Definition](../../apps/cloudbeaver-mariadb-admin.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `workspace` — `/opt/cloudbeaver/workspace` | state | application-export |

### cloudbeaver

[Application reference](apps/cloudbeaver.md) · [Definition](../../apps/cloudbeaver.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `workspace` — `/opt/cloudbeaver/workspace` | state | application-export |

### homeassistant

[Application reference](apps/homeassistant.md) · [Definition](../../apps/homeassistant.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `config` — `/config` | state | application-export |
| `media` — `/media` | state | application-export |
| `community` — `/hacsfiles` | state | application-export |
| `startup` — `/startup` | configuration | files |

### homeassistant-custom

[Application reference](apps/homeassistant-custom.md) · [Definition](../../apps/homeassistant-custom.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `config` — `/config` | state | application-export |
| `media` — `/media` | state | application-export |
| `community` — `/hacsfiles` | state | application-export |
| `startup` — `/startup` | configuration | files |

### homeassistant-bound

[Application reference](apps/homeassistant-bound.md) · [Definition](../../apps/homeassistant-bound.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `config` — `/config` | state | application-export |
| `media` — `/media` | state | application-export |
| `community` — `/hacsfiles` | state | application-export |
| `startup` — `/startup` | configuration | files |

### homeassistant-upstream-bound

[Application reference](apps/homeassistant-upstream-bound.md) · [Definition](../../apps/homeassistant-upstream-bound.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `config` — `/config` | state | application-export |
| `media` — `/media` | state | application-export |
| `community` — `/hacsfiles` | state | application-export |
| `startup` — `/startup` | configuration | files |

### homeassistant-dual-web

[Application reference](apps/homeassistant-dual-web.md) · [Definition](../../apps/homeassistant-dual-web.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `config` — `/config` | state | application-export |
| `media` — `/media` | state | application-export |
| `community` — `/hacsfiles` | state | application-export |
| `startup` — `/startup` | configuration | files |


### influxdb

[Application reference](apps/influxdb.md) · [Definition](../../apps/influxdb.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `data` — `/var/lib/influxdb` | database | database-export |

### influxdb-web

[Application reference](apps/influxdb-web.md) · [Definition](../../apps/influxdb-web.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `data` — `/var/lib/influxdb` | database | database-export |

### mariadb

[Application reference](apps/mariadb.md) · [Definition](../../apps/mariadb.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `data` — `/var/lib/mysql` | database | database-export |

### mqtt

[Application reference](apps/mqtt.md) · [Definition](../../apps/mqtt.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `config` — `/mosquitto/config` | configuration | files |
| `data` — `/mosquitto/data` | state | application-export |
| `log` — `/mosquitto/log` | Excluded: transient | None |

### mqtt_explorer

[Application reference](apps/mqtt_explorer.md) · [Definition](../../apps/mqtt_explorer.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `data` — `/app/data` | state | application-export |

### music_assistant

[Application reference](apps/music_assistant.md) · [Definition](../../apps/music_assistant.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `data` — `/data` | state | application-export |

### music_assistant-split

[Application reference](apps/music_assistant-split.md) · [Definition](../../apps/music_assistant-split.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `data` — `/data` | state | application-export |

### node_red

[Application reference](apps/node_red.md) · [Definition](../../apps/node_red.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `data` — `/data` | state | application-export |

### node_red-custom

[Application reference](apps/node_red-custom.md) · [Definition](../../apps/node_red-custom.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `data` — `/data` | state | application-export |
| `config` — `/config` | state | application-export |
| `settings` — `/runtime-settings.js` | configuration | files |
| `healthcheck` — `/healthcheck.js` | Excluded: rebuildable | None |

Prepare the excluded health wrapper using the [rebuild source](#node-red-health-wrapper-recovery)
before recovering this app; its absence from selected capture does not make it optional.

### node_red-bound

[Application reference](apps/node_red-bound.md) · [Definition](../../apps/node_red-bound.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `data` — `/data` | state | application-export |
| `config` — `/config` | state | application-export |
| `settings` — `/runtime-settings.js` | configuration | files |
| `healthcheck` — `/healthcheck.js` | Excluded: rebuildable | None |

The bound profile also needs the [recoverable health wrapper](#node-red-health-wrapper-recovery)
before CD can start and check the app.

<a id="node-red-health-wrapper-recovery"></a>
#### Rebuild the Node-RED health wrapper

The reusable wrapper is versioned as
[`node-red-healthcheck.js`](https://github.com/theaussiepom/homelab/blob/d1baf706420e7ca553b85854b5e8cd0596a5b6c2/proxmox/applications/node-red-healthcheck.js).
Use the same framework revision selected by this Stack. During recovery,
separately prepare that file at the app's bound `healthcheck` storage source
before CD. The profile mounts it read-only at `/healthcheck.js`; it reads the
recovered `/config/settings.js` and uses `NODE_RED_WEB_ADDRESS` when selected.
If you maintain a different wrapper, keep its version and a separate recoverable
copy. The public helper cannot reproduce custom behavior that it does not contain.

### pegaprox

[Application reference](apps/pegaprox.md) · [Definition](../../apps/pegaprox.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `config` — `/app/config` | state | application-export |
| `logs` — `/app/logs` | Excluded: transient | None |

### pihole

[Application reference](apps/pihole.md) · [Definition](../../apps/pihole.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `config` — `/etc/pihole` | state | application-export |
| `database` — `/ftl-db` | Excluded: transient | None |

### pihole-web

[Application reference](apps/pihole-web.md) · [Definition](../../apps/pihole-web.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `config` — `/etc/pihole` | state | application-export |
| `database` — `/ftl-db` | Excluded: transient | None |

### postgresql

[Application reference](apps/postgresql.md) · [Definition](../../apps/postgresql.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `data` — `/var/lib/postgresql` | database | database-export |

### scrypted

[Application reference](apps/scrypted.md) · [Definition](../../apps/scrypted.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `data` — `/server/volume` | state | application-export |
| `recordings` — `/nvr` | Excluded: external-recordings | None |

A live job uses the profile's LevelDB capture method from a stable ZFS file view without pausing Scrypted. Only the legacy capture mode pauses the owned Scrypted service, with explicit permission, while capturing local configuration and database state. NAS recordings remain persistent data outside this local-state backup; the exclusion makes no claim that recordings are rebuildable or independently backed up. See [live methods](#live-capture-methods).

### traefik

[Application reference](apps/traefik.md) · [Definition](../../apps/traefik.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `certs` — `/var/traefik/certs` | state | application-export |

### unbound

[Application reference](apps/unbound.md) · [Definition](../../apps/unbound.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `config` — `/opt/unbound/etc/unbound` | configuration | files |
| `dev` — `/opt/unbound/etc/unbound/dev` | Excluded: transient | None |
| `var` — `/opt/unbound/etc/unbound/var` | state | application-export |
| `control_key` — `/opt/unbound/etc/unbound/unbound_control.key` | configuration | files |
| `control_cert` — `/opt/unbound/etc/unbound/unbound_control.pem` | configuration | files |
| `server_key` — `/opt/unbound/etc/unbound/unbound_server.key` | configuration | files |
| `server_cert` — `/opt/unbound/etc/unbound/unbound_server.pem` | configuration | files |

### winet

[Application reference](apps/winet.md) · [Definition](../../apps/winet.yaml)

No declared storage roles. Preserve the individually owned runtime inputs and the related native database recovery sets where configured.

### zabbix

[Application reference](apps/zabbix.md) · [Definition](../../apps/zabbix.yaml)

No declared storage roles. Preserve the individually owned runtime inputs and the related native database recovery sets where configured.

### zigbee2mqtt

[Application reference](apps/zigbee2mqtt.md) · [Definition](../../apps/zigbee2mqtt.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `data` — `/app/data` | state | application-export |

### renovate

[Application reference](apps/renovate.md) · [Definition](../../apps/renovate.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `scratch` — `/tmp` | Excluded: transient | None |
| `cache` — `/opt/containerbase` | Excluded: rebuildable | None |

The framework includes the sealed private environment and PostgreSQL application-database ownership record in their respective configuration inventories. PostgreSQL's native database export contains Renovate's database and role. Keep the GitHub App private key, licence and terms acceptance in protected recovery custody. A cache rebuild is not a database restore; isolated CE recovery has not been verified.

### thread-router

[Application reference](apps/thread-router.md) · [Definition](../../apps/thread-router.yaml)

| Role / app target | Disposition | Capture requirement |
| --- | --- | --- |
| `data` — `/data` | state | application-export |

Stored Thread settings must be captured consistently with the selected radio identity and configuration. This classification does not install a physical backup worker or prove the radio's current state. Pi-local capture and NAS intake require their own commissioning; do not run dataset, reset or commissioning commands to obtain a backup.

### windfront

[Application reference](apps/windfront.md) · [Definition](../../apps/windfront.yaml)

No declared storage roles.

WindFront declares no persistent storage roles. Its generated proxy configuration and image selection are rebuild inputs; the ordinary enrolled guest also captures its managed runtime file. Zigbee databases, network keys and coordinator backups remain owned by each Zigbee2MQTT backend. Capturing this UI does not recover either radio network.
