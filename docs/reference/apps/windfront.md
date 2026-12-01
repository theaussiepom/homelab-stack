[Documentation](../../README.md) / [Reference](../README.md)

# WindFront

Use one standalone WindFront UI for two existing Zigbee2MQTT servers. The [profile](../../../apps/windfront.yaml) runs the official image in its own Compose project. Each backend remains responsible for its radio, MQTT identity, configuration and backups.

## Minimal usage

This **app-selection fragment** comes from the [complete synthetic example](../../../examples/catalogue/windfront.yaml), instance `ui`:

```yaml
apps:
  ui:
    profile: windfront
    guest: edge
    lifecycle: fresh
```

After the [source-only setup](../../guides/first-configuration.md), validate the complete example:

```sh
"$PYTHON" "$FRAMEWORK/blueprints/compile.py" --stack "$STACK" --site "$STACK/examples/catalogue/windfront.yaml" --check
```

The example declares outbound access to two synthetic API endpoints. It has no public ingress or authentication and must not be deployed unchanged. A real site must add its protected HTTPS exposure and appropriate client restrictions.

## Interfaces and connections

Bind `web_interface`, `primary_interface` and `secondary_interface` to physical guest interfaces. The two backend roles may use the same interface or different networks. Bind `private_interface` to this app's private network. HTTP is published only on the selected guest address, TCP 8088, forwarding to container TCP 8080. One instance per guest uses this supplied fixed publication; a separately authored profile needs a distinct socket for additional instances.

Connections `primary` and `secondary` are required HTTP endpoint references. Both backends must expose `/api` with frontend support enabled. No readiness dependency is imposed: the UI can start before a backend and reconnect when it becomes available. Connections do not create firewall rules. The framework limits proxy traffic to these exact peers and paths rather than allowing arbitrary destinations.

Supply `properties.instances` with two entries binding `connection: primary` and `connection: secondary` to distinct display `name` values. Names do not rename networks or devices. The [framework contract](https://github.com/theaussiepom/homelab/blob/2266510c5b7bdd9d5d0ff7ee6941b5dfe8c80ecf/docs/reference/windfront.md) defines allowed characters, ordering, limits and errors. No credentials are embedded in browser configuration.

## Software, resources and recovery

The profile selects `docker`, `curl`, `windfront-images`, `container-host` and `windfront` from the [shared catalogue](../software-and-runtime.md). [images.json](../../../images.json) owns the official image version and digest for Renovate. The container has 96 MiB, 0.5 CPU and 64 PIDs; account for the guest OS reserve and other apps when placing it. The image uses standard Docker capabilities for nginx startup and worker privilege dropping, with no privilege escalation or coordinator mounts. The upstream startup script needs a writable image filesystem to substitute the public labels.

No persistent storage role is declared. The generated proxy file is reconstructable from source and included by normal guest runtime-file recovery when enrolled. Browser preferences stay in the browser. See the [recovery boundary](../backup-coverage.md#windfront); this UI's backup cannot recover either Zigbee network.

## First installation

Use `fresh` for a new independently owned UI. Supply both endpoints, interface bindings, labels and protected ingress. Do not create a second coordinator or copy backend data. Validate the shared address, both live sources and Permit join source choices without sending commands or opening pairing.

## Later deployments

Keep project and runtime-file identities stable, retaining `fresh` on later ordinary deployments. Image or UI configuration changes may recreate this container. Neither backend is changed or restarted by the profile. Retire older public UI routes only after shared ingress and both source connections pass. Turning off builtin backend pages is a separate backend configuration decision; the APIs must remain enabled.

## Invalid cases

Missing connections fail `component.connection-required`. Unknown or repeated connection names, unused connections, duplicate endpoints and unsupported backend transport fail `component.connection-target`. Empty, duplicate or unsafe display names fail `component.property`. Correct the source declarations; do not relax proxy restrictions. [Library checks](../../testing.md) cover declarations and real composition; deployed service and browser acceptance remain separate.

## Declaration records

These supplied values come from [windfront.yaml](../../../apps/windfront.yaml); the library tests compare every row with the actual definition.

| Declaration path | Selected value |
| --- | --- |
| <a id="declaration-adapter"></a>`adapter` | `"windfront"` |
| <a id="declaration-display-name"></a>`display_name` | `"Zigbee WindFront"` |
| <a id="declaration-interfaces"></a>`interfaces` | `object` |
| <a id="declaration-interfaces-web-interface"></a>`interfaces.web_interface` | `object` |
| <a id="declaration-interfaces-web-interface-required"></a>`interfaces.web_interface.required` | `true` |
| <a id="declaration-interfaces-web-interface-accepts"></a>`interfaces.web_interface.accepts` | `["guest-interface"]` |
| <a id="declaration-interfaces-private-interface"></a>`interfaces.private_interface` | `object` |
| <a id="declaration-interfaces-private-interface-required"></a>`interfaces.private_interface.required` | `true` |
| <a id="declaration-interfaces-private-interface-accepts"></a>`interfaces.private_interface.accepts` | `["app-network"]` |
| <a id="declaration-interfaces-primary-interface"></a>`interfaces.primary_interface` | `object` |
| <a id="declaration-interfaces-primary-interface-required"></a>`interfaces.primary_interface.required` | `true` |
| <a id="declaration-interfaces-primary-interface-accepts"></a>`interfaces.primary_interface.accepts` | `["guest-interface"]` |
| <a id="declaration-interfaces-secondary-interface"></a>`interfaces.secondary_interface` | `object` |
| <a id="declaration-interfaces-secondary-interface-required"></a>`interfaces.secondary_interface.required` | `true` |
| <a id="declaration-interfaces-secondary-interface-accepts"></a>`interfaces.secondary_interface.accepts` | `["guest-interface"]` |
| <a id="declaration-listeners"></a>`listeners` | `object` |
| <a id="declaration-listeners-web-listener"></a>`listeners.web_listener` | `object` |
| <a id="declaration-listeners-web-listener-service"></a>`listeners.web_listener.service` | `"windfront"` |
| <a id="declaration-listeners-web-listener-namespace"></a>`listeners.web_listener.namespace` | `"app-network"` |
| <a id="declaration-listeners-web-listener-interface"></a>`listeners.web_listener.interface` | `"private_interface"` |
| <a id="declaration-listeners-web-listener-bind"></a>`listeners.web_listener.bind` | `"wildcard"` |
| <a id="declaration-listeners-web-listener-protocol"></a>`listeners.web_listener.protocol` | `"tcp"` |
| <a id="declaration-listeners-web-listener-port"></a>`listeners.web_listener.port` | `8080` |
| <a id="declaration-listeners-web-listener-publish"></a>`listeners.web_listener.publish` | `object` |
| <a id="declaration-listeners-web-listener-publish-scope"></a>`listeners.web_listener.publish.scope` | `"guest-interface"` |
| <a id="declaration-listeners-web-listener-publish-interface"></a>`listeners.web_listener.publish.interface` | `"web_interface"` |
| <a id="declaration-listeners-web-listener-publish-port"></a>`listeners.web_listener.publish.port` | `8088` |
| <a id="declaration-endpoints"></a>`endpoints` | `object` |
| <a id="declaration-endpoints-web-endpoint"></a>`endpoints.web_endpoint` | `object` |
| <a id="declaration-endpoints-web-endpoint-listener"></a>`endpoints.web_endpoint.listener` | `"web_listener"` |
| <a id="declaration-endpoints-web-endpoint-protocol"></a>`endpoints.web_endpoint.protocol` | `"http"` |
| <a id="declaration-endpoints-web-endpoint-via"></a>`endpoints.web_endpoint.via` | `"web_interface"` |
| <a id="declaration-connections"></a>`connections` | `object` |
| <a id="declaration-connections-primary"></a>`connections.primary` | `object` |
| <a id="declaration-connections-primary-type"></a>`connections.primary.type` | `"http"` |
| <a id="declaration-connections-primary-required"></a>`connections.primary.required` | `true` |
| <a id="declaration-connections-secondary"></a>`connections.secondary` | `object` |
| <a id="declaration-connections-secondary-type"></a>`connections.secondary.type` | `"http"` |
| <a id="declaration-connections-secondary-required"></a>`connections.secondary.required` | `true` |
| <a id="declaration-software"></a>`software` | `["docker", "curl", "windfront-images"]` |
| <a id="declaration-runtime"></a>`runtime` | `["container-host", "windfront"]` |
| <a id="declaration-health"></a>`health` | `object` |
| <a id="declaration-health-ready"></a>`health.ready` | `object` |
| <a id="declaration-health-ready-profile"></a>`health.ready.profile` | `"adapter-ready"` |
| <a id="declaration-monitoring"></a>`monitoring` | `object` |
| <a id="declaration-monitoring-profile"></a>`monitoring.profile` | `"docker-agent"` |
| <a id="declaration-backup"></a>`backup` | `object` |
| <a id="declaration-backup-live-capture"></a>`backup.live_capture` | `object` |
| <a id="declaration-backup-live-capture-method"></a>`backup.live_capture.method` | `"files"` |
| <a id="declaration-backup-include"></a>`backup.include` | `{}` |
| <a id="declaration-backup-exclude"></a>`backup.exclude` | `{}` |
