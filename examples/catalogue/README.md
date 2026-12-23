# Complete profile compositions

These complete example configurations use invented inputs. You can check them offline and generate deployment files with the selected framework. Each YAML example is maintained in one place. References to existing resources and credentials do not supply their data or grant permission to deploy. Entries marked retained require an existing HomeLab-managed installation; the examples do not prescribe one fixed installation layout.

| Profile | Complete source | App instance |
| --- | --- | --- |
| [thread-router](../../docs/reference/apps/thread-router.md) | [thread-router.yaml](thread-router.yaml) | `router` |
| [scrypted](../../docs/reference/apps/scrypted.md) | [scrypted.yaml](scrypted.yaml) | `scrypted` |
| [homeassistant-custom](../../docs/reference/apps/homeassistant-custom.md) | [existing-automation.yaml](existing-automation.yaml) | `homeassistant` |
| [homeassistant-upstream-bound](../../docs/reference/apps/homeassistant-upstream-bound.md) | [existing-homeassistant-upstream.yaml](existing-homeassistant-upstream.yaml) | `homeassistant` |
| [homeassistant-bound](../../docs/reference/apps/homeassistant-bound.md) | [existing-automation-bound.yaml](existing-automation-bound.yaml) | `homeassistant` |
| [homeassistant-dual-web](../../docs/reference/apps/homeassistant-dual-web.md) | [existing-automation-dual-web.yaml](existing-automation-dual-web.yaml) | `homeassistant` |
| [node_red-custom](../../docs/reference/apps/node_red-custom.md) | [existing-automation.yaml](existing-automation.yaml) | `node_red` |
| [node_red-bound](../../docs/reference/apps/node_red-bound.md) | [existing-automation-bound.yaml](existing-automation-bound.yaml) | `node_red` |
| [bitwarden](../../docs/reference/apps/bitwarden.md) | [vault.yaml](vault.yaml) | `vault` |
| [cloudbeaver](../../docs/reference/apps/cloudbeaver.md) | [database-guis.yaml](database-guis.yaml) | `cloud` |
| [pihole](../../docs/reference/apps/pihole.md) | [site.yaml](local-dns/site.yaml) | `filtering` |
| [pihole-web](../../docs/reference/apps/pihole-web.md) | [site.yaml](local-dns-web/site.yaml) | `filtering` |
| [unbound](../../docs/reference/apps/unbound.md) | [starter](../../site.example.yaml) | `recursive_dns` |
| [authentik](../../docs/reference/apps/authentik.md) | [identity-monitoring.yaml](identity-monitoring.yaml) | `identity` |
| [influxdb](../../docs/reference/apps/influxdb.md) | [native-databases.yaml](native-databases.yaml) | `influxdb` |
| [influxdb-web](../../docs/reference/apps/influxdb-web.md) | [native-databases-web.yaml](native-databases-web.yaml) | `influxdb` |
| [traefik](../../docs/reference/apps/traefik.md) | [edge-management.yaml](edge-management.yaml) | `edge` |
| [mariadb](../../docs/reference/apps/mariadb.md) | [native-databases.yaml](native-databases.yaml) | `mariadb` |
| [zabbix](../../docs/reference/apps/zabbix.md) | [identity-monitoring.yaml](identity-monitoring.yaml) | `monitoring` |
| [mqtt](../../docs/reference/apps/mqtt.md) | [messaging-radio.yaml](messaging-radio.yaml) | `broker` |
| [mqtt_explorer](../../docs/reference/apps/mqtt_explorer.md) | [messaging-radio.yaml](messaging-radio.yaml) | `browser` |
| [music_assistant](../../docs/reference/apps/music_assistant.md) | [music.yaml](music.yaml) | `music` |
| [music_assistant-split](../../docs/reference/apps/music_assistant-split.md) | [music-split.yaml](music-split.yaml) | `music` |
| [pegaprox](../../docs/reference/apps/pegaprox.md) | [edge-management.yaml](edge-management.yaml) | `manager` |
| [renovate](../../docs/reference/apps/renovate.md) | [renovate.yaml](renovate.yaml) | `renovate` |
| [postgresql](../../docs/reference/apps/postgresql.md) | [native-databases.yaml](native-databases.yaml) | `postgresql` |
| [zigbee2mqtt](../../docs/reference/apps/zigbee2mqtt.md) | [messaging-radio.yaml](messaging-radio.yaml) | `radio` |
| [winet](../../docs/reference/apps/winet.md) | [messaging-radio.yaml](messaging-radio.yaml) | `telemetry` |
| [homeassistant](../../docs/reference/apps/homeassistant.md) | [new-automation.yaml](new-automation.yaml) | `homeassistant` |
| [node_red](../../docs/reference/apps/node_red.md) | [new-automation.yaml](new-automation.yaml) | `node_red` |
| [cloudbeaver-forward-auth](../../docs/reference/apps/cloudbeaver-forward-auth.md) | [database-forward-auth.yaml](database-forward-auth.yaml) | `administration` |
| [cloudbeaver-mariadb-admin](../../docs/reference/apps/cloudbeaver-mariadb-admin.md) | [database-guis.yaml](database-guis.yaml) | `administration` |
| [windfront](../../docs/reference/apps/windfront.md) | [windfront.yaml](windfront.yaml) | `ui` |

The Windfront composition creates a fresh UI while its two existing radio backends remain independently owned.

The Renovate composition creates a fresh CE instance with an explicitly owned PostgreSQL database and hourly repository scans.

The separate [fresh InfluxDB web example](new-influxdb-web.yaml) creates the native server and its optional web socket with distinct addresses. It does not initialize an organization, bucket or token, or grant browser access.

The public automation examples, Unbound without a storage mount, new database GUI workspaces and supported native database examples use `fresh` to permit creation of a new instance. Keep that policy for later deployments to the same HomeLab-managed instance. The other examples require existing HomeLab-managed resources. They cannot import another installation or prepare new application data.

Start with [the source environment](../../docs/guides/first-configuration.md) and select one actual file with `compile.py --check`; validation never runs its native actions. Each profile page explains the selected fields, first-use prerequisites, later deployment effects and refusals.

[Home Assistant through HTTPS](home-web.yaml) is a complete synthetic composition showing the instance, profile, guest interface role, named endpoint and exposure target together. See [composition](../../docs/guides/compose-a-site.md#follow-a-web-connection-through-the-configuration) and [consumer migration](../../docs/guides/images-and-updates.md#migrate-an-existing-consumer).


[Protected Pi-hole administration](pihole-forward-auth.yaml) demonstrates explicit forward authentication with an interface-bound backend and no separate Pi-hole password. CloudBeaver and MariaDB are optional scaffold inherited from the database-console composition, not Pi-hole prerequisites. It is source-only; verify SSO and network restrictions after deployment.
