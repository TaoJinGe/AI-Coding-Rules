#!/usr/bin/env python3
"""Local verification for the v2.6 candidate; does not modify the checkout."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from assemble import assemble, choose, digest, read_checked

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = json.loads((ROOT / 'bootstrap/manifest.json').read_text(encoding='utf-8'))
SOURCE = '4b056849be900cc173a9557720b3114931385bfb'
BASELINE = SOURCE


class AssemblyTests(unittest.TestCase):
    def test_distribution_integrity(self):
        self.assertEqual(len(MANIFEST['order']), 36)
        self.assertEqual(len(set(MANIFEST['order'])), 36)
        self.assertEqual(set(MANIFEST['locales']), {'zh-CN', 'zh-TW', 'en', 'es', 'ja'})
        for locale, spec in MANIFEST['locales'].items():
            with self.subTest(locale=locale):
                self.assertEqual(set(spec['blobs']), {'RULES.md', 'AGENTS.md'} | {x + '.md' for x in MANIFEST['order']})
                for path, blob in spec['blobs'].items():
                    read_checked(ROOT, 'languages/' + locale + '/' + path, blob)

    def test_profiles(self):
        cases = [
            ([], [], ['products/desktop', 'platforms/windows', 'features/installer', 'features/seo']),
            (['products/desktop', 'platforms/windows'], ['features/installer', 'features/updater', 'platforms/windows'], ['platforms/macos', 'features/seo', 'products/mobile']),
            (['products/desktop', 'platforms/macos'], ['features/installer', 'platforms/macos'], ['platforms/windows', 'products/mobile']),
            (['products/mobile', 'platforms/android'], ['features/i18n', 'platforms/android'], ['platforms/windows', 'features/updater', 'features/installer']),
            (['products/mobile', 'platforms/ios'], ['platforms/ios', 'features/i18n'], ['platforms/android', 'features/installer']),
            (['products/website', 'features/seo'], ['features/frontend', 'features/seo'], ['platforms/windows', 'features/installer']),
            (['products/mcp'], ['features/build', 'features/security'], ['features/installer', 'features/frontend']),
            (['products/skill'], ['products/skill'], ['features/installer', 'features/frontend']),
            (['products/website', 'products/desktop', 'platforms/windows', 'platforms/macos'], ['products/website', 'platforms/windows', 'platforms/macos', 'features/installer'], ['platforms/android', 'products/mobile']),
        ]
        for locale in MANIFEST['locales']:
            for selection, present, absent in cases:
                with self.subTest(locale=locale, selection=selection):
                    out, report = assemble(ROOT, MANIFEST, locale, SOURCE, selection, [], {})
                    reversed_out, _ = assemble(ROOT, MANIFEST, locale, SOURCE, list(reversed(selection)), [], {})
                    self.assertEqual(out, reversed_out)
                    self.assertEqual(digest(out), report['output_sha256'])
                    self.assertTrue(set(present) <= set(report['modules']))
                    self.assertFalse(set(absent) & set(report['modules']))
                    self.assertEqual(report['modules'], [x for x in MANIFEST['order'] if x in report['modules']])
                    for item in report['modules']:
                        raw = read_checked(ROOT, 'languages/' + locale + '/' + item + '.md', MANIFEST['locales'][locale]['blobs'][item + '.md'])
                        self.assertIn(raw, out)
                    self.assertIn(b'### 13.2', out)
                    self.assertIn('🔧'.encode(), out)
                    self.assertIn('💡'.encode(), out)
                    self.assertIn('⚡'.encode(), out)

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
            assemble(ROOT, MANIFEST, 'zh-CN', 'bad', [], [], {})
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
                out, report = assemble(ROOT, MANIFEST, locale, SOURCE, ['products/mcp'], [], {})
                self.assertEqual(report['properties']['new_tab'], 'not_applicable')
                lines = out.decode('utf-8').splitlines()
                for key in ('seo', 'new_tab'):
                    row = next(line for line in lines if line.startswith('| ' + rows[key] + ' | '))
                    fields = row.split('|')
                    self.assertEqual(fields[2].strip(), words['not_applicable'])
                    self.assertEqual(fields[3].strip(), words['not_applicable'])
                with self.assertRaises(ValueError):
                    assemble(ROOT, MANIFEST, locale, SOURCE, ['products/mcp'], [],
                             {'new_tab': 'enabled'})
                out, report = assemble(ROOT, MANIFEST, locale, SOURCE, ['products/website'], [],
                                       {'new_tab': 'enabled'})
                self.assertEqual(report['properties']['new_tab'], 'enabled')
                row = next(line for line in out.decode('utf-8').splitlines()
                           if line.startswith('| ' + rows['new_tab'] + ' | '))
                self.assertEqual(row.split('|')[3].strip(), words['enabled'])
        out, report = assemble(ROOT, MANIFEST, 'zh-CN', SOURCE,
                               ['products/desktop', 'platforms/windows'], [], {})
        self.assertEqual(report['properties']['new_tab'], 'pending')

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
                self.assertEqual(fields[3].strip(), words['other'])

    def test_provenance_and_property_override(self):
        out, report = assemble(ROOT, MANIFEST, 'zh-CN', SOURCE,
                               ['products/website', 'features/seo'], [],
                               {'readme': 'disabled'})
        self.assertEqual(report['source'], SOURCE)
        self.assertEqual(report['properties']['readme'], 'disabled')
        self.assertNotIn('features/installer', report['modules'])
        self.assertIn(('"source":"' + SOURCE + '"').encode('ascii'), out)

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


if __name__ == '__main__':
    unittest.main(verbosity=2)
