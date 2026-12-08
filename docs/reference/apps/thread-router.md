# Thread border router

[Reference index](../README.md) · [Complete profile](../../../apps/thread-router.yaml) · [Complete synthetic site](../../../examples/catalogue/thread-router.yaml)

Select `apps.<id>.profile: thread-router` and `host: <physical-host-id>` to run the official OpenThread Border Router image on a Raspberry Pi 4. The image is selected by immutable digest in the shared catalogue. This profile restores an existing Thread router; it does not commission a new Thread network or change the radio firmware.

## Minimal usage

This app-selection fragment names `router` in the [complete synthetic site](../../../examples/catalogue/thread-router.yaml). The complete source supplies its interfaces, storage and radio bindings.

```yaml
apps:
  router:
    profile: thread-router
    host: pi-thread
    lifecycle: fresh
```

## Required bindings

| Binding | Requirement and effect |
| --- | --- |
| `control_interface` | Tagged management interface. The REST listener binds its IPv4 address on TCP 8081. |
| `infrastructure_interface` | Separate tagged infrastructure interface with IPv6 `auto` and no default route. Thread forwarding is confined to this interface and `wpan0`. |
| `data` | Writable local SSD directory mounted at `/data`. Its captured `thread` settings must already exist; missing state refuses startup. |
| `radio` | One exact `/dev/serial/by-id/` device. It maps to `/dev/ttyACM0`; `/dev/net/tun` is also supplied. |

The named REST endpoint is `rest_endpoint`. Endpoint declaration does not grant firewall access. The site must allow only its intended automation clients and administrators. Infrastructure policy must cover the site's actual IPv6 prefix, link discovery and Thread transport. The synthetic example supplies a deployment SSH grant, DNS, package downloads, time server and Thread rules; replace its documentation addresses before using it.

## Properties and resources

The profile supplies `baudrate: 460800`, `flow_control: true` and `log_level: 6`. Instance properties may override these fields. Baud rate must be one of 115200, 230400, 460800, 921600 or 1000000; flow control is a boolean; log level is an integer 0–7. Unknown fields and null values are refused. These settings must match the selected RCP radio and its firmware.

The container uses host networking and `NET_ADMIN`, with 512 MiB memory, one CPU and 128 PIDs. It has no privileged flag. Debian ARM64 Docker packages come from `pi-docker`; host packages come from the Pi template. The existing official container startup command is retained.

## First installation

Flash and bootstrap the new host using the framework's physical onboarding procedure. Preserve a consistent copy of the existing Thread settings before erasing the original SSD, then restore that copy under the declared local state directory. Keep the same RCP device and settings. Do not run two copies of the same router identity or manufacture a replacement dataset. A merely present directory is insufficient: the preflight requires bounded regular settings files with some content.

Select `lifecycle: fresh` for the new HomeLab-managed instance and retain that selection for ordinary later CD. `retained` is not a legacy import mode. The deployment checks SSH trust and hardware identity before installing packages, network configuration and the app. A role query reports `router`, `leader` or `child`, and TCP 8081 must listen. These checks do not prove that every Thread device works.

## Later deployments

Ordinary CD preserves machine, SSD, state paths, radio and app identities. Package or image changes can restart the router. Failure holds and supported rollback use the same protected deployment records as other applications. No old fleet service or second controller is required. Changes to bootstrap management networking require separate commissioning rather than an implicit update.

The state role is classified in the [recovery catalogue](../backup-coverage.md#thread-router). Classification does not enroll a physical backup job. Pi-local consistent capture, NAS transfer and an isolated recovery check must be commissioned separately; a Proxmox PBS guest worker cannot be reused on this host. Never run commissioning or dataset commands to make a backup.

## Invalid cases

An untagged host network is refused by the physical network validator. OTBR on a Proxmox guest, an infrastructure interface with a default route, or a listener on another port is refused during application binding. Unknown radio properties are refused before runtime rendering. Restore the declared physical placement, a separate IPv6-enabled infrastructure interface and management REST listener; do not widen firewall access to bypass a binding failure.

## Check the source

The complete synthetic example is exercised by `ProfileExampleIntegrations` in [the example tests](../../../tests/test_profile_examples.py). [Framework physical tests](https://github.com/theaussiepom/homelab/blob/main/blueprints/test_component_physical.py) check compilation and refusal boundaries; its deployment tests replace remote execution with fakes. Neither establishes first boot, radio connectivity or backup recovery on hardware. Follow [source testing](../../testing.md) and keep target acceptance separate.


## Declaration records

These supplied values are checked against the complete source; they are not a second schema.

| Declaration path | Selected value |
| --- | --- |
| <a id="declaration-adapter"></a>`adapter` | `"otbr"` |
| <a id="declaration-display-name"></a>`display_name` | `"Thread border router"` |
| <a id="declaration-interfaces"></a>`interfaces` | `object` |
| <a id="declaration-interfaces-control-interface"></a>`interfaces.control_interface` | `object` |
| <a id="declaration-interfaces-control-interface-required"></a>`interfaces.control_interface.required` | `true` |
| <a id="declaration-interfaces-control-interface-accepts"></a>`interfaces.control_interface.accepts` | `["guest-interface"]` |
| <a id="declaration-interfaces-infrastructure-interface"></a>`interfaces.infrastructure_interface` | `object` |
| <a id="declaration-interfaces-infrastructure-interface-required"></a>`interfaces.infrastructure_interface.required` | `true` |
| <a id="declaration-interfaces-infrastructure-interface-accepts"></a>`interfaces.infrastructure_interface.accepts` | `["guest-interface"]` |
| <a id="declaration-listeners"></a>`listeners` | `object` |
| <a id="declaration-listeners-rest-listener"></a>`listeners.rest_listener` | `object` |
| <a id="declaration-listeners-rest-listener-service"></a>`listeners.rest_listener.service` | `"otbr"` |
| <a id="declaration-listeners-rest-listener-namespace"></a>`listeners.rest_listener.namespace` | `"host"` |
| <a id="declaration-listeners-rest-listener-interface"></a>`listeners.rest_listener.interface` | `"control_interface"` |
| <a id="declaration-listeners-rest-listener-bind"></a>`listeners.rest_listener.bind` | `"interface"` |
| <a id="declaration-listeners-rest-listener-protocol"></a>`listeners.rest_listener.protocol` | `"tcp"` |
| <a id="declaration-listeners-rest-listener-port"></a>`listeners.rest_listener.port` | `8081` |
| <a id="declaration-endpoints"></a>`endpoints` | `object` |
| <a id="declaration-endpoints-rest-endpoint"></a>`endpoints.rest_endpoint` | `object` |
| <a id="declaration-endpoints-rest-endpoint-listener"></a>`endpoints.rest_endpoint.listener` | `"rest_listener"` |
| <a id="declaration-endpoints-rest-endpoint-protocol"></a>`endpoints.rest_endpoint.protocol` | `"http"` |
| <a id="declaration-endpoints-rest-endpoint-via"></a>`endpoints.rest_endpoint.via` | `"control_interface"` |
| <a id="declaration-storage"></a>`storage` | `object` |
| <a id="declaration-storage-data"></a>`storage.data` | `object` |
| <a id="declaration-storage-data-target"></a>`storage.data.target` | `"/data"` |
| <a id="declaration-storage-data-read-only"></a>`storage.data.read_only` | `false` |
| <a id="declaration-storage-data-required"></a>`storage.data.required` | `true` |
| <a id="declaration-storage-data-kind"></a>`storage.data.kind` | `"directory"` |
| <a id="declaration-devices"></a>`devices` | `object` |
| <a id="declaration-devices-radio"></a>`devices.radio` | `object` |
| <a id="declaration-devices-radio-type"></a>`devices.radio.type` | `"serial"` |
| <a id="declaration-devices-radio-required"></a>`devices.radio.required` | `true` |
| <a id="declaration-properties"></a>`properties` | `object` |
| <a id="declaration-properties-baudrate"></a>`properties.baudrate` | `460800` |
| <a id="declaration-properties-flow-control"></a>`properties.flow_control` | `true` |
| <a id="declaration-properties-log-level"></a>`properties.log_level` | `6` |
| <a id="declaration-software"></a>`software` | `["pi-docker", "thread-router-images"]` |
| <a id="declaration-runtime"></a>`runtime` | `["thread-router"]` |
| <a id="declaration-health"></a>`health` | `object` |
| <a id="declaration-health-ready"></a>`health.ready` | `object` |
| <a id="declaration-health-ready-profile"></a>`health.ready.profile` | `"adapter-ready"` |
| <a id="declaration-monitoring"></a>`monitoring` | `object` |
| <a id="declaration-monitoring-profile"></a>`monitoring.profile` | `"docker-agent"` |
| <a id="declaration-backup"></a>`backup` | `object` |
| <a id="declaration-backup-include"></a>`backup.include` | `object` |
| <a id="declaration-backup-include-data"></a>`backup.include.data` | `object` |
| <a id="declaration-backup-include-data-category"></a>`backup.include.data.category` | `"state"` |
| <a id="declaration-backup-include-data-capture"></a>`backup.include.data.capture` | `"application-export"` |
| <a id="declaration-backup-exclude"></a>`backup.exclude` | `{}` |
