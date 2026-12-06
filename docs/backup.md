# Configure PBS backups

[Documentation index](README.md) · [PBS client profile](reference/backup-profiles.md) · [Application coverage](reference/backup-coverage.md) · [Software selection](reference/software-and-runtime.md)

HomeLab can prepare the Proxmox Backup Client in your guests and, with an explicitly configured job, install a coordinated backup schedule. The library supplies the client software and classifies application data. Your site supplies the existing PBS destination, protected credentials, network access and permission to pause selected services. Source compilation does not run a backup or prove that an application can be restored.

## Select client preparation

Add the bare `backup` property at site root to select shared defaults. This is a **site-root fragment**, not a complete site:

```yaml
backup:
```

This library registers one [pbs-client profile](reference/backup-profiles.md). `backup: null`, `backup: {}` and `backup: {profile: pbs-client}` select the same profile. Root presence selects shared settings but installs nothing on its own; `backup: true` and `backup: false` are rejected. Add the same bare `backup:` marker to each guest you want to enroll. Unenrolled guests keep their existing software and provider volume defaults. Apps keep their independently selected profiles and placement.

Guest enrollment without a job installs no timer and assumes no destination, credential or permission to interrupt a service. Add `backup.job` only when its inputs are prepared. The [selected framework backup contract](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/reference/backup.md) defines validation, generated deployment inputs, coordinated capture and execution. The library owns its client package and repository selection and each app’s recovery classification.

For an operational job, `backup.defaults` can share the client interface and staging-volume names. Shared size limits remain in `backup.job.limits`. Each enrolled guest resolves the names against its own declarations. Its `backup:` object can override `interface`, `staging_volume`, `backup_id` or `limits`. Omission of the guest field leaves that guest unenrolled; root defaults and protected volumes do not enroll it. Defaults and nonempty guest bindings require an operational job, so preparation-only source keeps the bare, null or empty markers.

Before deploying, follow the framework’s [complete backup setup guide](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/backup/README.md). It covers the verified datastore, independent recovery key, management token, first and repeated CD, and isolated restore. The procedures belong to the framework; this page explains this library’s selections.

## Run the complete offline example

Use the `FRAMEWORK`, `STACK` and `PYTHON` paths from [First configuration](guides/first-configuration.md):

```sh
"$PYTHON" "$FRAMEWORK/blueprints/compile.py" \
  --stack "$STACK" --site "$STACK/site.backup.example.yaml" --check
```

The [complete synthetic resolver site](../site.backup.example.yaml) includes an operational job with a PBS endpoint, public recovery-key fixture, management-secret reference, UTC schedule, explicit transfer policy and dedicated staging volume. Offline compilation requires no PBS server and opens no secret files. It checks the composition and generated deployment inputs; it does not install a schedule or execute a backup. The default `site.example.yaml` omits backup entirely and keeps its previous deployment behavior. Deploying the separate backup example requires replacing its invented inputs with the real, reviewed prerequisites.

## Protect managed volumes explicitly

With shared backup settings selected and the guest enrolled, add `backup:` to each managed volume that contains authoritative application data. The following is a **guest volume fragment**, not a site:

```yaml
volumes:
  application:
    storage: local
    slot: 0
    path: /srv/example-application
    size_gib: 8
    backup:
  cache:
    storage: local
    slot: 1
    path: /srv/example-cache
    size_gib: 2
```

The generated native full-guest backup flags include `application` and exclude `cache`. A volume marker also accepts null or an empty object, but not a Boolean. App bindings reuse the declared paths; profiles do not repeat the site’s filesystem roots. Within an enrolled guest, an authoritative app role cannot use an unmarked managed volume. This also applies to a native database’s engine volume, whose coherent database export is a separate requirement.

Data excluded from selected application recovery may still be copied by a full native volume backup if it shares a protected volume. Use separate volumes when that exclusion matters to backup size. A root-filesystem path does not create another provider mount or a separate native backup flag.

## What each deployment does

An enrolled guest receives this profile’s exact client package and recovery coverage. Preparation alone installs/checks coverage without PBS credentials or a timer. For an operational selection, follow the framework’s [expected setup/guest sequence](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/backup/configure.md#review-the-generated-change). PBS uses a command-line client; no always-running guest daemon is required.

The client-only repository uses Proxmox’s documented HTTP APT endpoint. APT verifies signed release metadata and package hashes against the official Trixie keyring, whose bytes are checked against the library’s recorded digest. This authenticates package contents without encrypting package-download traffic. The keyring retains the vendor’s two published archive keys. HomeLab uses no `trusted=yes`, insecure APT option or disabled certificate check. See the vendor’s [client repository and SecureApt guidance](https://pbs.proxmox.com/docs/installation.html#proxmox-backup-client-only-repository).

The coverage record identifies the guest, configuration paths, bound storage roles, individually managed runtime files, related database endpoints and native full-volume inclusion flags. Every library storage role has an explicit inclusion or exclusion. The compiler rejects missing classifications; an optional role that is not bound produces no invented host path.

When root monitoring is also selected, the framework adds each guest’s Zabbix agent configuration, existing pre-shared key and successful ownership receipt. Downloaded package caches can be rebuilt. Controller credentials and failed-operation records still need separate protected recovery storage.

## Database and application consistency

Native database settings need protection alongside data: PostgreSQL uses `/etc/postgresql`, MariaDB `/etc/mysql` and InfluxDB `/etc/influxdb`. The framework’s native adapters supply these settings paths; profiles do not repeat them. Live engine directories are classified as `database-export` and recorded with `include: false` for selected file capture. The [native database recovery guide](reference/backup-coverage.md#native-databases) describes the required recovery sets. Full-guest backups provide additional protection and do not replace coherent database exports.

With `backup.job`, PostgreSQL uses its installed major version's `pg_dumpall`, including globals. InfluxDB uses its native full backup with a selected private operator token. Each MariaDB producer must select exactly one of `database_lock` (the legacy all-database read-lock export) or `database_live` (the supported live InnoDB export with explicit required schemas). These selections are mutually exclusive for that producer. See the [MariaDB contract](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/reference/backup.md#live-mariadb-export). An app's database connection identifies a recovery relationship; it does not itself perform a backup.

Choose the file-capture mode explicitly:

- Omitting `backup.job.capture.file_views` retains the **legacy coordinated window**. Every `application-export` app requires explicit permission in `job.capture.pause`. All members complete their checks before selected writers pause; native exports and app files are captured in that window, then services resume before encrypted upload. The manifest records the related database/file generations. This is not a distributed transaction or a verified restore.
- Setting `backup.job.capture.file_views: zfs` selects **live capture**. Each included app needs its profile's supported method and the context's restricted ZFS file-view capability. CloudBeaver is the only permitted pause exception, and resumes after its own local capture before upload or waiting on another guest. Scrypted uses its declared LevelDB method without a pause. The controller runs bounded guest workers in database-dependency order and records each recovery closure independently; it does not promise one fleet-wide capture window. A failed dependency blocks its consumers while completed independent captures remain accepted. There is no pause/freeze fallback for an unsupported live method.

See [live methods and recovery limits](reference/backup-coverage.md#live-capture-methods) and the selected framework's [live-capture contract](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/reference/live-backup.md) before changing an existing job. Merely adding a profile capability does not switch its capture mode. Neither mode recreates containers, operates radios, plays media or establishes whole-application recovery; verify the related files, databases and credentials together in isolation.

## First installation and later deployments

### Upgrading from manually supplied client credentials

This release changes the backup contract. Earlier configurations could enroll guests from root settings and supplied `auth_id`, `password`, `encryption_key` and `key_password` in job clients. The new contract requires guest enrollment markers, a management credential and recovery public key, and rejects those old client credential fields. Updating the framework pin alone is not a supported upgrade for such a site.

Before selecting this release, inventory whether the old configuration was merely compiled or actually commissioned. For an uncommissioned configuration, prepare the new inputs, add the intended guest markers, select shared client bindings and any guest overrides, compile the complete site and inspect the resulting membership before CD. Do not infer absence of live ownership from an empty local checkout.

For an already commissioned legacy job, **retain its working source pins, schedule, client keys, tokens, namespaces, snapshots and protected ownership records**. There is no automatic conversion or supported in-place key import in this release. Do not remove old fields and let CD generate new keys over an existing installation; do not clear records, disable protection or delete old namespaces to satisfy validation. Establish and independently test a separately reviewed environmental handover before upgrading that installation. It must preserve access to old generations and prove replacement backups and recovery before retiring any old schedule. Until that handover exists, remain on the prior supported combination. The [backup setup guide](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/backup/README.md) describes new managed enrollment, not a legacy migration executor.

### Prepare the controller's scheduler

Before operational setup, prepare the existing CD account’s [persistent user manager](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/backup/configure.md#prepare-the-controllers-persistent-user-manager). That task owns its root-admin preparation and hardening prerequisites; ordinary CD neither uses local `sudo` nor adopts or restarts an unsafe manager.

An installation with a working system-scope `homelab-backup-<job-name>` service/timer from the preceding framework needs a separately reviewed scheduler handover before selecting this release. Preparing the user manager alone does not convert that schedule: setup refuses the system-scope namesake. Keep its working source pins and backup protection until that handover is available. This also applies to managed enrollment using the preceding framework, even without the legacy client-credential fields described above. Do not stop, remove or adopt the old alarm merely to make setup pass.

Use the framework’s [installed paths and user-scope inspection commands](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/backup/operations.md#find-the-schedule-and-completion-records) to check the owned schedule. An installed timer does not prove a scheduled capture or restore; keep that evidence separate.

### Repeating managed deployments

Use the framework’s [setup and repeated-deployment task](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/backup/configure.md) and [expected job sequence](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/backup/configure.md#review-the-generated-change). This library’s guest marker selects its client profile; root settings alone do not enroll guests. The existing guest `display_name` changes only the visible job label, not IDs, hostnames or Environments. The public example assumes a prepared PBS server and adds no DNS deployment dependency.

Preserve client credentials, member identities and failed evidence. New or changed coverage requires the affected guest’s successful Configure backup step; disabled membership remains protected and cannot manufacture readiness or silently retire protection. Consult the [retirement limits](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/reference/backup.md#later-deployments-and-retirement) before removing a commissioned job or member.

## Bind an operational job

Follow the [complete synthetic job](../site.backup.example.yaml) and its [dedicated-volume guest](../examples/backup/guests/resolver.yaml). The framework documents [every nested job field](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/reference/backup.md#operational-job). Reuse existing external endpoints, guest interfaces and volumes instead of repeating addresses or paths. Prepare the existing management input using the [credential-placement matrix](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/backup/access.md#what-goes-where), including each selected job’s actual protected Environment. Supply the recovery public PEM through a site-relative file. CD creates and preserves client credentials; do not author per-client token or encryption-key references.

- Enroll each intended client with its guest `backup:` field. The compiler derives membership from those fields, including enrolled guests disabled for deployment. With the guest-binding form shown here, do not maintain another client list. Sites retaining the compatible explicit `backup.job.clients` form must also add each enrolled guest's bindings to that map; its keys must match enrollment exactly. CD derives its stable namespace/account identity, creates its native encryption key once, and verifies saved ownership on subsequent deployments. The management token and recovery private key are never guest inputs.
- Select a dedicated managed ZFS-pool staging subvolume with no app bindings and no `backup:` marker. Its capacity must be at least four times the client's effective byte limit. A new guest can receive it during normal creation; an existing HomeLab-managed guest needs the separately approved [storage preparation](#prepare-storage-before-enrollment) first. Preserve existing volume identities, slots, order, sizes and options.
- Select the backup interface and declare network access to the PBS endpoint. Before capture, the runtime checks that the route uses the selected device and source address; it rejects fallback to the management path.
- Select the capture mode above. Permit only its required pauses. For each MariaDB producer select either `database_lock` or `database_live`, and name every InfluxDB producer and its token reference in `influx_tokens`. Existing database connections supply recovery associations without adding deployment dependencies.
- Choose UTC `hourly`, `daily` or `HH:MM` scheduling, with limits on jitter, file count, bytes and duration. One controller timer coordinates all members under the existing deployment locks. It reads each member’s actually completed deployment; skipping an app in the latest deployment does not remove its protection.

### Prepare storage before enrollment

The site supplies a storage ID, not a filesystem-type override. An operational job currently requires the selected storage to be a non-shared `zfspool` and staging to be an isolated subvolume. CD checks that support floor before creation or apply and rejects other formats. The example's `example-local` pool is synthetic: successful offline compilation does not prove that a real pool exists or has the required type. Follow the [staging-volume contract](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/reference/backup.md#backup-client-staging-volume) when selecting actual storage.

For an already managed guest, the pinned provider treats mount-list edits as replacement. Do not expect ordinary CD to attach the new volume in place. First obtain a separately reviewed and authorized [environmental preparation plan](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/backup/configure.md#prepare-storage-for-an-already-managed-guest), including any required service interruption. It must preserve existing data and mounts, set only the declared native backup flags, and prepare exactly the declared empty staging subvolume at the next slot. Neither this guide nor a successful compile grants that operation, backend editing or disposition of an unresolved deployment HOLD.

With the operational job selected, subsequent CD verifies the prepared active mount sequence, exact allocation and trusted guest filesystem before reconciling the saved plan and recording genuine ordinary success. Later deployments preserve owned backup history and identities. Client preparation without an operational job still refuses changed mount drift. The framework owns these checks; the library adds no migration flag, recovery receipt or alternative deployment path.

## Size clients independently

Keep required size defaults in `backup.job.limits`. Each guest may override `max_bytes`, `max_files` or both under its own `backup.limits`; omitted fields inherit those defaults. The phase timeout remains shared and cannot be overridden per client. The [framework field reference](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/reference/backup.md#backup-client-limits) owns the accepted bounds and the [complete mixed-client example](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/examples/backup/README.md#size-clients-independently) demonstrates an overriding member alongside an inheriting member.

This is a **guest `backup:` fragment** for the [resolver declaration](../examples/backup/guests/resolver.yaml) in the [complete operational site](../site.backup.example.yaml). It gives that guest a 64 MiB byte limit and 20,000-entry limit while inheriting `primary`, `backup-stage` and the shared 300-second timeout. The existing 1 GiB staging volume exceeds four times the new byte limit. Replace only the resolver's bare `backup:` marker with this object, then rerun the [offline check](#run-the-complete-offline-example); no other site fields or protected inputs need to change for this synthetic variation.

```yaml
backup:
  limits:
    max_bytes: 67108864
    max_files: 20000
```

Size real limits from complete native database exports, selected-file archives and metadata, with growth allowance. Database-directory usage is not an export measurement. The dedicated staging volume must be at least four times that client's effective byte limit; runtime checks three times the limit free before capture. These checks do not reserve host pool capacity or prune retained history. Follow the [capacity preparation guide](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/backup/configure.md#size-each-client-and-review-later-changes) before using real values.

For later deployments, a root-default change affects clients inheriting it; removing an override restores inheritance. Enable every affected guest and complete its own Configure backup step. A disabled member’s prior coverage cannot satisfy a changed expectation. Capacity edits preserve namespace, token and encryption-key identities and do not authorize cleanup or replay. The canonical site continues to inherit all root limits.

The default backup ID remains `guest-<VMID>`. Set a guest's `backup.backup_id` only to deliberately select its stable recovery identity, then retain that value on later deployments. The new source location does not authorize changing an existing backup identity. Interface and staging overrides must name declarations on that same guest. A missing name is an error, not permission to choose another interface or volume.

## Operational job example

This is the complete **site-root backup fragment** from the [canonical operational site](../site.backup.example.yaml). It still needs that site’s endpoint, management secret reference, public-key fixture, network policy and enrolled guest staging volume. The public fixture is synthetic and its private key was discarded; replace it with the public key from your verified recovery pair before deployment. The documentation checks compare this excerpt with the maintained source.

```yaml
backup:
  management:
    credential: pbs-management
    datastore_path: /mnt/backup/recovery
  recovery_public_key:
    source: examples/backup/master-public.pem.fixture
  defaults:
    staging_volume: backup-stage
    interface: primary
  job:
    name: example-recovery
    destination:
      endpoint:
        external: pbs
      datastore: recovery
      namespace: guests
      fingerprint: ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab:ab
    schedule:
      calendar: '02:00'
      jitter_seconds: 300
    capture:
      pause: []
      database_lock: []
      influx_tokens: {}
    limits:
      max_bytes: 33554432
      max_files: 10000
      timeout_seconds: 300
```

The [credential-placement matrix](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/backup/access.md#what-goes-where) identifies the setup/enrollment consumers. Neither the management token nor the recovery private key is an authored per-client payload input.

The guest's own `backup:` marker is the only client enrollment in this example. Existing source may retain the explicit `backup.job.clients` form only when it has no `backup.defaults` and all guest enrollment markers are bare, null or empty. Do not mix that form with guest overrides. Comparing source forms must preserve effective membership, backup IDs and limits; it does not authorize replacing existing keys or recovery history.

Deployment installs worker inputs and a schedule; it does not execute a backup. The [coordinated capture and failure contract](https://github.com/theaussiepom/homelab/blob/42ebd9dd64eb7d08163a2e7227e34dd35d6a11d6/docs/reference/backup.md#coordinated-execution-and-failure-behavior) owns pause/resume, encrypted upload/readback, cleanup and failure boundaries. Preserve failed evidence and remaining holds; source checks and successful readback do not establish a restored service.

## Invalid cases

These source checks start from the complete example or the volume fragment above. Root-level selection errors have no more specific field path in their diagnostic; do not infer one.

| Invalid input | Diagnostic | Supported correction |
| --- | --- | --- |
| Root `backup: true` or `backup: false` | `component.fields` | Use a bare, null or empty root selection for shared defaults and enroll each guest with its own marker; omit the root field when no backup feature is selected. Removing an existing operational job still requires the separate retirement procedure. |
| Root `backup: {profile: missing}` | `component.backup-profile-selection` | Select a registered backup profile, or omit `profile` when the library has exactly one. |
| `backup: true` on the fragment’s `application` volume | `component.backup-presence` at `guests.resolver.volumes.application` | Use bare `backup:` or an empty object to include the volume. |
| Add `backup:` to the operational job’s staging volume | `component.backup-staging-volume` | Keep staging dedicated, unprotected by native volume backup and unbound by apps. |
| `backup.defaults.interface: missing` in the complete example | `component.backup-interface` | Name an existing static-address interface on each enrolled guest, or override that guest's binding. |
| `backup.defaults.staging_volume: missing` in the complete example | `component.backup-staging-volume` | Name a declared dedicated staging volume on each enrolled guest, or override that guest's binding. |
| Root defaults without an operational job | `component.backup-job-required` | Use only preparation markers until the complete job is ready; operational bindings are not ignored. |
| Both root defaults and `backup.job.clients` | `component.backup-client-form` | Use guest enrollment and defaults, or retain the separate explicit-client form without defaults or guest overrides. |

Correct the source and rerun the offline check. These refusals do not inspect real credentials, mount contents or PBS access.

## Later site integration and actual qualification

The operator prepares the PBS server, persistent datastore and management credential before CD, following the framework guide. CD checks that datastore and creates owned namespaces, scoped client accounts/tokens and encryption keys. Native Proxmox full-guest schedules and server verification, retention, garbage collection, notifications and offsite copies remain separate setup tasks documented in that guide. Guest tokens need permission to upload and read back their own namespace’s archives, not to administer the datastore or prune history.

Before declaring protection, verify a real scheduled cycle on the intended network, native database contents, related application and database manifests, full archive readback and an isolated service restore. Keep encryption keys independently recoverable. Offsite recovery needs a complete consistent datastore and its keys; copying namespace folders alone is insufficient.

New profiles follow [Contributing](contributing.md) and classify every storage role using the [profile template](templates/application-profile.md). Extend a native capture implementation in its owning framework adapter when needed; reusable profiles cannot supply arbitrary commands. Test component failures directly, mock collaborators in app and guest unit tests, and retain focused integration tests using the real compiler and generated packets.

Product references: [PBS client usage](https://pbs.proxmox.com/docs/backup-client.html) and [official client repository](https://pbs.proxmox.com/docs/installation.html#proxmox-backup-client-only-repository).
