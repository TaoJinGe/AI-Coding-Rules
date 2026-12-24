#!/usr/bin/env python3
"""Local verification for the AI Coding Rules v2.6.2 candidate; does not modify the checkout."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from assemble import assemble, blob_hash, choose, digest, read_checked

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = json.loads((ROOT / 'bootstrap/manifest.json').read_text(encoding='utf-8'))


def head_commit():
    result = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError('bootstrap tests require a Git checkout')
    return result.stdout.strip()


SOURCE = head_commit()
AUTH_KEYS = ('git_commit_auth', 'git_push_auth', 'release_auth', 'release_policy')


def expected_closure(selected, omitted=()):
    """Independent closure calculation for exact module-set assertions."""
    order = MANIFEST['order']
    known = set(order)
    selected, omitted = set(selected), set(omitted)
    if (selected | omitted) - known:
        raise ValueError('unknown module')
    if (set(MANIFEST['required']) | selected) & omitted:
        raise ValueError('cannot omit required or explicitly selected module')
    chosen = set(MANIFEST['required']) | selected
    while True:
        changed = False
        for item in list(chosen):
            for default in MANIFEST['defaults'].get(item, []):
                if default not in omitted and default not in chosen:
                    chosen.add(default)
                    changed = True
        dependencies = {dep for item in chosen for dep in MANIFEST['dependencies'].get(item, [])}
        if dependencies & omitted:
            raise ValueError('omitted dependency')
        if not dependencies <= chosen:
            chosen |= dependencies
            changed = True
        if not changed:
            return [item for item in order if item in chosen]


class AssemblyTests(unittest.TestCase):
    def test_distribution_integrity(self):
        self.assertEqual(len(MANIFEST['order']), 36)
        self.assertEqual(len(set(MANIFEST['order'])), 36)
        self.assertEqual(set(MANIFEST['locales']), {'zh-CN', 'zh-TW', 'en', 'es', 'ja'})
        self.assertIn('bootstrap/*.py linguist-detectable=false',
                      (ROOT / '.gitattributes').read_text(encoding='utf-8').splitlines())
        for locale, spec in MANIFEST['locales'].items():
            with self.subTest(locale=locale):
                self.assertEqual(set(spec['blobs']), {'RULES.md', 'AGENTS.md'} | {x + '.md' for x in MANIFEST['order']})
                self.assertEqual(set(spec.get('scopes', {})),
                                 {'seo', 'new_tab', 'readme', 'installer', 'updater', 'product', 'platform'})
                self.assertTrue(set(AUTH_KEYS) <= set(spec['rows']))
                self.assertTrue({'unauthorized', 'one_time', 'standing', 'standing_auth', 'manual', 'linked'} <= set(spec['values']))
                self.assertIn('{details}', spec['values']['standing_auth'])
                products = {x for x in MANIFEST['order'] if x.startswith('products/')}
                platforms = {x for x in MANIFEST['order'] if x.startswith('platforms/')}
                self.assertEqual(set(spec['product_labels']), products)
                self.assertEqual(set(spec['platform_labels']), platforms)
                self.assertTrue(spec['list_separator'])
                self.assertTrue(set(spec['messages']) == set(MANIFEST['locales']['en']['messages']))
                for mapping in (spec['product_labels'], spec['platform_labels']):
                    for module_id, label in mapping.items():
                        title = (ROOT / 'languages' / locale / (module_id + '.md')).read_text(
                            encoding='utf-8').splitlines()[0]
                        self.assertEqual(title, '## ' + label)
                for path, blob in spec['blobs'].items():
                    read_checked(ROOT, 'languages/' + locale + '/' + path, blob)

    def test_profiles(self):
        cases = [
            [],
            ['platforms/linux'],
            ['platforms/windows', 'platforms/macos'],
            ['features/updater'],
            ['products/desktop', 'platforms/windows'],
            ['products/desktop', 'platforms/macos'],
            ['products/mobile', 'platforms/android'],
            ['products/mobile', 'platforms/ios'],
            ['products/website', 'features/seo'],
            ['products/mcp'],
            ['products/skill'],
            ['products/website', 'products/desktop', 'platforms/windows', 'platforms/macos'],
            ['features/build', 'features/security', 'platforms/linux'],
            ['features/seo'],
        ]
        for locale in MANIFEST['locales']:
            for selection in cases:
                with self.subTest(locale=locale, selection=selection):
                    expected = expected_closure(selection)
                    out, report = assemble(ROOT, MANIFEST, locale, SOURCE, selection, [], {})
                    reversed_out, reversed_report = assemble(
                        ROOT, MANIFEST, locale, SOURCE, list(reversed(selection)), [], {})
                    self.assertEqual(out, reversed_out)
                    self.assertEqual(report['modules'], expected)
                    self.assertEqual(reversed_report['modules'], expected)
                    self.assertEqual(digest(out), report['output_sha256'])
                    self.assertEqual(report['modules'], [x for x in MANIFEST['order'] if x in report['modules']])
                    for item in report['modules']:
                        raw = read_checked(ROOT, 'languages/' + locale + '/' + item + '.md', MANIFEST['locales'][locale]['blobs'][item + '.md'])
                        self.assertIn(raw, out)
                    self.assertIn(b'### 13.2', out)
                    self.assertIn('🔧'.encode(), out)
                    self.assertIn('💡'.encode(), out)
                    self.assertIn('⚡'.encode(), out)

    def test_every_product_default_closure(self):
        products = [item for item in MANIFEST['order'] if item.startswith('products/')]
        self.assertEqual(len(products), 15)
        for product in products:
            with self.subTest(product=product):
                _, report = assemble(ROOT, MANIFEST, 'zh-CN', SOURCE, [product], [], {})
                self.assertEqual(report['modules'], expected_closure([product]))

    def test_unselected_module_bytes_excluded(self):
        for locale in MANIFEST['locales']:
            with self.subTest(locale=locale):
                out, report = assemble(ROOT, MANIFEST, locale, SOURCE, ['products/mcp'], [], {})
                for item in MANIFEST['order']:
                    raw = read_checked(
                        ROOT, 'languages/' + locale + '/' + item + '.md',
                        MANIFEST['locales'][locale]['blobs'][item + '.md'])
                    if item in report['modules']:
                        self.assertIn(raw, out)
                    else:
                        self.assertNotIn(raw, out)

    def test_exclusions_and_invalid_inputs(self):
        selected = ['products/desktop', 'platforms/windows']
        chosen = choose(MANIFEST, selected, ['features/updater', 'features/installer'])
        self.assertNotIn('features/updater', chosen)
        self.assertNotIn('features/installer', chosen)
        for picks, omit in [(['unknown'], []), (selected, ['features/readme']), (selected, ['features/installer']), (['products/website'], ['products/website'])]:
            with self.subTest(picks=picks, omit=omit):
                with self.assertRaises(ValueError):
                    choose(MANIFEST, picks, omit)
        for locale in MANIFEST['locales']:
            with self.assertRaises(ValueError):
                assemble(ROOT, MANIFEST, locale, SOURCE, selected, [], {'updater': 'disabled'})
            with self.assertRaises(ValueError):
                assemble(ROOT, MANIFEST, locale, SOURCE, [], [], {'commit': 'enabled'})
            with self.assertRaises(ValueError):
                assemble(ROOT, MANIFEST, locale, SOURCE, [], [], {'ci': 'cloud_first'})
            with self.assertRaises(ValueError):
                assemble(ROOT, MANIFEST, locale, SOURCE, [], [], {'readme': 'partial'})
            with self.assertRaises(ValueError):
                assemble(ROOT, MANIFEST, locale, SOURCE, [], [],
                         {'readme': 'enabled', 'areas': {'readme': 'only one language'}})
            with self.assertRaises(ValueError):
                assemble(ROOT, MANIFEST, locale, SOURCE, [], [],
                         {'readme': 'partial', 'areas': {'readme': 'bad|area'}})
            with self.assertRaises(ValueError):
                assemble(ROOT, MANIFEST, locale, SOURCE, [], [], {'product': 'desktop'})
        with self.assertRaises(ValueError):
            assemble(ROOT, MANIFEST, 'zh-CN', 'bad', [], [], {})
        with self.assertRaises(ValueError):
            assemble(ROOT, MANIFEST, 'zh-CN', '0' * 40, [], [], {})
        with self.assertRaises(ValueError):
            assemble(ROOT, MANIFEST, 'unknown', SOURCE, [], [], {})

    def test_dependency_defaults_and_explicit_omission(self):
        out, report = assemble(ROOT, MANIFEST, 'zh-CN', SOURCE, ['features/seo'], [], {})
        for item in ('products/website', 'features/frontend', 'features/responsive',
                     'features/build', 'features/security', 'features/seo'):
            self.assertIn(item, report['modules'])
        out, report = assemble(ROOT, MANIFEST, 'zh-CN', SOURCE, ['features/seo'],
                               ['features/frontend'], {})
        self.assertNotIn('features/frontend', report['modules'])
        self.assertIn('products/website', report['modules'])
        with self.assertRaises(ValueError):
            assemble(ROOT, MANIFEST, 'zh-CN', SOURCE, ['features/seo'],
                     ['products/website'], {})

    def test_property_defaults_and_scope(self):
        for locale in MANIFEST['locales']:
            with self.subTest(locale=locale):
                rows = MANIFEST['locales'][locale]['rows']
                words = MANIFEST['locales'][locale]['values']
                scopes = MANIFEST['locales'][locale]['scopes']
                out, report = assemble(ROOT, MANIFEST, locale, SOURCE, ['products/mcp'], [], {})
                self.assertEqual(report['properties']['new_tab'], 'not_applicable')
                self.assertEqual(report['properties']['readme'], 'disabled')
                readme_row = next(line for line in out.decode('utf-8').splitlines()
                                  if line.startswith('| ' + rows['readme'] + ' | '))
                readme_fields = readme_row.split('|')
                self.assertEqual(readme_fields[2].strip(), words['disabled'])
                self.assertEqual(readme_fields[3].strip(), scopes['readme'])
                lines = out.decode('utf-8').splitlines()
                for key in ('seo', 'new_tab'):
                    row = next(line for line in lines if line.startswith('| ' + rows[key] + ' | '))
                    fields = row.split('|')
                    self.assertEqual(fields[2].strip(), words['not_applicable'])
                    self.assertEqual(fields[3].strip(), scopes[key])
                with self.assertRaises(ValueError):
                    assemble(ROOT, MANIFEST, locale, SOURCE, ['products/mcp'], [],
                             {'new_tab': 'enabled'})
                out, report = assemble(ROOT, MANIFEST, locale, SOURCE, ['products/website'], [],
                                       {'new_tab': 'enabled'})
                self.assertEqual(report['properties']['new_tab'], 'enabled')
                row = next(line for line in out.decode('utf-8').splitlines()
                           if line.startswith('| ' + rows['new_tab'] + ' | '))
                self.assertEqual(row.split('|')[2].strip(), words['enabled'])
                self.assertEqual(row.split('|')[3].strip(), scopes['new_tab'])
                out, report = assemble(ROOT, MANIFEST, locale, SOURCE, ['products/mcp'], [],
                                       {'readme': 'partial', 'areas': {'readme': 'Chinese and English only'}})
                self.assertEqual(report['properties']['readme'], 'partial')
                self.assertEqual(report['areas'], {'readme': 'Chinese and English only'})
                row = next(line for line in out.decode('utf-8').splitlines()
                           if line.startswith('| ' + rows['readme'] + ' | '))
                self.assertEqual(row.split('|')[2].strip(), words['partial'])
                self.assertEqual(row.split('|')[3].strip(), 'Chinese and English only')
        out, report = assemble(ROOT, MANIFEST, 'zh-CN', SOURCE,
                               ['products/desktop', 'platforms/windows'], [], {})
        self.assertEqual(report['properties']['new_tab'], 'pending')

    def test_authorization_defaults(self):
        for locale in MANIFEST['locales']:
            with self.subTest(locale=locale):
                rows = MANIFEST['locales'][locale]['rows']
                words = MANIFEST['locales'][locale]['values']
                out, report = assemble(
                    ROOT, MANIFEST, locale, SOURCE,
                    ['products/desktop', 'platforms/windows'], [], {})
                self.assertEqual(report['properties']['git_commit_auth'], 'unauthorized')
                self.assertEqual(report['properties']['git_push_auth'], 'unauthorized')
                self.assertEqual(report['properties']['release_auth'], 'unauthorized')
                self.assertEqual(report['properties']['release_policy'], 'manual')
                self.assertEqual(report['auth_details'], {})
                lines = out.decode('utf-8').splitlines()
                expected = {
                    'git_commit_auth': words['unauthorized'],
                    'git_push_auth': words['unauthorized'],
                    'release_auth': words['unauthorized'],
                    'release_policy': words['manual'],
                }
                for key in AUTH_KEYS:
                    row = next(line for line in lines if line.startswith('| ' + rows[key] + ' | '))
                    self.assertEqual(row.split('|')[2].strip(), expected[key])
                self.assertIn(b'"auth_details":{}', out)

    def test_authorization_standing_and_linked_policy(self):
        details = {
            'git_commit_auth': (
                '2026-12-18; repository example/project; remote origin; branch main; '
                'operation commit; conditions clean verified worktree; exceptions none'),
            'release_auth': (
                '2026-12-18; repository example/project; remote origin; branch main; '
                'operation formal release; conditions accepted push and tests; exceptions none'),
        }
        requested = {
            'git_commit_auth': {'mode': 'standing', 'details': details['git_commit_auth']},
            'git_push_auth': 'one_time',
            'release_auth': {'mode': 'standing', 'details': details['release_auth']},
            'release_policy': 'linked',
        }
        for locale in MANIFEST['locales']:
            with self.subTest(locale=locale):
                rows = MANIFEST['locales'][locale]['rows']
                words = MANIFEST['locales'][locale]['values']
                out, report = assemble(ROOT, MANIFEST, locale, SOURCE, ['products/mcp'], [], requested)
                self.assertEqual(report['properties']['git_commit_auth'], 'standing')
                self.assertEqual(report['properties']['git_push_auth'], 'one_time')
                self.assertEqual(report['properties']['release_auth'], 'standing')
                self.assertEqual(report['properties']['release_policy'], 'linked')
                self.assertEqual(report['auth_details'], details)
                lines = out.decode('utf-8').splitlines()
                expected = {
                    'git_commit_auth': words['standing_auth'].format(details=details['git_commit_auth']),
                    'git_push_auth': words['one_time'],
                    'release_auth': words['standing_auth'].format(details=details['release_auth']),
                    'release_policy': words['linked'],
                }
                for key in AUTH_KEYS:
                    row = next(line for line in lines if line.startswith('| ' + rows[key] + ' | '))
                    self.assertEqual(row.split('|')[2].strip(), expected[key])
                self.assertIn(b'"auth_details":', out)

    def test_linked_policy_does_not_grant_push(self):
        details = (
            '2026-12-18; repository example/project; remote origin; branch main; '
            'operation formal release; conditions accepted push; exceptions none')
        for locale in MANIFEST['locales']:
            with self.subTest(locale=locale):
                _, report = assemble(ROOT, MANIFEST, locale, SOURCE, ['products/mcp'], [], {
                    'release_auth': {'mode': 'standing', 'details': details},
                    'release_policy': 'linked',
                })
                self.assertEqual(report['properties']['release_policy'], 'linked')
                self.assertEqual(report['properties']['release_auth'], 'standing')
                self.assertEqual(report['properties']['git_push_auth'], 'unauthorized')
                self.assertEqual(report['properties']['git_commit_auth'], 'unauthorized')

    def test_authorization_invalid_inputs(self):
        invalid = [
            {'git_commit_auth': 'standing'},
            {'git_commit_auth': 'enabled'},
            {'git_commit_auth': {'mode': 'standing'}},
            {'git_commit_auth': {'mode': 'standing', 'details': ''}},
            {'git_commit_auth': {'mode': 'standing', 'details': '   '}},
            {'git_commit_auth': {'mode': 'standing', 'details': 'x' * 301}},
            {'git_commit_auth': {'mode': 'standing', 'details': 'bad|detail'}},
            {'git_commit_auth': {'mode': 'standing', 'details': 'bad\ndetail'}},
            {'git_commit_auth': {'mode': 'standing', 'details': 'bad\x01detail'}},
            {'git_commit_auth': {'mode': 'standing', 'details': 'bad\u2028detail'}},
            {'git_commit_auth': {'mode': 'standing', 'details': 'ok', 'extra': 'x'}},
            {'git_commit_auth': {'mode': 'unauthorized', 'details': 'ok'}},
            {'git_commit_auth': ['unauthorized']},
            {'release_policy': 'linked'},
            {'release_policy': 'auto'},
            {'release_auth': 'one_time', 'release_policy': 'linked'},
        ]
        for locale in MANIFEST['locales']:
            for requested in invalid:
                with self.subTest(locale=locale, requested=requested):
                    with self.assertRaises(ValueError):
                        assemble(ROOT, MANIFEST, locale, SOURCE, ['products/mcp'], [], requested)

    def test_cli_properties_accepts_utf8_bom(self):
        details = (
            '2026-12-18; repository example/project; remote origin; branch main; '
            'operation push; conditions accepted task; exceptions none')
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            path = folder / 'candidate.md'
            properties = folder / 'properties.json'
            properties.write_bytes(b'\xef\xbb\xbf' + json.dumps(
                {'git_push_auth': {'mode': 'standing', 'details': details}},
                ensure_ascii=False).encode('utf-8'))
            command = [sys.executable, str(ROOT / 'bootstrap/assemble.py'), '--locale', 'en',
                       '--source', SOURCE, '--select', 'products/mcp',
                       '--properties', str(properties)]
            result = subprocess.run(command + ['--output', str(path)], capture_output=True,
                                    text=True, encoding='utf-8')
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report['properties']['git_push_auth'], 'standing')
            self.assertEqual(report['auth_details']['git_push_auth'], details)
            verified = subprocess.run(command + ['--verify', str(path)], capture_output=True)
            self.assertEqual(verified.returncode, 0)

    def test_cli_localized_help_and_errors(self):
        help_keys = ('help_locale', 'help_source', 'help_select', 'help_omit',
                     'help_properties', 'help_output', 'help_verify', 'help_help')
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            properties = folder / 'properties.json'
            properties.write_text('{"product":"website"}', encoding='utf-8')
            for locale, spec in MANIFEST['locales'].items():
                messages = spec['messages']
                base = [sys.executable, str(ROOT / 'bootstrap/assemble.py'), '--locale', locale]
                with self.subTest(locale=locale, mode='help'):
                    result = subprocess.run(base + ['--help'], capture_output=True,
                                            text=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn(messages['usage'], result.stdout)
                    self.assertIn(messages['description'], result.stdout)
                    self.assertIn(messages['options_heading'], result.stdout)
                    for key in help_keys:
                        self.assertIn(messages[key], result.stdout)
                with self.subTest(locale=locale, mode='invalid_source'):
                    result = subprocess.run(base + ['--source', 'bad'], capture_output=True,
                                            text=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(result.stdout, '')
                    self.assertIn(messages['error_prefix'] + messages['invalid_source'], result.stderr)
                with self.subTest(locale=locale, mode='unknown_module'):
                    result = subprocess.run(
                        base + ['--source', SOURCE, '--select', 'products/not-a-module'],
                        capture_output=True, text=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(result.stdout, '')
                    self.assertIn(messages['unknown_module'].format(
                        detail='products/not-a-module'), result.stderr)
                with self.subTest(locale=locale, mode='property_error'):
                    result = subprocess.run(
                        base + ['--source', SOURCE, '--properties', str(properties)],
                        capture_output=True, text=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(result.stdout, '')
                    self.assertIn(messages['product_only_other'], result.stderr)
                with self.subTest(locale=locale, mode='missing_required'):
                    result = subprocess.run(base, capture_output=True, text=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 2)
                    self.assertIn(messages['usage'], result.stderr)
                    self.assertIn(messages['missing_required'].format(
                        options='--source'), result.stderr)
                with self.subTest(locale=locale, mode='unknown_option'):
                    result = subprocess.run(base + ['--source', SOURCE, '--bogus'],
                                            capture_output=True, text=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 2)
                    self.assertIn(messages['unknown_option'].format(
                        option='--bogus'), result.stderr)
                with self.subTest(locale=locale, mode='mutually_exclusive'):
                    result = subprocess.run(
                        base + ['--source', SOURCE, '--output', str(folder / 'out.md'),
                                '--verify', str(folder / 'out.md')],
                        capture_output=True, text=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 2)
                    self.assertIn(messages['mutually_exclusive'].format(
                        first='--output', second='--verify'), result.stderr)

    def test_cli_machine_readable_report_stable(self):
        reports = {}
        for locale in MANIFEST['locales']:
            command = [sys.executable, str(ROOT / 'bootstrap/assemble.py'),
                       '--locale', locale, '--source', SOURCE, '--select', 'products/mcp']
            with self.subTest(locale=locale):
                result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8')
                self.assertEqual(result.returncode, 0, result.stderr)
                reports[locale] = json.loads(result.stdout)
        baseline = reports['en']
        for locale, report in reports.items():
            with self.subTest(locale=locale):
                self.assertEqual(report['locale'], locale)
                self.assertEqual(set(report), set(baseline))
                for key in ('modules', 'selected', 'omitted', 'properties', 'areas',
                            'auth_details', 'source'):
                    self.assertEqual(report[key], baseline[key])

    def test_unknown_project_type_records_other(self):
        for locale in MANIFEST['locales']:
            with self.subTest(locale=locale):
                rows = MANIFEST['locales'][locale]['rows']
                words = MANIFEST['locales'][locale]['values']
                out, report = assemble(ROOT, MANIFEST, locale, SOURCE, [], [], {})
                self.assertEqual(report['modules'],
                                 ['features/readme', 'features/release', 'features/ci'])
                row = next(line for line in out.decode('utf-8').splitlines()
                           if line.startswith('| ' + rows['product'] + ' | '))
                fields = row.split('|')
                self.assertEqual(fields[2].strip(), words['other'])
                self.assertEqual(fields[3].strip(), MANIFEST['locales'][locale]['scopes']['product'])
                self.assertEqual(report['properties']['product'], 'other')

    def test_same_version_module_addition(self):
        base_out, base_report = assemble(ROOT, MANIFEST, 'zh-CN', SOURCE, [], [], {})
        self.assertEqual(base_report['modules'], MANIFEST['required'])
        expanded_out, expanded_report = assemble(
            ROOT, MANIFEST, 'zh-CN', SOURCE, ['products/website'], [], {})
        self.assertEqual(expanded_report['source'], SOURCE)
        self.assertEqual(expanded_report['selected'], ['products/website'])
        self.assertTrue(set(base_report['modules']) <= set(expanded_report['modules']))
        self.assertIn('products/website', expanded_report['modules'])
        again_out, again_report = assemble(
            ROOT, MANIFEST, 'zh-CN', SOURCE, ['products/website'], [], {})
        self.assertEqual(expanded_out, again_out)
        self.assertEqual(expanded_report, again_report)

    def test_mixed_unknown_product_and_known_product(self):
        for locale in MANIFEST['locales']:
            with self.subTest(locale=locale):
                rows = MANIFEST['locales'][locale]['rows']
                words = MANIFEST['locales'][locale]['values']
                out, report = assemble(ROOT, MANIFEST, locale, SOURCE,
                                       ['products/website', 'features/seo'], [],
                                       {'product': 'other'})
                self.assertEqual(report['properties']['product'], 'other')
                row = next(line for line in out.decode('utf-8').splitlines()
                           if line.startswith('| ' + rows['product'] + ' | '))
                fields = row.split('|')
                spec = MANIFEST['locales'][locale]
                expected = spec['product_labels']['products/website'] + spec['list_separator'] + words['other']
                self.assertEqual(fields[2].strip(), expected)
                self.assertEqual(fields[3].strip(), spec['scopes']['product'])

    def test_localized_product_and_platform_display(self):
        products = [x for x in MANIFEST['order'] if x.startswith('products/')]
        platforms = [x for x in MANIFEST['order'] if x.startswith('platforms/')]
        for locale in MANIFEST['locales']:
            with self.subTest(locale=locale):
                spec = MANIFEST['locales'][locale]
                rows = spec['rows']
                out, report = assemble(
                    ROOT, MANIFEST, locale, SOURCE,
                    ['products/website', 'products/desktop', 'platforms/windows', 'platforms/macos', 'platforms/ios'],
                    [], {'product': 'other'})
                lines = out.decode('utf-8').splitlines()
                product_row = next(line for line in lines
                                   if line.startswith('| ' + rows['product'] + ' | '))
                product_fields = product_row.split('|')
                expected_products = spec['list_separator'].join([
                    spec['product_labels']['products/desktop'],
                    spec['product_labels']['products/website'],
                    spec['values']['other'],
                ])
                self.assertEqual(product_fields[2].strip(), expected_products)
                self.assertEqual(product_fields[3].strip(), spec['scopes']['product'])
                platform_row = next(line for line in lines
                                    if line.startswith('| ' + rows['platform'] + ' | '))
                platform_fields = platform_row.split('|')
                expected_platforms = spec['list_separator'].join([
                    spec['platform_labels']['platforms/ios'],
                    spec['platform_labels']['platforms/macos'],
                    spec['platform_labels']['platforms/windows'],
                ])
                self.assertEqual(platform_fields[2].strip(), expected_platforms)
                self.assertEqual(platform_fields[3].strip(), spec['scopes']['platform'])
                self.assertEqual(report['modules'], [x for x in MANIFEST['order'] if x in report['modules']])
                self.assertNotIn('website', product_fields[2].strip())
                self.assertNotIn('platforms/windows', platform_fields[2].strip())
                for module_id in products + platforms:
                    expected = (spec['product_labels'] if module_id.startswith('products/') else spec['platform_labels'])[module_id]
                    self.assertTrue(expected.strip())
                    self.assertNotEqual(expected, module_id)
                self.assertEqual(len(spec['product_labels']), 15)
                self.assertEqual(len(spec['platform_labels']), 6)

    def test_game_and_extension_ui_localization(self):
        for locale in MANIFEST['locales']:
            for product in ('products/game', 'products/extension'):
                with self.subTest(locale=locale, product=product):
                    out, report = assemble(ROOT, MANIFEST, locale, SOURCE, [product], [], {})
                    self.assertIn('features/i18n', report['modules'])
                    self.assertEqual(report['properties']['ui_i18n'], 'enabled')

    def test_source_commit_integrity(self):
        self.assertEqual(SOURCE, head_commit())
        blob_count = 0
        for locale in MANIFEST['locales']:
            for path, blob in MANIFEST['locales'][locale]['blobs'].items():
                with self.subTest(locale=locale, path=path):
                    result = subprocess.run(
                        ['git', 'rev-parse', SOURCE + ':languages/' + locale + '/' + path],
                        cwd=ROOT, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.strip(), blob)
                    blob_count += 1
        self.assertEqual(blob_count, 190)
        for path in ('bootstrap/manifest.json', 'bootstrap/assemble.py'):
            with self.subTest(path=path):
                result = subprocess.run(
                    ['git', 'cat-file', '-p', SOURCE + ':' + path],
                    cwd=ROOT, capture_output=True,
                )
                self.assertEqual(result.returncode, 0)
                working = (ROOT / path).read_bytes().replace(b'\r\n', b'\n')
                committed = result.stdout.replace(b'\r\n', b'\n')
                self.assertEqual(committed, working)

    def test_provenance_and_property_override(self):
        out, report = assemble(ROOT, MANIFEST, 'zh-CN', SOURCE,
                               ['products/website', 'features/seo'], [],
                               {'readme': 'disabled'})
        self.assertEqual(report['source'], SOURCE)
        self.assertEqual(report['properties']['readme'], 'disabled')
        self.assertNotIn('features/installer', report['modules'])
        self.assertIn(('"source":"' + SOURCE + '"').encode('ascii'), out)

    def test_provenance_comment_terminator_safety(self):
        area = 'Only zh-CN; <!-- keep --> and --!> markers; JSON must stay intact.'
        details = (
            '2026-12-24; repository example/project; operation commit; '
            'conditions keep <!-- and --> and --!> markers; exceptions none')
        custom = '## Local custom rule\n\n- Preserve this section with literal --> and --!> markers.'
        marker = '<!-- AI-Coding-Rules provenance: '
        for locale in MANIFEST['locales']:
            with self.subTest(locale=locale):
                out, report = assemble(
                    ROOT, MANIFEST, locale, SOURCE, ['products/mcp'], [],
                    {'readme': 'partial',
                     'areas': {'readme': area},
                     'git_commit_auth': {'mode': 'standing', 'details': details}})
                self.assertEqual(report['areas'], {'readme': area})
                self.assertEqual(report['auth_details'], {'git_commit_auth': details})
                text = out.decode('utf-8')
                start = text.rfind(marker)
                self.assertGreaterEqual(start, 0)
                end = text.rfind(' -->')
                self.assertGreater(end, start)
                payload = text[start + len(marker):end]
                self.assertNotIn('<', payload)
                self.assertNotIn('>', payload)
                self.assertNotIn('-->', payload)
                self.assertNotIn('--!>', payload)
                self.assertEqual(text[start:].count('-->'), 1)
                parsed = json.loads(payload)
                self.assertEqual(parsed['areas'], {'readme': area})
                self.assertEqual(parsed['auth_details'], {'git_commit_auth': details})
                custom_text = (
                    text[:start].rstrip('\n') + '\n\n' + custom + '\n\n' + text[start:])
                self.assertEqual(custom_text.count(custom), 1)
                custom_start = custom_text.rfind(marker)
                custom_end = custom_text.rfind(' -->')
                custom_payload = custom_text[custom_start + len(marker):custom_end]
                self.assertNotIn('<', custom_payload)
                self.assertNotIn('>', custom_payload)
                self.assertEqual(
                    json.loads(custom_payload)['auth_details'],
                    {'git_commit_auth': details})

    def test_modified_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'test.md').write_bytes(b'changed\n')
            with self.assertRaises(ValueError):
                read_checked(root, 'test.md', '0' * 40)

    def test_cli_verification_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'candidate.md'
            command = [sys.executable, str(ROOT / 'bootstrap/assemble.py'), '--locale', 'zh-CN', '--source', SOURCE, '--select', 'products/website', 'features/seo']
            def run(*args):
                return subprocess.run(command + list(args), capture_output=True).returncode
            self.assertEqual(run(), 0)
            self.assertFalse(path.exists())
            self.assertEqual(run('--output', str(path)), 0)
            self.assertEqual(run('--verify', str(path)), 0)
            original = path.read_bytes()
            self.assertNotEqual(run('--output', str(path)), 0)
            self.assertEqual(path.read_bytes(), original)
            path.write_bytes(original + b'\nmodified\n')
            self.assertNotEqual(run('--verify', str(path)), 0)

    def test_path_and_newline_checks(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'crlf.md').write_bytes(b'line one\r\nline two\r\n')
            self.assertEqual(read_checked(root, 'crlf.md', blob_hash(b'line one\nline two\n')),
                             b'line one\nline two\n')
            (root / 'no-newline.md').write_bytes(b'no newline')
            with self.assertRaises(ValueError):
                read_checked(root, 'no-newline.md', blob_hash(b'no newline'))
            with self.assertRaises(ValueError):
                read_checked(root, '../outside.md', '0' * 40)

    def test_cli_properties_and_omit(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            path = folder / 'candidate.md'
            properties = folder / 'properties.json'
            properties.write_text(json.dumps({
                'readme': 'partial',
                'areas': {'readme': 'zh-CN and en only'},
            }), encoding='utf-8')
            command = [sys.executable, str(ROOT / 'bootstrap/assemble.py'), '--locale', 'en',
                       '--source', SOURCE, '--select', 'products/desktop',
                       '--omit', 'features/updater', '--properties', str(properties)]
            result = subprocess.run(command + ['--output', str(path)], capture_output=True,
                                    text=True, encoding='utf-8')
            self.assertEqual(result.returncode, 0)
            report = json.loads(result.stdout)
            self.assertNotIn('features/updater', report['modules'])
            self.assertEqual(report['properties']['readme'], 'partial')
            self.assertIn(b'zh-CN and en only', path.read_bytes())
            verified = subprocess.run(command + ['--verify', str(path)], capture_output=True)
            self.assertEqual(verified.returncode, 0)

    def test_release_version_markers(self):
        version = MANIFEST['version']
        expected_release = 'pending' if version.endswith('-candidate') else version
        for locale in MANIFEST['locales']:
            for rel in ('RULES.md', 'AGENTS.md'):
                with self.subTest(locale=locale, path=rel):
                    header = (ROOT / 'languages' / locale / rel).read_text(encoding='utf-8')[:600]
                    self.assertIn('AI Coding Rules ' + version, header)
                    self.assertIn('release: ' + expected_release, header)
        root = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')[:600]
        self.assertIn('AI Coding Rules ' + version, root)
        self.assertIn('release: ' + expected_release, root)

    def test_locale_structure_alignment(self):
        files = ['RULES.md', 'AGENTS.md'] + [item + '.md' for item in MANIFEST['order']]
        for rel in files:
            with self.subTest(path=rel):
                line_counts = []
                nonempty_counts = []
                for locale in MANIFEST['locales']:
                    lines = (ROOT / 'languages' / locale / rel).read_text(
                        encoding='utf-8').splitlines()
                    line_counts.append(len(lines))
                    nonempty_counts.append(sum(1 for line in lines if line.strip()))
                self.assertEqual(len(set(line_counts)), 1)
                self.assertEqual(len(set(nonempty_counts)), 1)

    def test_semantic_regression_anchors(self):
        anchors = {
            'zh-CN': [
                ('RULES.md', '核对全部选中模块的Git对象哈希、SHA-256、固定顺序'),
                ('RULES.md', '保留全部有效记录'),
                ('RULES.md', '不因任务结束擅自删除用户素材'),
                ('RULES.md', '未知类型使用通用规则'),
                ('RULES.md', '不新建无实际用途的目录'),
                ('RULES.md', '不提前生成登录、支付或任何特定业务模块'),
                ('RULES.md', '保留用户文件、设计目录及其占位文件'),
                ('RULES.md', '后续开发出现新的产品类型、平台或专项能力时'),
                ('RULES.md', '不虚构获取或验证结果'),
                ('RULES.md', '同版本专项补齐授权'),
                ('RULES.md', '注明上游仓库、当前版本及精确提交、允许补齐的模块及必要的属性状态、条件和有效期'),
                ('RULES.md', '只有用户明确要求检查或升级，或按第0.1节取得明确的同版本专项补齐授权时'),
                ('RULES.md', '同版本专项补齐：沿用上述官方基线重建、确定性组装和三方合并机制'),
                ('RULES.md', '新增模块涉及的状态属性须由本次授权明确指定'),
                ('RULES.md', '合并冲突须同时保留新官方模块内容和本地自定义'),
                ('RULES.md', '只允许更新组装后的规则文件、来源记录以及按第0.1节记录本次授权与验证的相关todo'),
                ('RULES.md', '不得修改无关文件'),
                ('RULES.md', '核验上游仓库/提交、版本与语言标记、清单及全部选中模块哈希'),
                ('RULES.md', '全新标准模板项目的接入任务使用'),
                ('RULES.md', '标准初始化完成后不保留'),
                ('RULES.md', '.gitattributes'),
                ('features/release.md', '普通提交不构成发布或额外授权'),
                ('RULES.md', '默认只生成所选语言的 README.md'),
                ('RULES.md', '规则语言、对外文档（如项目README和发布说明）语言、产品界面语言相互独立决定'),
                ('features/i18n.md', '本模块仅决定产品界面语言，不决定对外 README、发布说明或规则语言'),
                ('features/readme.md', '派生项目默认只生成所选工作语言的 README.md'),
                ('features/readme.md', '属性默认禁用'),
                ('features/release.md', '不要求与 README 一致'),
                ('RULES.md', '初始化与业务开发严格隔离'),
                ('RULES.md', '不得编写业务代码、业务设计文档或业务任务记录'),
                ('RULES.md', '检查实际暂存文件及内容'),
                ('RULES.md', '必须在适用的初始化闭环完成后才能开始首次业务开发'),
                ('RULES.md', '用户明确要求仅本地或不推送时'),
                ('RULES.md', '初始化授权不得由AI自行扩大'),
                ('RULES.md', '上述限制不影响已有用户文件的安全保留'),
                ('RULES.md', '既有项目已确认的 README 命名、主语言/语言集合与顺序保留'),
                ('features/readme.md', '既有项目保留已确认的 README 命名、主语言/语言集合及顺序'),
            ],
            'en': [
                ('RULES.md', 'enabling one does not automatically enable the other'),
                ('RULES.md', 'Verify the Git blob hashes of all selected modules, SHA-256, fixed order'),
                ('RULES.md', 'do not duplicate detailed ownership'),
                ('RULES.md', 'all valid records'),
                ('RULES.md', 'Do not relax them without authorization'),
                ('RULES.md', 'by default, do not manually modify generated or third-party artifacts'),
                ('RULES.md', 'retain only local progress'),
                ('RULES.md', 'unknown types use common rules'),
                ('RULES.md', 'Do not create directories without real use.'),
                ('RULES.md', 'never pre-create login, payments or any other business-specific module'),
                ('RULES.md', 'preserve user files, design directories and their placeholder files'),
                ('RULES.md', 'When later development introduces a new product type, platform or specialized capability'),
                ('RULES.md', 'never fabricate fetch or verification results'),
                ('RULES.md', 'same-version module-restoration authorization'),
                ('RULES.md', 'stating the upstream repository, current version and exact commit, permitted modules and any necessary property states, conditions and validity period'),
                ('RULES.md', 'Access upstream only when the user explicitly requests a check or upgrade, or explicitly grants same-version module-restoration authorization under section 0.1'),
                ('RULES.md', 'Same-version module restoration: reuse the official-baseline reconstruction, deterministic assembly and three-way merge mechanism'),
                ('RULES.md', 'Property states affected by newly added modules must be explicitly specified by that authorization'),
                ('RULES.md', 'When resolving merge conflicts, preserve both new official module content and local customizations'),
                ('RULES.md', 'Only the assembled rule file, provenance and the related todo recording this authorization and verification under section 0.1'),
                ('RULES.md', 'do not modify unrelated files'),
                ('RULES.md', 'Verify the upstream repository/commit, version and language markers, manifest and all selected module hashes'),
                ('RULES.md', 'A new standard template project uses'),
                ('RULES.md', 'After standard initialization, do not retain'),
                ('RULES.md', '.gitattributes'),
                ('features/release.md', 'A normal commit is not a release action or extra authorization'),
                ('features/i18n.md', 'Do not hardcode visible text'),
                ('features/readme.md', 'Do not change software UI languages without authorization'),
                ('features/build.md', 'do not edit vendor/generated outputs by default'),
                ('features/seo.md', 'private data must use authentication and access control'),
                ('products/extension.md', 'do not collect unrelated data'),
                ('products/skill.md', 'applicability and non-applicability'),
                ('products/data.md', 'Fix processing steps, dependencies and random seeds'),
                ('platforms/windows.md', 'the fixed wizard order'),
                ('RULES.md', 'by default generate only the selected-language README.md'),
                ('RULES.md', 'rule language, public documentation languages (such as project README and release notes) and product UI languages are decided independently'),
                ('features/i18n.md', 'This module governs product UI languages only; it does not set public README, release-note or rule languages'),
                ('features/readme.md', 'a derived project generates only README.md in the selected working language'),
                ('features/readme.md', 'property defaults to disabled'),
                ('features/release.md', 'does not have to match README'),
                ('RULES.md', 'Strict separation of initialization and business development'),
                ('RULES.md', 'must not write business code, business design documents or business task records'),
                ('RULES.md', 'Business development may begin only after the applicable initialization closure'),
                ('RULES.md', 'when the user expressly requests local-only or no-push setup'),
                ('RULES.md', 'AI must not expand initialization authorization on its own'),
                ('RULES.md', 'These limits must not impair the safe preservation of existing user files'),
                ("RULES.md", "existing projects' confirmed README names, primary language or language set and order"),
                ('features/readme.md', 'Existing projects retain their confirmed README names, primary language or language set and order'),
            ],
            'es': [
                ('RULES.md', 'habilitar una no habilita automáticamente la otra'),
                ('RULES.md', 'Verifica los hashes Git de todos los módulos seleccionados, SHA-256, orden fijo'),
                ('RULES.md', 'no dupliques registros detallados'),
                ('RULES.md', 'todos los registros válidos, la cobertura real'),
                ('RULES.md', 'No las relajes sin autorización'),
                ('RULES.md', 'por defecto no edites manualmente generados ni terceros'),
                ('RULES.md', 'conserva solo el progreso local'),
                ('RULES.md', 'información comercial sensible'),
                ('RULES.md', 'Las funciones nuevas o con cambios materiales requieren primero un diseño de producto y técnico'),
                ('RULES.md', 'tipos desconocidos usan reglas comunes'),
                ('RULES.md', 'No crees directorios sin uso real.'),
                ('RULES.md', 'no precrees autenticación, pagos ni módulos concretos.'),
                ('RULES.md', 'Conserva archivos del usuario, directorios de diseño y sus archivos de marcador'),
                ('RULES.md', 'Cuando el desarrollo posterior introduzca un nuevo tipo de producto, plataforma o capacidad especializada'),
                ('RULES.md', 'nunca inventes resultados de obtención o verificación'),
                ('RULES.md', 'restauración de módulos de la misma versión'),
                ('RULES.md', 'indicando repositorio upstream, versión actual y commit exacto, módulos permitidos y los estados de propiedad necesarios, condiciones y periodo de validez'),
                ('RULES.md', 'Accede a upstream solo cuando el usuario pida explícitamente una comprobación o actualización, o conceda una autorización explícita de restauración de módulos de la misma versión según la sección 0.1'),
                ('RULES.md', 'Restauración de módulos de la misma versión: reutiliza la reconstrucción de la base oficial, el ensamblaje determinista y la fusión a tres bandas'),
                ('RULES.md', 'Los estados de propiedad afectados por los módulos nuevos deben especificarse explícitamente en esa autorización'),
                ('RULES.md', 'Al resolver conflictos de fusión, conserva tanto el contenido oficial nuevo de los módulos como las personalizaciones locales'),
                ('RULES.md', 'Solo pueden actualizarse el archivo de reglas ensamblado, la procedencia y el todo relacionado que registre esta autorización y verificación según la sección 0.1'),
                ('RULES.md', 'no modifiques archivos no relacionados'),
                ('RULES.md', 'Verifica repositorio/commit upstream, versión e indicadores de idioma, manifiesto y hashes de todos los módulos seleccionados'),
                ('RULES.md', 'Un proyecto estándar nuevo de plantilla usa'),
                ('RULES.md', 'Tras la inicialización estándar no conserves'),
                ('RULES.md', '.gitattributes'),
                ('AGENTS.md', 'Las funciones nuevas o con cambios materiales requieren un diseño de producto y técnico proporcionado a su escala'),
                ('features/release.md', 'Un commit normal no es una acción de release ni una autorización adicional'),
                ('features/release.md', 'todas las traducciones correspondientes'),
                ('features/release.md', 'publica solo la versión real'),
                ('features/i18n.md', 'no codifiques texto visible fijo'),
                ('features/readme.md', 'No cambies el idioma de la interfaz sin autorización'),
                ('features/build.md', 'Sigue la arquitectura real; no impongas capas extra'),
                ('features/seo.md', 'los datos privados deben usar autenticación y control de acceso'),
                ('products/extension.md', 'no recopiles datos no relacionados'),
                ('products/skill.md', 'aplicabilidad y no aplicabilidad'),
                ('products/ai.md', 'aceptación del respaldo'),
                ('products/data.md', 'Fija pasos de procesamiento, dependencias y semillas'),
                ('platforms/windows.md', 'el orden fijo del asistente'),
                ('platforms/windows.md', 'Si ambas no están disponibles, usa una unidad fija local apta y escribible; si ninguna está disponible, informa del error.'),
                ('RULES.md', 'por defecto genera solo README.md en el idioma seleccionado'),
                ('RULES.md', 'el idioma de las reglas, los idiomas de la documentación pública (como README del proyecto y notas de release) y los idiomas de la interfaz de producto se deciden de forma independiente'),
                ('features/i18n.md', 'Este módulo rige solo los idiomas de la interfaz de producto; no determina los idiomas de README público, notas de release ni reglas'),
                ('features/readme.md', 'un proyecto derivado genera solo README.md en el idioma de trabajo seleccionado'),
                ('features/readme.md', 'está desactivada por defecto'),
                ('features/release.md', 'no tiene que coincidir con README'),
                ('RULES.md', 'Separación estricta entre inicialización y desarrollo de negocio'),
                ('RULES.md', 'No debe escribir código de negocio, documentos de diseño de negocio ni registros de tareas de negocio'),
                ('RULES.md', 'El desarrollo de negocio solo puede comenzar tras el cierre de inicialización aplicable'),
                ('RULES.md', 'cuando el usuario pida expresamente solo local o sin push'),
                ('RULES.md', 'La IA no debe ampliar por sí sola la autorización de inicialización'),
                ('RULES.md', 'los nombres de README confirmados, el idioma principal o el conjunto de idiomas y su orden de los proyectos existentes'),
                ('features/readme.md', 'Los proyectos existentes conservan los nombres de README confirmados, el idioma principal o el conjunto de idiomas y su orden'),
            ],
            'ja': [
                ('RULES.md', '一方を有効にしても他方を自動的に有効にしない'),
                ('RULES.md', '選択した全モジュールのGitオブジェクトハッシュ、SHA-256、固定順'),
                ('RULES.md', '勝手に緩和しない'),
                ('RULES.md', '実在の入口を使用'),
                ('RULES.md', '既定で直接編集しない'),
                ('RULES.md', 'パスの列挙だけにしない'),
                ('RULES.md', 'ローカル進捗のみ保持'),
                ('RULES.md', '判断せずに'),
                ('RULES.md', '不明型は共通ルールを使う'),
                ('RULES.md', '実用途のないディレクトリを作らない'),
                ('RULES.md', 'ログイン、決済等の特定機能モジュールを事前作成しない'),
                ('RULES.md', '利用者ファイル、設計ディレクトリとそのプレースホルダーファイルを保持'),
                ('RULES.md', '後続の開発で新しい製品種別、プラットフォーム、専門能力が現れたとき'),
                ('RULES.md', '取得結果や検証結果を捏造してはならず'),
                ('RULES.md', '同版モジュール復元承認'),
                ('RULES.md', '上流リポジトリ、現在の版と正確なcommit、許可するモジュールと必要な属性状態、条件、有効期間を明記'),
                ('RULES.md', '利用者が明示的に確認や更新を依頼した場合、または0.1で明示的な同版モジュール復元承認を与えた場合のみ上流へアクセスする'),
                ('RULES.md', '同版モジュール復元：上記の公式ベースライン再構築、決定的な組立、三者マージの仕組みを再利用'),
                ('RULES.md', '追加モジュールに関係する属性状態は当該承認で明示し'),
                ('RULES.md', 'マージ競合時は新しい公式モジュール内容とローカルカスタムの双方を保持'),
                ('RULES.md', '更新できるのは組立後のルールファイル、出所記録、および0.1に従って今回の承認と検証を記録する関連todoのみ'),
                ('RULES.md', '無関係なファイルの変更'),
                ('RULES.md', '上流リポジトリ/commit、版と言語マーカー、マニフェスト、選択した全モジュールのハッシュを検証'),
                ('RULES.md', '新規標準テンプレートプロジェクトの導入タスクは'),
                ('RULES.md', '標準初期化完了後は'),
                ('RULES.md', '.gitattributes'),
                ('features/release.md', '通常のcommitはリリース動作でも追加承認でもなく、13.2に従う。'),
                ('features/i18n.md', '利用者が切り替えて保存できる'),
                ('features/readme.md', '実際のプロジェクト名'),
                ('features/build.md', '実際のアーキテクチャに従い'),
                ('features/build.md', '既定で直接編集しない'),
                ('features/frontend.md', '必ず記載する'),
                ('features/seo.md', '認証とアクセス制御を必須とする'),
                ('products/extension.md', '無関係な収集を禁止する'),
                ('products/skill.md', '適用範囲と非適用範囲'),
                ('products/mcp.md', '切断と再接続'),
                ('products/embedded.md', 'ファームウェア更新のロールバック'),
                ('products/data.md', '処理手順、依存、乱数シードを適用時に固定して再現可能にし'),
                ('platforms/windows.md', 'ウィザード順序は固定で'),
                ('RULES.md', '既定では選択言語の README.md のみ生成'),
                ('RULES.md', 'ルール言語、公開文書（プロジェクトREADMEやリリースノートなど）の言語、製品UIの言語は独立に決定'),
                ('features/i18n.md', '本モジュールは製品UIの言語だけを定め、公開README、リリースノート、ルール言語は決定しない'),
                ('features/readme.md', '派生プロジェクトは既定で選択した作業言語の README.md のみを生成'),
                ('features/readme.md', '属性の既定は無効'),
                ('features/release.md', 'README と一致する必要はなく'),
                ('RULES.md', '初期化と業務開発の厳格な分離'),
                ('RULES.md', '業務コード、業務設計文書、業務タスク記録を書かず'),
                ('RULES.md', '業務開発は、該当する初期化クローズを完了してから開始します'),
                ('RULES.md', '利用者がローカルのみまたはpushなしを明示した場合は'),
                ('RULES.md', 'AIは初期化承認を独自に拡大してはならず'),
                ('RULES.md', '既存プロジェクトの確認済みREADME名、主言語または言語集合と順序を保持'),
                ('features/readme.md', '既存プロジェクトは確認済みのREADME名、主言語または言語集合とその順序を保持'),
            ],
            'zh-TW': [
                ('RULES.md', '核對全部選中模組的Git物件雜湊、SHA-256、固定順序'),
                ('RULES.md', '保留全部有效記錄'),
                ('RULES.md', '不因任務結束擅自刪除使用者素材'),
                ('RULES.md', '無授權僅保留本機進度'),
                ('RULES.md', '未知類型用通用規則'),
                ('RULES.md', '不建無用途目錄'),
                ('RULES.md', '不預建登入、付款或任何特定功能模組'),
                ('RULES.md', '保留使用者檔案、設計目錄及其佔位檔案'),
                ('RULES.md', '後續開發出現新的產品類型、平台或專項能力時'),
                ('RULES.md', '不虛構取得或驗證結果'),
                ('RULES.md', '同版本專項補齊授權'),
                ('RULES.md', '註明上游儲存庫、目前版本及確切提交、允許補齊的模組及必要的屬性狀態、條件和有效期'),
                ('RULES.md', '只有使用者明確要求檢查或升級，或依第0.1節取得明確的同版本專項補齊授權時'),
                ('RULES.md', '同版本專項補齊：沿用上述官方基準重建、確定性組裝及三方合併機制'),
                ('RULES.md', '新增模組涉及之屬性狀態須由本次授權明確指定'),
                ('RULES.md', '合併衝突須同時保留新官方模組內容和本機自訂'),
                ('RULES.md', '只允許更新組裝後的規則檔案、來源記錄以及依第0.1節記錄本次授權與核實的相關todo'),
                ('RULES.md', '不得修改無關檔案'),
                ('RULES.md', '核實上游儲存庫／提交、版本與語言標記、清單及全部選中模組雜湊'),
                ('RULES.md', '全新標準範本專案的接入任務使用'),
                ('RULES.md', '標準初始化完成後不保留'),
                ('RULES.md', '.gitattributes'),
                ('features/release.md', '一般提交不構成發布或額外授權'),
                ('products/skill.md', '適用與不適用範圍'),
                ('products/extension.md', '禁止無關蒐集'),
                ('platforms/windows.md', '安裝精靈順序固定'),
                ('platforms/windows.md', '升級預設沿用舊路徑'),
                ('RULES.md', '預設只產生所選語言的 README.md'),
                ('RULES.md', '規則語言、對外文件（如專案README與發布說明）語言、產品介面語言相互獨立決定'),
                ('features/i18n.md', '本模組僅決定產品介面語言，不決定對外 README、發布說明或規則語言'),
                ('features/readme.md', '派生專案預設只產生所選工作語言的 README.md'),
                ('features/readme.md', '屬性預設停用'),
                ('features/release.md', '不要求與 README 一致'),
                ('RULES.md', '初始化與業務開發嚴格隔離'),
                ('RULES.md', '不得編寫業務程式碼、業務設計文件或業務任務記錄'),
                ('RULES.md', '必須在適用的初始化閉環完成後才能開始首次業務開發'),
                ('RULES.md', '使用者明確要求僅本機或不推送時'),
                ('RULES.md', '初始化授權不得由AI自行擴大'),
                ('RULES.md', '既有專案已確認的 README 命名、主語言/語言集合與順序'),
                ('features/readme.md', '既有專案保留已確認的 README 命名、主語言/語言集合及順序'),
            ],
        }
        for locale, items in anchors.items():
            for rel, needle in items:
                with self.subTest(locale=locale, path=rel, needle=needle):
                    text = (ROOT / 'languages' / locale / rel).read_text(encoding='utf-8')
                    self.assertIn(needle, text)


if __name__ == '__main__':
    unittest.main(verbosity=2)
