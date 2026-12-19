# Guest and physical host templates

[Documentation index](../README.md) · [Reference index](README.md)

Physical hosts select the separate [Pi 4 SSD template](templates/pi-4-ssd.md)
under `hosts.<id>.template`. Its flash/bootstrap boundary and hardware identity
replace provider provisioning. The Proxmox template rules below apply to guests.

Choose a template for reusable guest defaults. A site still supplies the provider context, lifecycle policy, VMID, hostname, template image and root storage. It also declares network interfaces, selects the control interface, and binds app data and Compose projects where needed. Templates allocate none of those values and select no app bundle.

## Choose a template

| Selection | Intended use | Complete default records |
| --- | --- | --- |
| `base` | Minimal guest defaults; selected apps contribute their own software and runtime requirements | [Base](templates/base.md) |
| `docker` | Guest explicitly selects Docker software and container-host runtime before apps are added | [Docker](templates/docker.md) |

A container app can select Docker through its profile even on `base`, as the [standalone resolver](../../site.example.yaml) demonstrates. Template selection is separate from application lifecycle or ownership.

## Override and change effects

The resolver copies the template's `resources`, `startup` and `security` maps, then replaces **direct keys** supplied by the guest. An absent or empty partial map inherits; null is not an empty map. Guest software and runtime sequences append to template selections; an empty list adds nothing and does not remove inherited selections. Guest monitoring replaces the whole reference mapping; omission inherits, while an empty mapping or null does not disable monitoring.

A template change reaches every inheriting guest. An explicit guest field remains authoritative for that field. Compare resolved output before adopting a library change. See the [Docker partial override](templates/docker.md#partial-override) for a checked example and [composition guide](../guides/compose-a-site.md#2-give-each-guest-its-facts) for complete surrounding inputs.

The runtime reserves at least 256 MiB for the operating system. Selected apps, including PegaProx, can require a higher reserve. The memory reserved for native services and containers must fit in the capacity left over. These values are deployment requirements, not measurements of service capacity.

## Installation and later changes

A template has no independent installation or service health operation. The guest and its apps follow the selected [lifecycle](https://github.com/theaussiepom/homelab/blob/d1baf706420e7ca553b85854b5e8cd0596a5b6c2/docs/reference/lifecycle.md). `fresh` is a supported creation policy retained for later updates to the same HomeLab-managed instance; `retained` requires genuine HomeLab ownership and refuses creation.

Changing CPU, memory or startup settings changes the declared infrastructure and can interrupt the guest. The [saved-plan policy](https://github.com/theaussiepom/homelab/blob/d1baf706420e7ca553b85854b5e8cd0596a5b6c2/docs/reference/lifecycle.md#infrastructure-plan-policy) requires an active planned guest and preserves disk/mount identities. It permits guarded grow-only changes to an owned ZFS root subvolume without a recording bind and to an owned PBS staging subvolume, alongside the explicitly supported PBS flag/staging-preparation changes. These are exact ownership, native readback and state-admission paths, not general data-volume resize support. Root growth preserves native protection; a submitted resize that later fails requires forward reconciliation rather than automatic shrink. Shrinking, replacement, data relocation, protection removal and adoption remain refused. Read [updates](../guides/images-and-updates.md) and [installation verification](../guides/installation.md) before operating.
