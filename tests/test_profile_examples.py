"""Real canonical profile compositions, not target installation acceptance."""
import copy
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
FRAMEWORK = Path(os.environ.get('HOMELAB_FRAMEWORK', ROOT.parent / 'homelab')).resolve()
sys.path[:0] = [str(FRAMEWORK / 'blueprints')]
import compile as compiler
import component_sources
import component_lower
from component_errors import ComponentError
from test_documentation_navigation_helpers import table_cells
sys.path[:0] = [str(ROOT / 'tests'), str(ROOT)]
from profile_example_cases import PROFILE_EXAMPLES, CREATION_EXAMPLES


def no_native(*args, **kwargs):
    raise AssertionError('Profile example tests cannot execute a process or contact a target')


def compile_examples():
    paths = {path for path, _ in [*PROFILE_EXAMPLES.values(), *CREATION_EXAMPLES.values()]}
    paths.add('examples/catalogue/pihole-forward-auth.yaml')
    results = {}
    with patch('subprocess.run', side_effect=no_native), \
         patch('subprocess.check_output', side_effect=no_native), \
         patch('socket.create_connection', side_effect=no_native):
        for path in sorted(paths):
            plan = compiler.resolve_plan(ROOT, ROOT / path, [])
            packets = compiler.lower_plan(plan)
            results[path] = (plan, packets)
    return results


class ProfileExampleIntegrations(unittest.TestCase):
    def test_pihole_authentication_example_retains_proxy_and_backend_restrictions(self):
        import render
        from component_traffic import Flow, permits
        path = 'examples/catalogue/pihole-forward-auth.yaml'
        plan, _ = self.examples[path]
        config = component_lower.runtime_config(plan, 'administration')
        services = {k: v for project in render.compositions(config).values()
                    for k, v in project['services'].items()}
        env = services['filtering']['environment']
        self.assertEqual(env['FTLCONF_webserver_api_password'], '')
        self.assertEqual(env['FTLCONF_webserver_port'], '198.18.20.81:80')
        registration = plan.resolved['apps']['identity']['settings']['forward_blueprints']['filtering']
        self.assertEqual(registration['origin'], 'https://dns.example.invalid')
        self.assertEqual(registration['admission_group'], 'Database operators')
        rules = component_lower.provider_config(plan, 'administration')['guest']['rules']
        self.assertTrue(permits(rules, 'in', Flow('198.18.20.200', '198.18.20.81', 'tcp', 80), 'net0'))
        self.assertFalse(permits(rules, 'in', Flow('198.18.20.99', '198.18.20.81', 'tcp', 80), 'net0'))
        ingress_rules = component_lower.provider_config(plan, 'ingress')['guest']['rules']
        self.assertTrue(permits(ingress_rules, 'in', Flow('198.18.20.99', '198.18.20.200', 'tcp', 443), 'net0'))
        self.assertFalse(permits(ingress_rules, 'in', Flow('198.18.20.98', '198.18.20.200', 'tcp', 443), 'net0'))
        for key in ('forward_auth', 'origin'):
            self.invalid_source(path, lambda value, key=key: value['apps']['filtering'].pop(key),
                                ComponentError, 'component.authentication')
        self.invalid_source(path, lambda value: value['exposures']['filtering'].update(middlewares=[]),
                            ComponentError, 'component.authentication')

    def test_retained_monitoring_profile_and_identity_share_saml_trust(self):
        import hashlib
        import ssl
        path, instance = PROFILE_EXAMPLES['zabbix']
        plan, _ = self.examples[path]
        app = plan.resolved['apps'][instance]
        registration = plan.site['policies']['authentication'][app['authentication']]['registration']
        identity = plan.resolved['apps']['identity']['settings']['saml_blueprints'][registration['slug']]
        self.assertEqual(identity['attributes']['audience'], app['origin_url'] + '/')
        self.assertEqual(identity['admission_group'], registration['admission_group'])
        certificate = ssl.PEM_cert_to_DER_cert(app['authentication_resolved']['idp_signing_certificate'])
        self.assertEqual(identity['certificate_sha256'], hashlib.sha256(certificate).hexdigest())
        import render
        config = component_lower.runtime_config(plan, 'identity')
        owner = config['applications']['identity']
        services = render.compositions(config)[owner['identity']['runtime_id']]['services']
        filename = 'homelab-saml-' + registration['slug'] + '.yaml'
        self.assertIn(filename, owner['runtime_files']['files'])
        for role in ('server', 'worker'):
            volumes = services[owner['identity']['services'][role]]['volumes']
            selected = [mount for mount in volumes if filename in str(mount)]
            expected = {'type': 'bind', 'source': owner['identity']['runtime_directory'] + '/' + filename,
                        'target': '/blueprints/custom/' + filename, 'read_only': True, 'bind': {'create_host_path': False}}
            self.assertEqual(selected, [expected] if role == 'worker' else [])


    def test_retained_editor_compiles_one_oidc_registration_on_its_identity_guest(self):
        path, instance = PROFILE_EXAMPLES['node_red-bound']
        plan, _ = self.examples[path]
        client = plan.resolved['apps'][instance]
        policy = plan.site['policies']['authentication'][client['authentication']]
        provider = plan.site['identity_providers'][policy['provider']]
        owner = plan.resolved['exposures'][provider['origin']['exposure']]['target']['app']
        settings = plan.resolved['apps'][owner]['settings']
        spec = settings['oidc_blueprints'][policy['registration']['slug']]
        self.assertEqual(spec['client_id'], client['authentication_resolved']['client_id'])
        self.assertEqual(spec['admission_group'], policy['registration']['admission_group'])
        self.assertEqual(spec['callback'], client['origin_url'] + '/auth/strategy/callback/')
        self.assertEqual(spec['additional_callbacks'],
                         ['https://flow-alias.example.invalid/auth/strategy/callback/'])
        self.assertTrue(spec['retained'])
        self.assertNotIn('model: authentik_core.group', spec['blueprint'])

    def test_database_gateway_uses_the_declared_identity_hostname(self):
        import render
        for path in ('examples/catalogue/database-guis.yaml','examples/catalogue/new-database-guis.yaml'):
            plan,_=self.examples[path]
            for name in ('cloud','administration'):
                app=plan.resolved['apps'][name]
                target=app['resolved_connections']['public']
                self.assertEqual(target['hostname'],plan.site['domains']['identity'])
                config=component_lower.runtime_config(plan,app['guest'])
                services={key:value for project in render.compositions(config).values()
                          for key,value in project['services'].items()}
                gateway=services[app['identity']['services']['auth_gateway']]
                server=services[app['identity']['services']['cloudbeaver']]
                self.assertEqual(gateway['extra_hosts'],{target['hostname']:target['target']['address']})
                self.assertNotIn('extra_hosts',server)
                self.assertTrue(gateway['read_only'])
                self.assertEqual(gateway['user'],'65532:65532')
                self.assertNotIn('ports',server)

    def test_database_gateway_refuses_declared_hostnames_shadowing_its_backend(self):
        for path in ('examples/catalogue/database-guis.yaml','examples/catalogue/new-database-guis.yaml'):
            plan,_=self.examples[path]
            for name in ('cloud','administration'):
                owned=plan.resolved['apps'][name]['identity']['services']['cloudbeaver']
                for hostname in (owned,owned.upper()):
                    def collide(value):
                        value.setdefault('host_aliases',{})['backend_collision']={'hostname':hostname}
                        value['connections'][name+'_public']['hostname']={'alias':'backend_collision'}
                    with self.subTest(path=path,app=name,hostname=hostname):
                        self.invalid_source(path,collide,ValueError,
                                            'Do not shadow the owned Community service name')

    def test_edge_example_resolves_fallback_certificate_without_new_dns_or_routes(self):
        path='examples/catalogue/edge-management.yaml'
        plan,packets=self.examples[path]
        app=plan.resolved['apps']['edge']
        self.assertEqual(app['properties']['acme']['fallback_wildcard_domain'],'edge-zone')
        self.assertEqual(app['settings']['acme']['fallback_wildcard_domain'],'example.invalid')
        packet=json.loads(packets['edge']['files']['component-runtime.json'])
        self.assertEqual(packet['applications']['edge']['settings']['acme']['fallback_wildcard_domain'],
                         'example.invalid')
        self.assertEqual({host for route in plan.resolved['routes']['edge'].values()
                          for host in route['hosts']},{'manager.example.invalid'})
        self.assertFalse(any('example.invalid' in records for records in plan.resolved['dns_records'].values()))
        self.invalid_source(path,lambda value:value['domains'].pop('edge-zone'),
                            ComponentError,'component.reference')

    def test_manager_provider_ca_is_explicit_and_preserves_native_oidc_and_image(self):
        path='examples/catalogue/edge-management.yaml'
        plan,packets=self.examples[path]
        cfg=json.loads(packets['manager']['files']['site.json'])
        app=plan.resolved['apps']['manager']
        self.assertEqual(app['settings']['proxmox_ca_source'],cfg['paths']['ca_file'])
        self.assertEqual(set(app['runtime_files']['files']),{
            'pegaprox-db-key','pegaprox-oidc.json','pegaprox-oidc-applied.json',
            'pegaprox-proxmox-ca.pem','pegaprox-trust.py'})
        service=json.loads(packets['manager']['files']['compose-manager.yml'])['services']['manager_pegaprox']
        self.assertEqual(service['entrypoint'],['python3','/run/homelab/pegaprox-trust.py'])
        image=json.loads((ROOT/'images.json').read_text())['pegaprox']
        tag=':'+image['tag'] if image['tag'] else ''
        self.assertEqual(service['image'],image['repository']+tag+'@'+image['digest'])
        self.assertTrue(service['read_only'])
        self.assertTrue(app['authentication_resolved']['settings']['oidc_enabled'])
        reference=(ROOT/'docs/reference/apps/pegaprox.md').read_text()
        self.assertIn('trust_proxmox_ca',reference)
        self.assertIn('#pegaprox-provider-trust',reference)
        self.invalid_source(path,
            lambda value:value['apps']['manager']['properties'].update(trust_proxmox_ca='true'),
            ComponentError,'component.properties')
        self.invalid_source(path,lambda value:value['connections'].pop('manager_provider'),
            ComponentError,'component.reference')

    def test_scrypted_real_packet_binds_the_exact_provider_and_application_recording_root(self):
        import component_guest
        _,packets=self.examples['examples/catalogue/scrypted.yaml']
        packet=packets['cameras'];cfg=json.loads(packet['files']['site.json'])
        inputs=Path(cfg['deployment']['input_directory']).parents[1]
        component_guest.packet(packet,inputs)
        mount=cfg['guest']['recording_mount']
        self.assertEqual(mount['slot'],1)
        self.assertEqual(cfg['paths']['host_nfs_key'],'/run/example/nfs-key')
        self.assertEqual(cfg['paths']['host_nfs_known_hosts'],'/run/example/nfs-known-hosts')
        self.assertEqual(mount['source'],'/mnt/example-nas/camera-recordings')
        for mutate in (lambda c:c['guest'].pop('recording_mount'),
                       lambda c:c['guest']['recording_mount'].update(path='/srv/foreign'),
                       lambda c:c['guest']['recording_mount'].update(filesystem_source='other.example.invalid:/recordings')):
            broken=copy.deepcopy(packet);changed=json.loads(broken['files']['site.json']);mutate(changed)
            broken['files']['site.json']=json.dumps(changed)
            with self.subTest(mutate=mutate),self.assertRaises(ValueError):component_guest.packet(broken,inputs)

    def test_nfs_guest_provisioning_does_not_require_a_selected_application(self):
        import component_guest
        selected=copy.deepcopy(component_sources.site(ROOT/'examples/catalogue/scrypted.yaml')[0])
        selected['apps']={}
        with tempfile.TemporaryDirectory()as tmp:
            path=Path(tmp).resolve()/'empty-nfs-guest.json';path.write_text(json.dumps(selected))
            with patch('subprocess.run',side_effect=no_native),patch('subprocess.check_output',side_effect=no_native),patch('socket.create_connection',side_effect=no_native):
                plan=compiler.resolve_plan(ROOT,path,[])
                packet=compiler.lower_plan(plan)['cameras']
                cfg=json.loads(packet['files']['site.json'])
                component_guest.packet(packet,Path(cfg['deployment']['input_directory']).parents[1])
        self.assertEqual(cfg['deployment']['applications'],{})
        self.assertEqual(cfg['guest']['recording_mount']['source'],'/mnt/example-nas/camera-recordings')
        self.assertEqual(cfg['paths']['host_nfs_key'],'/run/example/nfs-key')

    def test_renovate_has_one_explicit_postgresql_owner_and_no_ingress_dependency(self):
        plan, packets = self.examples['examples/catalogue/renovate.yaml']
        self.assertEqual(plan.resolved['guest_dependencies']['renovate'], ['postgresql'])
        self.assertEqual(plan.resolved['app_dependencies']['renovate'], ['postgresql'])
        self.assertEqual(set(plan.resolved['apps']), {'renovate','postgresql'})
        worker, database = (plan.resolved['apps'][name] for name in ('renovate','postgresql'))
        self.assertEqual(database['secret_bindings']['application_database_password'], worker['secret_bindings']['database_password'])
        self.assertEqual(database['settings']['client_access'][-1], {
            'source_address':'198.18.20.18','database':'renovate','user':'renovate','method':'scram-sha-256'})
        service = json.loads(packets['renovate']['files']['compose-renovate.yml'])['services']['renovate']
        self.assertNotIn('ports', service)
        self.assertTrue(service['read_only'])
        self.assertNotIn('MEND_RNV_ACCEPT_TOS', service['environment'])
        self.assertNotIn('PGPASSWORD', service['environment'])
        self.assertEqual(service['environment']['PGHOST'], '198.18.20.10')
        self.invalid_source('examples/catalogue/renovate.yaml',
            lambda value: value['apps']['postgresql']['properties'].pop('application_database'),
            ComponentError, 'component.database-binding')
        self.invalid_source('examples/catalogue/renovate.yaml',
            lambda value: value['apps']['renovate']['properties'].update(repositories=['example/*']),
            ComponentError, 'component.renovate-repositories')

    def test_radio_portal_is_adopted_by_identity(self):
        path, instance = PROFILE_EXAMPLES['zigbee2mqtt']
        plan, _ = self.examples[path]
        source = plan.site['apps'][instance]['forward_auth']
        spec = plan.resolved['apps']['identity']['settings']['forward_blueprints'][source['slug']]
        self.assertEqual(spec['origin'], plan.resolved['apps'][instance]['origin_url'])
        self.assertEqual(spec['app_name'], source['retained_application']['name'])
        self.assertEqual(spec['admission_group'], source['admission_group'])
        self.assertIn('policy_engine_mode: any', spec['blueprint'])
        self.assertIn("meta_launch_url: ''", spec['blueprint'])
        secondary = plan.resolved['apps']['identity']['settings']['forward_blueprints']['radio-secondary']
        self.assertEqual(secondary['retained_application']['launch_url'],
                         'https://secondary.radio.example.invalid/dashboard')
        self.assertEqual(secondary['admission_group'], 'Radio operators')
        archived = plan.resolved['apps']['identity']['settings']['forward_blueprints']['radio-archive']
        self.assertIsNone(archived['admission_group'])
        self.assertIn('Example existing claims', archived['blueprint'])
        self.assertNotIn('authentik_policies.policybinding', archived['blueprint'])
        retired = plan.resolved['apps']['identity']['settings']['forward_blueprints']['radio-retired']
        self.assertEqual(retired['retire'], {
            'application_id': '00000000-0000-0000-0000-000000000042',
            'provider_id': 42,
        })
        self.assertEqual(retired['blueprint'].count('state: absent'), 2)
        self.assertIn('confirmed_retirement', retired['blueprint'])
        self.assertEqual(set(plan.site['exposures']) & {'radio-secondary', 'radio-archive', 'radio-retired'}, set())

    def test_radio_watchdog_compiles_only_the_selected_environment_setting(self):
        path = 'examples/catalogue/messaging-radio.yaml'
        selected, packets = self.examples[path]
        self.assertEqual(selected.resolved['apps']['radio']['properties']['watchdog'], 'default')
        current = json.loads(packets['radio']['files']['compose-radio.yml'])
        self.assertEqual(current['services']['radio_zigbee2mqtt']['environment'].pop('Z2M_WATCHDOG'), 'default')
        source, _ = component_sources.site(ROOT / path)
        self.assertEqual(source['apps']['radio']['properties'].pop('watchdog'), 'default')
        with tempfile.TemporaryDirectory() as tmp:
            omitted = Path(tmp).resolve() / 'site.json'
            omitted.write_text(json.dumps(source))
            with patch('subprocess.run', side_effect=no_native), \
                 patch('subprocess.check_output', side_effect=no_native), \
                 patch('socket.create_connection', side_effect=no_native):
                baseline = compiler.lower_plan(compiler.resolve_plan(ROOT, omitted, []))
        self.assertEqual(current, json.loads(baseline['radio']['files']['compose-radio.yml']))
        for guest in packets:
            if guest != 'radio':
                self.assertEqual(packets[guest], baseline[guest])

    @classmethod
    def setUpClass(cls):
        cls.examples = compile_examples()

    def test_ha_dual_web_preserves_the_entire_service_provider_and_core_probe(self):
        import render
        import component_checks
        selected, _ = self.examples['examples/catalogue/existing-automation-dual-web.yaml']
        source, _ = component_sources.site(ROOT/'examples/catalogue/existing-automation-dual-web.yaml')
        source['apps']['homeassistant']['profile'] = 'homeassistant-bound'
        source['apps']['homeassistant']['interfaces'].pop('transition_web_interface')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp).resolve()/'site.json'; path.write_text(json.dumps(source))
            with patch('subprocess.run', side_effect=no_native), \
                 patch('subprocess.check_output', side_effect=no_native), \
                 patch('socket.create_connection', side_effect=no_native):
                original = compiler.resolve_plan(ROOT, path, [])
                compiler.lower_plan(original)
        for guest in selected.resolved['guests']:
            self.assertEqual(component_lower.provider_config(selected, guest),
                             component_lower.provider_config(original, guest))
            current = component_lower.runtime_config(selected, guest)
            previous = component_lower.runtime_config(original, guest)
            self.assertEqual(render.compositions(current), render.compositions(previous))
        old = component_lower.runtime_config(original, 'homeassistant')['applications']['homeassistant']
        new = component_lower.runtime_config(selected, 'homeassistant')['applications']['homeassistant']
        self.assertEqual(component_checks._homeassistant(new, None)[0],
                         component_checks._homeassistant(old, None)[0])
        self.assertEqual(selected.resolved['endpoints']['app/homeassistant/web_endpoint'],
                         original.resolved['endpoints']['app/homeassistant/web_endpoint'])
        self.assertEqual(selected.resolved['endpoints']['app/homeassistant/transition_web_endpoint']['address'],
                         '198.18.40.20')

    def test_ha_dual_web_requires_the_transition_role_and_prepared_retained_installation(self):
        self.invalid_source('examples/catalogue/existing-automation-dual-web.yaml',
            lambda value: value['apps']['homeassistant']['interfaces'].pop('transition_web_interface'),
            ComponentError, 'component.invalid')
        self.invalid_source('examples/catalogue/existing-automation-dual-web.yaml',
            lambda value: value['apps']['homeassistant'].update(lifecycle='fresh'),
            ComponentError, 'component.health-lifecycle')

    def test_split_pihole_preserves_dns_and_the_complete_existing_service(self):
        import render
        plan, _ = self.examples['examples/catalogue/local-dns-web/site.yaml']
        source, _ = component_sources.site(ROOT / 'examples/catalogue/local-dns-web/site.yaml')
        source['apps']['filtering']['profile'] = 'pihole'
        source['apps']['filtering']['interfaces'].pop('web_interface')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp).resolve() / 'site.json'
            path.write_text(json.dumps(source))
            original = compiler.resolve_plan(ROOT, path, [])
        for name in ('dns_udp_endpoint', 'dns_tcp_endpoint'):
            self.assertEqual(plan.resolved['endpoints']['app/filtering/' + name],
                             original.resolved['endpoints']['app/filtering/' + name])
        self.assertEqual(plan.resolved['endpoints']['app/filtering/web_endpoint']['address'],
                         '198.18.30.10')
        self.assertEqual(component_lower.provider_config(plan, 'resolver'),
                         component_lower.provider_config(original, 'resolver'))
        current_runtime = component_lower.runtime_config(plan, 'resolver')
        original_runtime = component_lower.runtime_config(original, 'resolver')
        current = render.compositions(current_runtime)
        previous = render.compositions(original_runtime)
        service = current['example-dns']['services']['filtering']
        self.assertEqual(service['environment'].pop('FTLCONF_webserver_port'), '198.18.30.10:80')
        self.assertEqual(current, previous)
        self.assertEqual(plan.resolved['apps']['filtering']['resolved_connections'],
                         original.resolved['apps']['filtering']['resolved_connections'])

    def test_split_pihole_requires_its_explicit_web_role(self):
        self.invalid_source('examples/catalogue/local-dns-web/site.yaml',
            lambda value: value['apps']['filtering']['interfaces'].pop('web_interface'),
            ComponentError, 'component.invalid')

    def test_music_https_probe_uses_the_declared_stream_source_and_keeps_its_assertions(self):
        import component_checks
        old, _ = self.examples['examples/catalogue/music-split.yaml']
        source, _ = component_sources.site(ROOT / 'examples/catalogue/music-split.yaml')
        source['connections']['music_public']['source_interface'] = 'stream_interface'
        source['policies']['network']['connect_music_public_incoming']['rules'][0]['source'] = '198.18.100.40/32'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp).resolve() / 'site.json'
            path.write_text(json.dumps(source))
            with patch('subprocess.run', side_effect=no_native), \
                 patch('subprocess.check_output', side_effect=no_native), \
                 patch('socket.create_connection', side_effect=no_native):
                selected = compiler.resolve_plan(ROOT, path, [])
                compiler.lower_plan(selected)
        def checks(plan):
            app = component_lower.runtime_config(plan, 'media')['applications']['music']
            return component_checks._music_assistant(app, '/opt/homelab-app/compose.yml')
        original = checks(old); actual = checks(selected)
        expected = copy.deepcopy(original)
        argv = expected[1]['argv']; argv[argv.index('--interface') + 1] = '198.18.100.40'
        self.assertEqual(actual, expected)

    def test_split_music_allows_only_selected_players_to_its_stream_socket(self):
        """Check the actual compiled policy for its intended and denied flows."""
        from component_traffic import Flow, permits
        plan, _ = self.examples['examples/catalogue/music-split.yaml']
        rules = plan.resolved['guests']['media']['rules']
        self.assertTrue(permits(rules, 'in', Flow(
            '198.18.100.50', '198.18.100.40', 'tcp', 8097), 'net1'))
        for source, target, protocol, port, interface in (
                ('198.18.20.50', '198.18.100.40', 'tcp', 8097, 'net1'),
                ('198.18.100.50', '198.18.20.40', 'tcp', 8097, 'net0'),
                ('198.18.100.50', '198.18.100.40', 'udp', 8097, 'net1'),
                ('198.18.100.50', '198.18.100.40', 'tcp', 8095, 'net1')):
            with self.subTest(source=source, target=target, protocol=protocol, port=port):
                self.assertFalse(permits(rules, 'in', Flow(source, target, protocol, port), interface))

    def test_every_real_profile_and_variant_has_a_complete_resolved_and_lowered_usage(self):
        library, _ = component_sources.library(ROOT)
        self.assertEqual(set(PROFILE_EXAMPLES), set(library['app_profiles']))
        for profile, (path, instance) in PROFILE_EXAMPLES.items():
            with self.subTest(profile=profile):
                plan, packets = self.examples[path]
                self.assertEqual(plan.resolved['apps'][instance]['profile'], profile)
                self.assertEqual(set(packets), set(plan.resolved['guests']))
                for guest, packet in packets.items():
                    physical = guest in plan.site.get('hosts', {})
                    self.assertEqual(packet['schema'], 'homelab-component-host-deployment-v1'
                                     if physical else 'homelab-component-guest-deployment-v1')
                    self.assertEqual(packet['guest'], guest)
                    cfg = json.loads(packet['files']['site.json'])
                    self.assertTrue(cfg['deployment']['phases'])
                    self.assertIn('component-runtime.json', packet['files'])

    def test_profile_selection_fragments_match_the_linked_single_source_authority(self):
        index = (ROOT / 'examples/catalogue/README.md').read_text()
        tables = [block for block in index.split('\n\n')
                  if block.startswith('| Profile | Complete source | App instance |\n')]
        self.assertEqual(len(tables), 1)
        rows = tables[0].splitlines()[2:]
        self.assertEqual(len(rows), len(PROFILE_EXAMPLES))
        for profile, (path, instance) in PROFILE_EXAMPLES.items():
            with self.subTest(profile=profile):
                page = (ROOT / 'docs/reference/apps' / (profile + '.md')).read_text()
                self.assertIn('(../../../' + path + ')', page)
                self.assertIn('`' + instance + '`', page)
                selected = [table_cells(row) for row in rows if row.startswith('| [' + profile + '](')]
                self.assertEqual(len(selected), 1)
                self.assertEqual(len(selected[0]), 3)
                relative = os.path.relpath(ROOT / path, ROOT / 'examples/catalogue')
                self.assertIn('(' + relative + ')', selected[0][1])
                self.assertEqual(selected[0][2], '`' + instance + '`')
                found = re.findall(r'## Minimal usage\n.*?```yaml\n(.*?)```', page, re.S)
                self.assertEqual(len(found), 1)
                with tempfile.TemporaryDirectory() as tmp:
                    source = Path(tmp).resolve() / 'fragment.yaml'
                    source.write_text(found[0])
                    fragment = compiler.read(source)
                plan, _ = self.examples[path]
                app = plan.resolved['apps'][instance]
                self.assertEqual(fragment, {'apps': {instance: {
                    'profile': profile, 'host' if app['guest'] in plan.site.get('hosts', {}) else 'guest': app['guest'],
                    'lifecycle': app['lifecycle']}}})
                for heading in ('First installation', 'Later deployments', 'Invalid cases'):
                    self.assertIn('## ' + heading, page)

    def test_creation_examples_keep_the_policy_and_stable_identity_on_a_later_source_revision(self):
        for profile, (path, instance) in CREATION_EXAMPLES.items():
            with self.subTest(profile=profile):
                old, _ = self.examples[path]
                app = old.resolved['apps'][instance]
                self.assertEqual(app['lifecycle'], 'fresh')
                value, _ = component_sources.site(ROOT / path)
                value['apps'][instance]['display_name'] = 'A later descriptive label'
                with tempfile.TemporaryDirectory() as tmp:
                    source = Path(tmp).resolve() / 'site.json'
                    source.write_text(json.dumps(value))
                    with patch('subprocess.run', side_effect=no_native), \
                         patch('subprocess.check_output', side_effect=no_native), \
                         patch('socket.create_connection', side_effect=no_native):
                        later = compiler.resolve_plan(ROOT, source, [])
                        compiler.lower_plan(later)
                updated = later.resolved['apps'][instance]
                self.assertEqual(updated['lifecycle'], 'fresh')
                self.assertEqual(updated['identity'], app['identity'])
                before_runtime = component_lower.runtime_config(old, app['guest'])['applications'][instance]
                after_runtime = component_lower.runtime_config(later, app['guest'])['applications'][instance]
                self.assertEqual(after_runtime['storage_paths'], before_runtime['storage_paths'])
                self.assertEqual(later.resolved['app_dependencies'], old.resolved['app_dependencies'])
        # Actual ordinary owned-update admission is the framework's lifecycle
        # integration boundary, not simulated by changing a source policy here.

    def invalid_source(self, path, change, expected, message):
        value, _ = component_sources.site(ROOT / path)
        change(value)
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp).resolve() / 'site.json'
            source.write_text(json.dumps(value))
            with patch('subprocess.run', side_effect=no_native), \
                 patch('subprocess.check_output', side_effect=no_native), \
                 patch('socket.create_connection', side_effect=no_native), \
                 self.assertRaisesRegex(expected, message):
                compiler.lower_plan(compiler.resolve_plan(ROOT, source, []))

    def test_documented_current_packet_floors_refuse_without_native_effects(self):
        self.invalid_source('examples/catalogue/messaging-radio.yaml',
            lambda v: v['apps']['broker'].pop('secrets'), ComponentError, 'component.secret-required')
        self.invalid_source('examples/catalogue/music.yaml',
            lambda v: v['connections'].pop('music_public'), ComponentError, 'component.type')
        self.invalid_source('examples/catalogue/database-guis.yaml',
            lambda v: v['apps']['cloud']['properties']['connections']['postgresql-admin'].update(sslmode='require'),
            ComponentError, 'component.properties')
        def metadata_only(value):
            value['apps']['cloud']['properties']['connections'].pop('postgresql-admin')
            value['connections'].pop('postgres_administration')
            value['accounts'].pop('postgres_admin')
        self.invalid_source('examples/catalogue/database-guis.yaml', metadata_only,
            ValueError, 'Keep new owned administrator connections separate from retained metadata')

    def test_future_profile_authoring_paths_require_the_reusable_documentation_template(self):
        template = ROOT / 'docs/templates/application-profile.md'
        self.assertTrue(template.is_file())
        text = template.read_text()
        for topic in ('Purpose', 'Syntax and properties', 'Minimal and practical examples',
                      'First installation', 'Later deployments', 'Invalid cases and validation'):
            self.assertIn('## ' + topic, text)
        self.assertIn('docs/templates/application-profile.md', (ROOT / 'AGENTS.md').read_text())
        self.assertIn('(templates/application-profile.md)', (ROOT / 'docs/contributing.md').read_text())
        self.assertIn('(../templates/application-profile.md)', (ROOT / 'docs/reference/README.md').read_text())


if __name__ == '__main__':
    unittest.main()
