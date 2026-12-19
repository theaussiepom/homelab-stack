# Raspberry Pi 4 SSD host template

[Template index](../templates.md) · [Complete definition](../../../templates/pi-4-ssd.yaml) · [Thread router example](../../../examples/catalogue/thread-router.yaml)

Select `hosts.<id>.template: pi-4-ssd` for a new physical Raspberry Pi 4 with an 8 GiB memory budget and SSD root filesystem. This is a host template, not a Proxmox guest: it has no VMID, provider disk, image-template ID or PVE token. The current platform is ARM64 Raspberry Pi OS Lite based on Debian 13.

## Field meaning

`platform` fixes the supported board, architecture, OS family and release. `resources` supplies four CPU cores, 8192 MiB memory and a 512 MiB OS reserve for compiler admission; these fields do not resize physical hardware. `software` selects the declared Raspberry Pi NetworkManager, nftables and iproute2 packages. `monitoring` selects Linux monitoring when the site enables the existing shared Zabbix feature. The application can add Docker monitoring. No database monitor or Proxmox access token is installed on a Pi.

The site supplies a stable hyphenated host ID, hostname, Ethernet MAC, tagged management interface, other needed interfaces, local SSD roots and scoped policy. Exactly one interface has a default route. The flash seed owns management networking and SSH trust; Ansible owns subsequent declared host and app configuration. See the framework physical-host reference selected by your workflow for the closed contract and flasher commands.

## Installation and later changes

There is no legacy adoption path. First CD requires completed cloud-init, the commissioned host key, exact board/OS/network identity and SSD root. It registers that identity and preserves it on later runs. A different disk, machine or bootstrap receipt is refused. The template does not format media, commission Thread, enable backups or define OS upgrade/reboot policy.

The [complete example](../../../examples/catalogue/thread-router.yaml) and [documentation tests](../../../tests/test_documentation_examples.py) compare these records with the loaded source. Compilation and mocked deployment are distinct from a real Pi boot and live application acceptance.


## Declaration records

These supplied values are checked against the complete source; they are not a second schema.

| Declaration path | Selected value |
| --- | --- |
| <a id="declaration-platform"></a>`platform` | `object` |
| <a id="declaration-platform-board"></a>`platform.board` | `"raspberry-pi-4"` |
| <a id="declaration-platform-architecture"></a>`platform.architecture` | `"aarch64"` |
| <a id="declaration-platform-os"></a>`platform.os` | `"raspberry-pi-os"` |
| <a id="declaration-platform-release"></a>`platform.release` | `"13"` |
| <a id="declaration-resources"></a>`resources` | `object` |
| <a id="declaration-resources-cpu-cores"></a>`resources.cpu_cores` | `4` |
| <a id="declaration-resources-memory-mib"></a>`resources.memory_mib` | `8192` |
| <a id="declaration-resources-os-reserve-mib"></a>`resources.os_reserve_mib` | `512` |
| <a id="declaration-software"></a>`software` | `["pi-host"]` |
| <a id="declaration-monitoring"></a>`monitoring` | `object` |
| <a id="declaration-monitoring-profile"></a>`monitoring.profile` | `"linux-agent"` |
