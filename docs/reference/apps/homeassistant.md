[Documentation](../../README.md) / [Reference](../README.md)

# Home Assistant — `homeassistant`

Start Home Assistant with the declared official public image and a new configuration directory. It runs independently of the other application profiles.

[Choose](#choose-this-profile) · [Interfaces](#interfaces) · [Listeners](#listeners-and-endpoints) · [Storage](#storage) · [Inputs](#connections-accounts-and-private-inputs) · [Properties](#application-properties) · [Software](#software-and-resource-policy) · [Update](#check-and-update) · [Declared fields](#declaration-records)

## Choose this profile

| Setting | Value |
| --- | --- |
| Site selection | `apps.<instance>.profile: homeassistant` |
| Adapter | `homeassistant` |
| Owned containers | `homeassistant` |
| Multiple instances | Fixed host TCP 8123; put another instance on another guest. |

This profile runs on Debian LXC on Proxmox. Compilation checks the configuration, and local helper tests check the controller code. Neither check verifies a deployed service.

The complete reusable declaration is [homeassistant.yaml](../../../apps/homeassistant.yaml). Select it for an app in your site configuration. Your site supplies the VMID, network-interface address and credentials, and controls permission to deploy. See [Compose a site](../../guides/compose-a-site.md).

For prepared custom software, choose [`homeassistant-custom`](homeassistant-custom.md). See [consumer migration](../../guides/images-and-updates.md#migrate-an-existing-consumer) before changing an existing selection.

## Application requirements

The configuration initializer creates the app’s subdirectory only when it is absent. You must supply a nonempty subpath on a volume whose provider ownership has been verified. The initializer does not change the file owner of an existing directory tree or adopt a directory that HomeLab does not manage. Optional integrations do not make Node-RED, databases, MQTT, identity or ingress mandatory.

## First installation

This profile can create a new configuration directory beneath the declared provider volume and start the public image. Home Assistant onboarding and household integrations are separate user setup, not supplied configuration.

For a complete example using the creation policy, see [examples/catalogue/new-automation.yaml](../../../examples/catalogue/new-automation.yaml), app `homeassistant`. The example must resolve and generate deployment files successfully. These checks do not prove that the service has been deployed.

## Minimal usage

The following is an **app-selection fragment**, not a complete site. Its instance ID and values come from the [complete synthetic composition](../../../examples/catalogue/new-automation.yaml).

```yaml
apps:
  homeassistant:
    profile: homeassistant
    guest: homeassistant-public
    lifecycle: fresh
```

### Practical complete example

Use app `homeassistant` in [examples/catalogue/new-automation.yaml](../../../examples/catalogue/new-automation.yaml). Check the dependencies and inputs that must already exist before using this example. Entries with `retained` require resources that HomeLab already manages; they cannot import another installation.

After [the source-only setup](../../guides/first-configuration.md) defines STACK, FRAMEWORK and PYTHON:

```sh
"$PYTHON" "$FRAMEWORK/blueprints/compile.py" --stack "$STACK" --site "$STACK/examples/catalogue/new-automation.yaml" --check
```

The command should compile every selected guest without reading credentials or contacting a guest, container or device. The integration test also generates each guest’s deployment files and checks its resources, identities, application files and health-check definitions.

## Interfaces

A role describes a network connection the app needs. Its [binding](../declaration-records.md#follow-the-selected-field-to-its-effect) selects an interface or network inside the app’s guest. [Interface composition](../../guides/multiple-interfaces.md) explains physical interfaces, guest loopback and private app networks.

| Role | Required in profile | Accepted binding scopes |
| --- | --- | --- |
| `web_interface` | Yes | `guest-interface` |
| `home_interface` | No; selected capability can require it | `guest-interface` |
| `database_interface` | No; selected capability can require it | `guest-interface` |
| `metrics_interface` | No; selected capability can require it | `guest-interface` |
| `broker_interface` | No; selected capability can require it | `guest-interface` |

Bind each selected role to a named guest NIC with `{interface: NIC_ID}`. A role names an application requirement; it does not create another NIC. See [Multiple interfaces](../../guides/multiple-interfaces.md).

## Listeners and endpoints

| Listener | Owned service / namespace | Bind | Container/native socket | Publication |
| --- | --- | --- | --- | --- |
| `web_listener` | `homeassistant` / `host` | `wildcard` via `web_interface` | `8123/tcp` | None; listener remains in its declared namespace |

| Endpoint | Protocol | Resolves through |
| --- | --- | --- |
| `web_endpoint` | `http` | `web_listener` via `web_interface` |

A wildcard host listener can accept connections through interfaces other than the advertised NIC. An endpoint gives consumers an address and port. It does not create a firewall rule or HTTPS route, or make a consumer wait for the service.

## Storage

The target is the path the app uses. Its [site binding](https://github.com/theaussiepom/homelab/blob/ccc36c3e6a319ec0b63cf7a9892a9ce480e4922f/docs/reference/storage.md#app-storage-bindings) selects the HomeLab-managed data on the guest. Read [preparation](../../guides/installation.md#prepare-a-consuming-site) before treating an existing directory as usable.

| Role | Required | Target | Type / access | Fresh initializer |
| --- | --- | --- | --- | --- |
| `config` | Yes | `/config` | directory / writable | Create-only 0:0 mode 0700 |
| `media` | Conditional / optional | `/media` | directory / writable | None |
| `community` | Conditional / optional | `/hacsfiles` | directory / writable | None |
| `startup` | Conditional / optional | `/startup` | directory / read-only | None |

Bind each storage role to a guest volume and subpath, or to a supported path on the guest’s root filesystem. HomeLab checks existing data without changing its file owner or moving it. Where a profile supports initialization, it creates only a new app subdirectory on a volume whose provider ownership has been verified. It does not initialize an existing directory.

## Connections, accounts and private inputs

| Connection role | Type | Required | Allowed explicit readiness | Allowed managed accounts |
| --- | --- | --- | --- | --- |
| `recorder` | `mariadb` | No | `start` | None |
| `metrics` | `influxdb` | No | `start` | None |
| `broker` | `mqtt` | No | `start` | None |

The readiness column lists the ordering options you can choose. Set `readiness` explicitly on the site connection to make one app wait for another. Referencing a value alone creates no wait and permits no network traffic. See [Connect apps](../../guides/connect-apps.md).

No direct app secret role is declared.

## Application properties

These are instance inputs under `apps.<id>.properties`, distinct from [reusable declaration values](#declaration-records). The selected adapter defines the [accepted fields, types and constraints](https://github.com/theaussiepom/homelab/blob/ccc36c3e6a319ec0b63cf7a9892a9ce480e4922f/docs/reference/app-properties.md).

| Property | Presence / default | Meaning / constraint |
| --- | --- | --- |
| mdns | Optional mapping | `interface` and `startup` name declared roles. The interface role must bind to a physical guest interface, and the storage role must be read-only at `/startup`. This capability requires `lifecycle: retained` and the explicitly selected `homeassistant-mdns` runtime. The base runtime does not grant `NET_ADMIN`. |

## Invalid cases

Start from the complete [examples/catalogue/new-automation.yaml](../../../examples/catalogue/new-automation.yaml), app `homeassistant`, using the [source-only setup](../../guides/first-configuration.md). Change only the input described; retain the rest of that composition. Diagnostics below are emitted results, not inferred field paths. Where no `at` context appears, no field path was emitted.

| Invalid variation | Actual refusal and enforcing layer | Cause and supported correction |
| --- | --- | --- |
| <a id="invalid-omit-web-interface"></a>Remove the app’s `interfaces.web_interface` binding. | `component.invalid` — Profile binding during app resolution. | This selection requires the physical web role. Restore its binding to the declared guest NIC; an endpoint or exposure cannot substitute for the role. |
| <a id="invalid-mdns-missing-startup-field"></a>Set `properties.mdns` to `{interface: web_interface}`, omitting `startup`. | `component.fields at apps.homeassistant.properties` — Closed mDNS property validation. | The mDNS object requires both role identifiers. Restore a complete supported selection with its read-only startup binding, explicit mDNS runtime and retained lifecycle, or omit mDNS when it is not selected. Adding the missing name alone does not prepare those prerequisites. |

After repair, resolve the same complete source and generate every guest’s deployment packet; expect both to pass as the unchanged baseline does. Source checks neither inspect credential contents nor establish installation, routing, socket isolation or service recovery on a target.

The existing [complete-profile integrations](../../../tests/test_profile_examples.py) and [composition cases](../../../tests/test_component_composition.py) exercise the real selected framework. Its validators, binding checks and packet/file builders enforce these boundaries; the [testing guide](../../testing.md#documentation-conformance) explains the evidence limits.

## Software and resource policy

Software selections: [`docker`](../software-and-runtime.md#registration-software-docker), [`curl`](../software-and-runtime.md#registration-software-curl), [`homeassistant-upstream-images`](../software-and-runtime.md#registration-software-homeassistant-upstream-images). Runtime selections: [`container-host`](../software-and-runtime.md#registration-runtime-profiles-container-host), [`homeassistant`](../software-and-runtime.md#registration-runtime-profiles-homeassistant).

| Image role | Authoritative catalogue ID | Selection policy |
| --- | --- | --- |
| `homeassistant` | `homeassistant_upstream` | Immutable registry digest |

| Owned service | Memory MiB | CPU limit | PID limit |
| --- | --- | --- | --- |
| `homeassistant` | 2048 | 2 | 512 |

These reservations and limits determine whether the workloads fit on a guest. They do not measure how much traffic the service can handle. Guest memory must also leave enough capacity for the operating system’s effective reserve. Security and process defaults and package versions are listed once in [Software and runtime](../software-and-runtime.md); [templates](../templates.md) define guest defaults.

## Later deployments

HomeLab updates the same instance with its existing configuration directory. The initializer does not run again against existing data; household settings and onboarding choices remain in that HomeLab-managed configuration.

Both `fresh` and `retained` can update an instance that HomeLab already manages. Keep `fresh` after creating an instance with that policy; do not change it after each deployment. `retained` requires an existing HomeLab-managed instance and cannot create one.

### Check and update

Keep the same app, service and project identities, writable storage paths and credential owners. Read [Images and updates](../../guides/images-and-updates.md) before changing software and [Troubleshooting](../../troubleshooting.md) for a refusal. Before an ordinary update, HomeLab checks the current ownership records, matching deployment state and preserved private inputs. Selecting a profile cannot clear a HOLD left by an unresolved operation or adopt data that HomeLab does not manage.

Follow [Start here](../../start-here.md) to set up the commands, then run the [library checks](../../testing.md). After an authorized deployment, check the service’s endpoint, authentication and selected integrations. Compilation alone does not verify them.

Framework: [lifecycle](https://github.com/theaussiepom/homelab/blob/ccc36c3e6a319ec0b63cf7a9892a9ce480e4922f/docs/reference/lifecycle.md), [property types](https://github.com/theaussiepom/homelab/blob/ccc36c3e6a319ec0b63cf7a9892a9ce480e4922f/docs/reference/app-properties.md), [app bindings](https://github.com/theaussiepom/homelab/blob/ccc36c3e6a319ec0b63cf7a9892a9ce480e4922f/docs/reference/apps.md) and [support](https://github.com/theaussiepom/homelab/blob/ccc36c3e6a319ec0b63cf7a9892a9ce480e4922f/docs/reference/support.md). Adapter trace: [runtime source](https://github.com/theaussiepom/homelab/blob/ccc36c3e6a319ec0b63cf7a9892a9ce480e4922f/proxmox/applications/component_runtime.py).

## Backup coverage

See the [storage classifications and capture requirements](../backup-coverage.md#homeassistant) and [PBS backup guide](../../backup.md). A declared classification does not prove that a backup is installed or that a restore has succeeded.

## Live backup selection

This profile supplies the `sqlite` capture method. It is used only when the site selects live file views; adding the profile alone does not change an existing backup job. See [live methods and recovery limits](../backup-coverage.md#live-capture-methods) for the required host capability, this method's behavior and verification boundary. The exact supplied fields are in [Declaration records](#declaration-backup-live-capture).

## Declaration records

These are the complete supplied fields in [homeassistant.yaml](../../../apps/homeassistant.yaml), including named role objects. An `object` row introduces the fields below it; `{}` means an explicitly empty mapping. Quoted values are strings, and lists preserve declaration order. These are **profile definition values**. Site apps can change only the inputs their contract accepts. [Reading declaration records](../declaration-records.md) explains omission, binding, ownership and the compatible types. The tests compare this table with the loaded profile definition.

| Declaration path | Selected value |
| --- | --- |
| <a id="declaration-adapter"></a>`adapter` | `"homeassistant"` |
| <a id="declaration-display-name"></a>`display_name` | `"Home Assistant"` |
| <a id="declaration-interfaces"></a>`interfaces` | `object` |
| <a id="declaration-interfaces-web-interface"></a>`interfaces.web_interface` | `object` |
| <a id="declaration-interfaces-web-interface-required"></a>`interfaces.web_interface.required` | `true` |
| <a id="declaration-interfaces-web-interface-accepts"></a>`interfaces.web_interface.accepts` | `["guest-interface"]` |
| <a id="declaration-interfaces-home-interface"></a>`interfaces.home_interface` | `object` |
| <a id="declaration-interfaces-home-interface-required"></a>`interfaces.home_interface.required` | `false` |
| <a id="declaration-interfaces-home-interface-accepts"></a>`interfaces.home_interface.accepts` | `["guest-interface"]` |
| <a id="declaration-interfaces-database-interface"></a>`interfaces.database_interface` | `object` |
| <a id="declaration-interfaces-database-interface-required"></a>`interfaces.database_interface.required` | `false` |
| <a id="declaration-interfaces-database-interface-accepts"></a>`interfaces.database_interface.accepts` | `["guest-interface"]` |
| <a id="declaration-interfaces-metrics-interface"></a>`interfaces.metrics_interface` | `object` |
| <a id="declaration-interfaces-metrics-interface-required"></a>`interfaces.metrics_interface.required` | `false` |
| <a id="declaration-interfaces-metrics-interface-accepts"></a>`interfaces.metrics_interface.accepts` | `["guest-interface"]` |
| <a id="declaration-interfaces-broker-interface"></a>`interfaces.broker_interface` | `object` |
| <a id="declaration-interfaces-broker-interface-required"></a>`interfaces.broker_interface.required` | `false` |
| <a id="declaration-interfaces-broker-interface-accepts"></a>`interfaces.broker_interface.accepts` | `["guest-interface"]` |
| <a id="declaration-listeners"></a>`listeners` | `object` |
| <a id="declaration-listeners-web-listener"></a>`listeners.web_listener` | `object` |
| <a id="declaration-listeners-web-listener-service"></a>`listeners.web_listener.service` | `"homeassistant"` |
| <a id="declaration-listeners-web-listener-namespace"></a>`listeners.web_listener.namespace` | `"host"` |
| <a id="declaration-listeners-web-listener-interface"></a>`listeners.web_listener.interface` | `"web_interface"` |
| <a id="declaration-listeners-web-listener-bind"></a>`listeners.web_listener.bind` | `"wildcard"` |
| <a id="declaration-listeners-web-listener-protocol"></a>`listeners.web_listener.protocol` | `"tcp"` |
| <a id="declaration-listeners-web-listener-port"></a>`listeners.web_listener.port` | `8123` |
| <a id="declaration-endpoints"></a>`endpoints` | `object` |
| <a id="declaration-endpoints-web-endpoint"></a>`endpoints.web_endpoint` | `object` |
| <a id="declaration-endpoints-web-endpoint-listener"></a>`endpoints.web_endpoint.listener` | `"web_listener"` |
| <a id="declaration-endpoints-web-endpoint-protocol"></a>`endpoints.web_endpoint.protocol` | `"http"` |
| <a id="declaration-endpoints-web-endpoint-via"></a>`endpoints.web_endpoint.via` | `"web_interface"` |
| <a id="declaration-storage"></a>`storage` | `object` |
| <a id="declaration-storage-config"></a>`storage.config` | `object` |
| <a id="declaration-storage-config-target"></a>`storage.config.target` | `"/config"` |
| <a id="declaration-storage-config-read-only"></a>`storage.config.read_only` | `false` |
| <a id="declaration-storage-config-required"></a>`storage.config.required` | `true` |
| <a id="declaration-storage-config-kind"></a>`storage.config.kind` | `"directory"` |
| <a id="declaration-storage-config-initialize"></a>`storage.config.initialize` | `object` |
| <a id="declaration-storage-config-initialize-type"></a>`storage.config.initialize.type` | `"directory"` |
| <a id="declaration-storage-config-initialize-uid"></a>`storage.config.initialize.uid` | `0` |
| <a id="declaration-storage-config-initialize-gid"></a>`storage.config.initialize.gid` | `0` |
| <a id="declaration-storage-config-initialize-mode"></a>`storage.config.initialize.mode` | `"0700"` |
| <a id="declaration-storage-media"></a>`storage.media` | `object` |
| <a id="declaration-storage-media-target"></a>`storage.media.target` | `"/media"` |
| <a id="declaration-storage-media-read-only"></a>`storage.media.read_only` | `false` |
| <a id="declaration-storage-media-required"></a>`storage.media.required` | `false` |
| <a id="declaration-storage-media-kind"></a>`storage.media.kind` | `"directory"` |
| <a id="declaration-storage-community"></a>`storage.community` | `object` |
| <a id="declaration-storage-community-target"></a>`storage.community.target` | `"/hacsfiles"` |
| <a id="declaration-storage-community-read-only"></a>`storage.community.read_only` | `false` |
| <a id="declaration-storage-community-required"></a>`storage.community.required` | `false` |
| <a id="declaration-storage-community-kind"></a>`storage.community.kind` | `"directory"` |
| <a id="declaration-storage-startup"></a>`storage.startup` | `object` |
| <a id="declaration-storage-startup-target"></a>`storage.startup.target` | `"/startup"` |
| <a id="declaration-storage-startup-read-only"></a>`storage.startup.read_only` | `true` |
| <a id="declaration-storage-startup-required"></a>`storage.startup.required` | `false` |
| <a id="declaration-storage-startup-kind"></a>`storage.startup.kind` | `"directory"` |
| <a id="declaration-connections"></a>`connections` | `object` |
| <a id="declaration-connections-recorder"></a>`connections.recorder` | `object` |
| <a id="declaration-connections-recorder-type"></a>`connections.recorder.type` | `"mariadb"` |
| <a id="declaration-connections-recorder-required"></a>`connections.recorder.required` | `false` |
| <a id="declaration-connections-recorder-readiness"></a>`connections.recorder.readiness` | `["start"]` |
| <a id="declaration-connections-metrics"></a>`connections.metrics` | `object` |
| <a id="declaration-connections-metrics-type"></a>`connections.metrics.type` | `"influxdb"` |
| <a id="declaration-connections-metrics-required"></a>`connections.metrics.required` | `false` |
| <a id="declaration-connections-metrics-readiness"></a>`connections.metrics.readiness` | `["start"]` |
| <a id="declaration-connections-broker"></a>`connections.broker` | `object` |
| <a id="declaration-connections-broker-type"></a>`connections.broker.type` | `"mqtt"` |
| <a id="declaration-connections-broker-required"></a>`connections.broker.required` | `false` |
| <a id="declaration-connections-broker-readiness"></a>`connections.broker.readiness` | `["start"]` |
| <a id="declaration-software"></a>`software` | `["docker", "curl", "homeassistant-upstream-images"]` |
| <a id="declaration-runtime"></a>`runtime` | `["container-host", "homeassistant"]` |
| <a id="declaration-health"></a>`health` | `object` |
| <a id="declaration-health-ready"></a>`health.ready` | `object` |
| <a id="declaration-health-ready-profile"></a>`health.ready.profile` | `"adapter-ready"` |
| <a id="declaration-monitoring"></a>`monitoring` | `object` |
| <a id="declaration-monitoring-profile"></a>`monitoring.profile` | `"docker-agent"` |
| <a id="declaration-backup"></a>`backup` | `object` |
| <a id="declaration-backup-include"></a>`backup.include` | `object` |
| <a id="declaration-backup-include-config"></a>`backup.include.config` | `object` |
| <a id="declaration-backup-include-config-category"></a>`backup.include.config.category` | `"state"` |
| <a id="declaration-backup-include-config-capture"></a>`backup.include.config.capture` | `"application-export"` |
| <a id="declaration-backup-include-media"></a>`backup.include.media` | `object` |
| <a id="declaration-backup-include-media-category"></a>`backup.include.media.category` | `"state"` |
| <a id="declaration-backup-include-media-capture"></a>`backup.include.media.capture` | `"application-export"` |
| <a id="declaration-backup-include-community"></a>`backup.include.community` | `object` |
| <a id="declaration-backup-include-community-category"></a>`backup.include.community.category` | `"state"` |
| <a id="declaration-backup-include-community-capture"></a>`backup.include.community.capture` | `"application-export"` |
| <a id="declaration-backup-include-startup"></a>`backup.include.startup` | `object` |
| <a id="declaration-backup-include-startup-category"></a>`backup.include.startup.category` | `"configuration"` |
| <a id="declaration-backup-include-startup-capture"></a>`backup.include.startup.capture` | `"files"` |
| <a id="declaration-backup-exclude"></a>`backup.exclude` | `{}` |
| <a id="declaration-backup-live-capture"></a>`backup.live_capture` | `object` |
| <a id="declaration-backup-live-capture-method"></a>`backup.live_capture.method` | `"sqlite"` |
| <a id="declaration-backup-live-capture-databases"></a>`backup.live_capture.databases` | `[{"storage": "config", "path": "home-assistant_v2.db", "when": "local-recorder"}]` |
