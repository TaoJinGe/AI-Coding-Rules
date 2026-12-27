#!/usr/bin/env python3
"""Local verification for the AI Coding Rules v2.6.2 candidate; does not modify the checkout."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import assemble as assembler_module
from assemble import assemble, blob_hash, choose, digest, read_checked, valid_language_tag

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
                                 {'seo', 'new_tab', 'readme', 'installer', 'updater', 'product', 'platform',
                                  'ui_base_language', 'ui_fallback_language', 'release_notes_base_language'})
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

    def test_initialization_state_contract(self):
        states = {
            "zh-CN": "初始化状态；未初始化；初始化中；已初始化；初始化异常",
            "en": "Initialization status；Not initialized；In progress；Initialized；Initialization error",
            "zh-TW": "初始化狀態；未初始化；初始化中；已初始化；初始化異常",
            "es": "Estado de inicialización；Sin inicializar；En curso；Inicializado；Error de inicialización",
            "ja": "初期化状態；未初期化；初期化中；初期化済み；初期化エラー"
        }
        for locale, labels in states.items():
            with self.subTest(locale=locale):
                key, initial, active, done, failed = labels.split('；')
                suffix = '' if locale == 'zh-CN' else '.' + locale
                guide = (ROOT / ('bootstrap/INITIALIZATION' + suffix + '.md')).read_text(encoding='utf-8')
                for selected in ([], ['products/desktop']):
                    raw, _ = assemble(ROOT, MANIFEST, locale, SOURCE, selected, [], {})
                    rules = raw.decode('utf-8')
                    self.assertEqual(rules.count(f'| {key} | {initial} |'), 1)
                    for value in (active, done, failed):
                        self.assertIn(value, guide)
                        self.assertIn(value, rules.split('## 1.', 1)[-1])

    def test_version_switches(self):
        for locale, spec in MANIFEST['locales'].items():
            core = (ROOT / 'languages' / locale / 'RULES.md').read_bytes()
            for ci in ('enabled', 'disabled'):
                for push in ('enabled', 'disabled'):
                    expected = dict(auto_local_ci=ci, auto_version_push=push)
                    props = {k: v for k, v in expected.items() if v != 'enabled'}
                    output, states, _, _ = assembler_module.fill_properties(
                        core, MANIFEST, locale, MANIFEST['required'], props)
                    for key, value in expected.items():
                        self.assertEqual(states[key], value)
                        self.assertIn(f"| {spec['rows'][key]} | {spec['values'][value]} |", output.decode())
                    self.assertEqual(states['release_auth'], 'unauthorized')
            for key in expected:
                with self.assertRaises(ValueError):
                    assembler_module.fill_properties(core, MANIFEST, locale, MANIFEST['required'], {key: 'pending'})

    def test_version_automation_contract(self):
        """The switches must be wired into execution and authorization rules in every locale."""
        anchors = {
            'zh-CN': {
                'RULES.md': ['属性表当前值是执行依据', '不得逐项重复确认', '开关只控制已获授权正式版本任务的执行步骤'],
                'features/release.md': [
                    '不把已获授权的正式版本任务改成逐项手动确认', '`auto_local_ci` 默认启用',
                    '`auto_version_push` 默认启用', 'CI 失败或证据不足时，不得自动推送、打标签或发布',
                    '`auto_version_push=disabled` 优先于 `release_policy=linked`',
                ],
                'features/ci.md': ['`auto_local_ci=disabled` 时不得自动执行本地 CI', '`auto_version_push` 执行'],
                'features/updater.md': ['`auto_local_ci` 与 `auto_version_push`', '关闭时遵守该节的证据或停止条件'],
                'AGENTS.md': ['普通开发不触发正式发版'],
            },
            'en': {
                'RULES.md': ['The current property-table value is authoritative', 'without asking again item by item', 'The switches control only execution steps of an authorized formal version task'],
                'features/release.md': [
                    'does not turn an authorized formal version task into item-by-item manual confirmation',
                    '`auto_local_ci` is enabled by default', '`auto_version_push` is enabled by default',
                    'On CI failure or insufficient evidence do not automatically push, tag or publish',
                    '`auto_version_push=disabled` overrides `release_policy=linked`',
                ],
                'features/ci.md': ['When `auto_local_ci` is disabled', 'follow `auto_version_push` in 13.2'],
                'features/updater.md': ['`auto_local_ci` and `auto_version_push` in 13.2', 'when disabled, follow that section'],
                'AGENTS.md': ['Ordinary development does not trigger a formal release'],
            },
            'zh-TW': {
                'RULES.md': ['屬性表目前值是執行依據', '不得逐項重複確認', '開關只控制已獲授權正式版本任務的執行步驟'],
                'features/release.md': [
                    '不把已獲授權的正式版本任務改成逐項手動確認', '`auto_local_ci` 預設啟用',
                    '`auto_version_push` 預設啟用', 'CI 失敗或證據不足時，不得自動推送、打標籤或發佈',
                    '`auto_version_push=disabled` 優先於 `release_policy=linked`',
                ],
                'features/ci.md': ['`auto_local_ci=disabled` 時不得自動執行本機 CI', '`auto_version_push` 執行'],
                'features/updater.md': ['`auto_local_ci` 與 `auto_version_push`', '關閉時遵守該節的證據或停止條件'],
                'AGENTS.md': ['一般開發不觸發正式發版'],
            },
            'es': {
                'RULES.md': ['El valor actual de esa tabla es la fuente de ejecución', 'sin volver a preguntar punto por punto', 'Los interruptores solo controlan pasos de ejecución de una tarea de versión formal autorizada'],
                'features/release.md': [
                    'No convierte una tarea de versión formal autorizada en confirmación manual paso a paso',
                    '`auto_local_ci` está activado por defecto', '`auto_version_push` está activado por defecto',
                    'Si la CI falla o falta evidencia, no hagas automáticamente push, etiqueta ni publicación',
                    '`auto_version_push=disabled` tiene prioridad sobre `release_policy=linked`',
                ],
                'features/ci.md': ['Si `auto_local_ci` está desactivado', 'sigue `auto_version_push` de 13.2'],
                'features/updater.md': ['`auto_local_ci` y `auto_version_push` de 13.2', 'si están desactivados respeta'],
                'AGENTS.md': ['El desarrollo ordinario no dispara un release formal'],
            },
            'ja': {
                'RULES.md': ['属性表の現在値を根拠とし', '項目ごとに再確認してはなりません', 'スイッチは承認済み正式バージョンタスクの実行手順だけを制御し'],
                'features/release.md': [
                    '承認済みの正式バージョンタスクを逐次手動確認に変えず', '`auto_local_ci` は既定で有効',
                    '`auto_version_push` は既定で有効', 'CI失敗や証拠不足時は自動push、タグ付け、公開を行わず',
                    '`auto_version_push=disabled` は `release_policy=linked` より優先します',
                ],
                'features/ci.md': ['`auto_local_ci=disabled` ならローカルCIを自動実行せず', '13.2節の `auto_version_push` に従う'],
                'features/updater.md': ['`auto_local_ci` と `auto_version_push` に従う', '無効なら同節の証拠または停止条件に従う'],
                'AGENTS.md': ['通常の開発では正式公開を起動しない'],
            },
        }
        for locale, files in anchors.items():
            with self.subTest(locale=locale):
                for rel, phrases in files.items():
                    text = (ROOT / 'languages' / locale / rel).read_text(encoding='utf-8')
                    for phrase in phrases:
                        self.assertIn(phrase, text, f'{locale}/{rel} lacks version automation anchor: {phrase}')

    def test_profiles(self):
        cases = [
            [],
            ['products/desktop', 'platforms/windows'],
            ['products/desktop', 'platforms/macos'],
            ['products/mobile', 'platforms/android'],
            ['products/mobile', 'platforms/ios'],
            ['products/website', 'features/seo'],
            ['products/mcp'],
            ['products/skill'],
            ['products/website', 'products/desktop', 'platforms/windows', 'platforms/macos'],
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
        frontend_evidence = {'features/frontend': {
            'kind': 'user_explicit',
            'basis': 'User explicitly confirmed excluding the optional frontend for this backend-only fixture.',
            'quote': 'I confirm: exclude the frontend from this backend-only fixture.',
            'confirmed': True,
        }}
        out, report = assemble(ROOT, MANIFEST, 'zh-CN', SOURCE, ['features/seo'],
                               ['features/frontend'], {}, frontend_evidence)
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
                for key in ('ui_base_language', 'ui_fallback_language',
                            'release_notes_base_language'):
                    self.assertEqual(report['properties'][key], 'pending')
                    language_row = next(line for line in out.decode('utf-8').splitlines()
                                        if line.startswith('| ' + rows[key] + ' | '))
                    language_fields = language_row.split('|')
                    self.assertEqual(language_fields[2].strip(), words['pending'])
                    self.assertEqual(language_fields[3].strip(), scopes[key])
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
                out, report = assemble(ROOT, MANIFEST, locale, SOURCE,
                                       ['products/desktop', 'platforms/windows'], [],
                                       {'ui_base_language': 'en', 'ui_fallback_language': 'en',
                                        'release_notes_base_language': 'en'})
                self.assertEqual(report['properties']['ui_base_language'], 'en')
                self.assertEqual(report['properties']['ui_fallback_language'], 'en')
                self.assertEqual(report['properties']['release_notes_base_language'], 'en')
                for key in ('ui_base_language', 'ui_fallback_language',
                            'release_notes_base_language'):
                    row = next(line for line in out.decode('utf-8').splitlines()
                               if line.startswith('| ' + rows[key] + ' | '))
                    self.assertEqual(row.split('|')[2].strip(), 'en')
                with self.assertRaises(ValueError):
                    assemble(ROOT, MANIFEST, locale, SOURCE,
                             ['products/desktop', 'platforms/windows'], [],
                             {'ui_base_language': 'not a tag'})
                with self.assertRaises(ValueError):
                    assemble(ROOT, MANIFEST, locale, SOURCE, ['products/mcp'], [],
                             {'ui_base_language': 'en'})
                with self.assertRaises(ValueError):
                    assemble(ROOT, MANIFEST, locale, SOURCE, ['products/mcp'], [],
                             {'release_notes': 'disabled', 'release_notes_base_language': 'en'})
        out, report = assemble(ROOT, MANIFEST, 'zh-CN', SOURCE,
                               ['products/desktop', 'platforms/windows'], [], {})
        self.assertEqual(report['properties']['new_tab'], 'pending')

    def test_omission_evidence_gate_and_default_desktop_modules(self):
        self.assertFalse(hasattr(assembler_module, 'EXPLICIT_EXCLUSION_MARKERS'))
        ambiguous_quotes = [
            'I do not know whether to include the updater.',
            'No problem adding the updater if you think it is needed.',
            '要不要安装器或自动更新我还没决定。',
            'I do not know whether to include the installer or automatic updater.',
        ]
        for locale in MANIFEST['locales']:
            with self.subTest(locale=locale):
                _, report = assemble(ROOT, MANIFEST, locale, SOURCE,
                                     ['products/desktop', 'platforms/windows'], [], {})
                for module in ('features/i18n', 'features/installer', 'features/updater'):
                    self.assertIn(module, report['modules'])
                # Generic initialization without a determined product stays valid.
                out, report = assemble(ROOT, MANIFEST, locale, SOURCE, [], [], {})
                self.assertEqual(report['modules'], MANIFEST['required'])
                self.assertEqual(report['properties']['product'], 'other')
                self.assertEqual(report['omission_evidence'], {})
                self.assertIn(b'"omission_evidence":{}', out)
                # Capability/platform modules cannot be selected without a product.
                for picks in (
                    ['platforms/windows'],
                    ['platforms/linux'],
                    ['features/build', 'features/security', 'platforms/linux'],
                    ['features/updater'],
                    ['features/frontend', 'features/build', 'features/security', 'platforms/windows'],
                ):
                    with self.subTest(locale=locale, productless=picks):
                        with self.assertRaises(ValueError):
                            assemble(ROOT, MANIFEST, locale, SOURCE, picks, [], {})
                        with self.assertRaises(ValueError):
                            assemble(ROOT, MANIFEST, locale, SOURCE, picks, [], {'product': 'other'})
                with self.assertRaises(ValueError):
                    assemble(ROOT, MANIFEST, locale, SOURCE,
                             ['products/desktop', 'platforms/windows'], ['features/i18n'],
                             {'ui_i18n': 'disabled'})
                # Self-attested applicability/platform-limit reasons are not authorization.
                for kind in ('applicability', 'platform_limit'):
                    with self.subTest(locale=locale, rejected_kind=kind):
                        with self.assertRaises(ValueError):
                            assemble(
                                ROOT, MANIFEST, locale, SOURCE,
                                ['products/desktop', 'platforms/windows'], ['features/i18n'],
                                {'ui_i18n': 'disabled'},
                                {'features/i18n': {
                                    'kind': kind,
                                    'basis': 'Pretend this module is inapplicable.',
                                    'quote': 'The project does not need this module.',
                                    'confirmed': True,
                                }})
                # Meaningless one-character basis is rejected by structure/length.
                with self.assertRaises(ValueError):
                    assemble(
                        ROOT, MANIFEST, locale, SOURCE,
                        ['products/desktop', 'platforms/windows'], ['features/i18n'],
                        {'ui_i18n': 'disabled'},
                        {'features/i18n': {
                            'kind': 'user_explicit',
                            'basis': 'x',
                            'quote': 'Do not include multilingual UI in this project.',
                            'confirmed': True,
                        }})
                # The old keyword-era attestation lacks confirmed=true; those quotes
                # are not accepted as authorization here. Semantic judgment remains
                # with the AI/human review, not this structural program.
                for quote in ambiguous_quotes:
                    with self.subTest(locale=locale, ambiguous=quote):
                        with self.assertRaises(ValueError):
                            assemble(
                                ROOT, MANIFEST, locale, SOURCE,
                                ['products/desktop', 'platforms/windows'], ['features/updater'],
                                {'updater': 'disabled'},
                                {'features/updater': {
                                    'kind': 'user_explicit',
                                    'basis': 'Explicit confirmation of excluding the updater is required.',
                                    'quote': quote,
                                }})
                explicit = {'features/i18n': {
                    'kind': 'user_explicit',
                    'basis': 'User explicitly confirmed excluding localized product UI after explanation.',
                    'quote': 'I explicitly confirm: exclude localized product UI from this project.',
                    'confirmed': True,
                }}
                out, report = assemble(ROOT, MANIFEST, locale, SOURCE,
                                       ['products/desktop', 'platforms/windows'],
                                       ['features/i18n'], {'ui_i18n': 'disabled'}, explicit)
                self.assertNotIn('features/i18n', report['modules'])
                self.assertEqual(report['omission_evidence'], explicit)
                self.assertIn(b'"omission_evidence":', out)
                updater_evidence = {'features/updater': {
                    'kind': 'user_explicit',
                    'basis': 'User explicitly confirmed excluding the updater after reviewing its impact.',
                    'quote': 'I explicitly confirm: omit the updater from this desktop project.',
                    'confirmed': True,
                }}
                _, report = assemble(ROOT, MANIFEST, locale, SOURCE,
                                     ['products/desktop', 'platforms/windows'],
                                     ['features/updater'], {'updater': 'disabled'},
                                     updater_evidence)
                self.assertNotIn('features/updater', report['modules'])
                self.assertEqual(report['omission_evidence'], updater_evidence)
                # Omitting a module outside the selected product defaults is rejected.
                with self.assertRaises(ValueError):
                    assemble(ROOT, MANIFEST, locale, SOURCE,
                             ['products/mcp'], ['features/updater'], {}, updater_evidence)

    def test_bcp47_language_tag_validation(self):
        valid = [
            'en', 'en-US', 'zh-Hant-TW', 'es-419', 'de-CH-1901',
            'sl-rozaj-biske', 'en-US-u-ca-gregory', 'en-a-bbb-x-a-ccc',
            'en-x-private', 'x-private', 'i-klingon', 'en-GB-oed',
            'zh-min-nan',
            # BCP 47 allows a 5-8 alphanumeric variant, so this is well-formed
            # syntax even though it is not an IANA-registered variant.
            'en-12345678',
            # No arbitrary total-length cap and multiple valid extensions.
            'en-12345678-23456789-u-ca-gregory-co-phonebk-x-private',
            # Syntax is validated, not registry membership.
            'zz-ZZ',
        ]
        invalid = [
            'en-a', 'en-1', 'en-a-foo-a-bar', 'en-a-foo-A-bar', 'en-',
            'en--US', 'en-u', 'en-x', 'x', 'en-a-b', 'en-123456789',
            'en-abcdefghi', '123', 'en_US', 'en-US-', 'en-u-ca-u-nu',
            'i-unknown', 'en-a-123456789',
            # Validity, beyond the ABNF: variants and extension singletons
            # cannot repeat (case-insensitive).
            'de-DE-1901-1901', 'en-rozaj-rozaj', 'en-rozaj-ROZAJ',
            'en-a-bbb-A-ccc',
        ]
        for tag in valid:
            with self.subTest(valid_tag=tag):
                self.assertTrue(valid_language_tag(tag))
        for tag in invalid:
            with self.subTest(invalid_tag=tag):
                self.assertFalse(valid_language_tag(tag))
        for locale in MANIFEST['locales']:
            with self.subTest(locale=locale):
                for tag in ('en-12345678', 'zh-Hant-TW', 'en-US-u-ca-gregory',
                            'en-12345678-23456789-u-ca-gregory-co-phonebk-x-private'):
                    _, report = assemble(ROOT, MANIFEST, locale, SOURCE,
                                         ['products/desktop', 'platforms/windows'], [],
                                         {'ui_base_language': tag})
                    self.assertEqual(report['properties']['ui_base_language'], tag)
                for tag in ('en-a', 'en-1', 'en-a-foo-a-bar'):
                    with self.assertRaises(ValueError):
                        assemble(ROOT, MANIFEST, locale, SOURCE,
                                 ['products/desktop', 'platforms/windows'], [],
                                 {'ui_base_language': tag})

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
                     'help_omit_evidence', 'help_properties', 'help_output',
                     'help_verify', 'help_help')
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

    def test_audit_regression_rule_anchors(self):
        anchors = {
            'zh-CN': [
                ('RULES.md', '简单版、首版、MVP、小型软件或先做一点等范围描述不构成省略默认模块的授权'),
                ('RULES.md', '程序只校验结构、所选产品的可选默认闭包和确认声明是否存在，不能证明用户原文真实性或语义授权'),
                ('RULES.md', '歧义、反问、未决定或条件式回答必须先询问用户，不得伪造确认'),
                ('RULES.md', '混合项目可多选'),
                ('RULES.md', '每次接受新的实际开发任务'),
                ('RULES.md', '包括 CLI、MCP、插件等产品关键词'),
                ('RULES.md', '规则、代码地图、功能地图、todo、内部设计文档等开发者内部文档统一使用选定工作语言'),
                ('RULES.md', 'ui_base_language'),
                ('RULES.md', 'release_notes_base_language'),
                ('features/i18n.md', '产品界面基准语言与回退语言由'),
                ('features/i18n.md', '不自行假定中文'),
                ('features/readme.md', 'README 顶部展示区的项目标题、简介及实际采用的徽章统一居中'),
                ('features/readme.md', '内容变更先更新约定基准'),
                ('features/readme.md', '各语言顶部语言导航统一居中'),
                ('features/release.md', '发布说明国际化默认保留完整五语能力'),
                ('features/release.md', '默认发布目标与客户端更新源为当前项目 GitHub Releases'),
                ('features/installer.md', '安装成功后可靠记录实际安装位置'),
                ('features/updater.md', '默认更新源为当前项目 GitHub 仓库的 GitHub Releases'),
                ('features/updater.md', '“下载”按钮才变为“安装”按钮'),
                ('features/updater.md', '下载完成不自动打开安装器、不自动退出软件、不自动执行安装'),
                ('features/updater.md', '不将安装包提交到 Git 源码历史'),
                ('products/desktop.md', '仅用占位按钮、虚假实现、文档代替'),
                ('platforms/windows.md', r'D:\Program Files (x86)\<软件名>'),
                ('platforms/windows.md', '盘符下拉菜单'),
                ('platforms/windows.md', r'E:\MyApps\Example'),
                ('platforms/windows.md', '“启动软件”复选框'),
                ('platforms/windows.md', '注册表、安装器记录、实际可执行文件位置'),
                ('platforms/windows.md', '多个安装实例'),
                ('features/readme.md', '正文正常左对齐'),
                ('platforms/windows.md', '停止相关服务或硬件控制并恢复正常安全状态'),
                ('platforms/windows.md', '并支持正常卸载'),
                ('features/updater.md', '稳定版本安装包'),
                ('features/updater.md', '区分更新包签名与系统代码签名'),
                ('RULES.md', '安装路径、语言配置、发布/更新渠道及授权设置同样保留'),
                ('features/release.md', '开发者可配置其他可信发布和更新渠道'),
                ('products/desktop.md', '适合长期驻留的产品提供系统托盘（平台支持时）、单实例运行和安全退出'),
                ('products/desktop.md', '退出或升级前保存状态、停止后台工作并释放资源'),
                ('products/desktop.md', '后台隐藏时避免持续渲染或无必要轮询'),
                ('platforms/windows.md', '不得以强杀进程替代正常退出'),
                ('features/updater.md', '适合项目技术栈的可信发布/更新来源'),
            ],
            'en': [
                ('RULES.md', 'are not authorization to omit defaults'),
                ('RULES.md', "the program validates only structure, the selected products' optional-default closure and presence of the confirmation declaration, and cannot prove quote authenticity or semantic authorization"),
                ('RULES.md', 'Ambiguous, rhetorical, undecided or conditional replies require asking the user first; never fabricate confirmation'),
                ('RULES.md', 'multiple types are allowed'),
                ('RULES.md', 'On every new actual development task'),
                ('RULES.md', 'including product keywords such as CLI, MCP or plugin'),
                ('RULES.md', 'Rules, code maps, flow maps, todo and internal design documents use the selected developer working language'),
                ('RULES.md', 'ui_base_language'),
                ('RULES.md', 'release_notes_base_language'),
                ('features/i18n.md', 'Product UI base and fallback languages are recorded by'),
                ('features/i18n.md', 'do not assume Chinese'),
                ('features/readme.md', 'Center the README hero display area'),
                ('features/readme.md', 'When the base content changes'),
                ('features/readme.md', 'center each language navigation'),
                ('features/release.md', 'Release notes localization retains the full five-language capability'),
                ('features/release.md', 'The default release target and client update source are the current project\'s GitHub Releases'),
                ('features/installer.md', 'After installation, reliably record the actual install location'),
                ('features/updater.md', 'The default update source is the current project\'s GitHub repository GitHub Releases'),
                ('features/updater.md', 'only then the Download button becomes Install'),
                ('features/updater.md', 'After download, do not automatically open the installer, exit the software or run installation'),
                ('features/updater.md', 'never commit installers to Git history'),
                ('products/desktop.md', 'substitute placeholder buttons, fake implementations or documentation only'),
                ('platforms/windows.md', r'D:\Program Files (x86)\<software name>'),
                ('platforms/windows.md', 'drive-letter drop-down'),
                ('platforms/windows.md', r'E:\MyApps\Example'),
                ('platforms/windows.md', '"Launch software" checkbox'),
                ('platforms/windows.md', 'registry, installer records and actual executable location'),
                ('platforms/windows.md', 'multiple installations, conflicting records'),
                ('features/readme.md', 'keep body content left-aligned'),
                ('platforms/windows.md', 'stop related services or hardware control and restore a safe state'),
                ('platforms/windows.md', 'support normal uninstall'),
                ('features/updater.md', 'stable installer'),
                ('features/updater.md', 'distinguishing update-package signatures from system code signing'),
                ('RULES.md', 'installation paths, language configuration, release/update channels and authorization settings are also preserved'),
                ('features/release.md', 'the developer may configure other trusted release and update channels'),
                ('products/desktop.md', 'Long-running products provide a system tray where supported'),
                ('products/desktop.md', 'save state, stop background work and release resources before exit or upgrade'),
                ('products/desktop.md', 'Avoid continuous rendering or unnecessary polling when hidden'),
                ('platforms/windows.md', 'never replace normal exit with forced process termination'),
                ('features/updater.md', "trusted release/update sources suited to the project's technology stack"),
            ],
            'zh-TW': [
                ('RULES.md', '簡單版、首版、MVP、小型軟體或先做一點等範圍描述不構成省略預設模組的授權'),
                ('RULES.md', '程式只校驗結構、所選產品的可選預設閉包和確認聲明是否存在，不能證明使用者原文真實性或語義授權'),
                ('RULES.md', '歧義、反問、未決定或條件式回答必須先詢問使用者，不得偽造確認'),
                ('RULES.md', '混合可複選'),
                ('RULES.md', '每次接受新的實際開發任務'),
                ('RULES.md', '包括 CLI、MCP、外掛等產品關鍵詞'),
                ('RULES.md', '規則、程式碼地圖、功能地圖、todo、內部設計文件等開發者內部文件統一使用選定工作語言'),
                ('RULES.md', 'ui_base_language'),
                ('RULES.md', 'release_notes_base_language'),
                ('features/i18n.md', '產品介面基準語言與回退語言由'),
                ('features/i18n.md', '不自行假定中文'),
                ('features/readme.md', 'README 頂部展示區的專案標題、簡介及實際採用的徽章統一置中'),
                ('features/readme.md', '內容變更先更新約定基準'),
                ('features/readme.md', '各語言頂部語言導覽統一置中'),
                ('features/release.md', '發布說明國際化預設保留完整五語能力'),
                ('features/release.md', '預設發布目標與用戶端更新來源為目前專案 GitHub Releases'),
                ('features/installer.md', '安裝成功後可靠記錄實際安裝位置'),
                ('features/updater.md', '預設更新來源為目前專案 GitHub 儲存庫的 GitHub Releases'),
                ('features/updater.md', '「下載」按鈕才變成「安裝」按鈕'),
                ('features/updater.md', '下載完成不自動開啟安裝器、不自動結束軟體、不自動執行安裝'),
                ('features/updater.md', '不將安裝包提交到 Git 原始碼歷史'),
                ('products/desktop.md', '僅用佔位按鈕、虛假實作、文件代替'),
                ('platforms/windows.md', r'D:\Program Files (x86)\<軟體名稱>'),
                ('platforms/windows.md', '磁碟機下拉選單'),
                ('platforms/windows.md', r'E:\MyApps\Example'),
                ('platforms/windows.md', '「啟動軟體」核取方塊'),
                ('platforms/windows.md', '登錄檔、安裝器記錄、實際可執行檔位置'),
                ('platforms/windows.md', '多個安裝實例'),
                ('features/readme.md', '正文正常靠左對齊'),
                ('platforms/windows.md', '停止相關服務或硬體控制並恢復正常安全狀態'),
                ('platforms/windows.md', '支援正常解除安裝'),
                ('features/updater.md', '穩定版本安裝包'),
                ('features/updater.md', '區分更新包簽章與系統程式碼簽章'),
                ('RULES.md', '安裝路徑、語言設定、發布/更新管道及授權設定同樣保留'),
                ('features/release.md', '開發者可設定其他可信發布和更新管道'),
                ('products/desktop.md', '適合長期常駐的產品提供系統匣（平台支援時）、單一執行個體與安全結束'),
                ('products/desktop.md', '退出或升級前保存狀態、停止背景工作並釋放資源'),
                ('products/desktop.md', '隱藏時避免持續繪製或不必要輪詢'),
                ('platforms/windows.md', '不得以強制終止程序替代正常結束'),
                ('features/updater.md', '適合專案技術堆疊的可信發布/更新來源'),
            ],
            'es': [
                ('RULES.md', 'no autorizan a omitir valores predeterminados'),
                ('RULES.md', 'el programa solo valida la estructura, el cierre de valores predeterminados opcionales de los productos seleccionados y la presencia de la declaración de confirmación, y no puede probar la autenticidad de la cita ni la autorización semántica'),
                ('RULES.md', 'Las respuestas ambiguas, retóricas, indecisas o condicionales exigen preguntar primero al usuario; nunca fabriques confirmación'),
                ('RULES.md', 'se permiten varios tipos'),
                ('RULES.md', 'En cada nueva tarea real de desarrollo'),
                ('RULES.md', 'incluidos términos de producto como CLI, MCP o plugin'),
                ('RULES.md', 'documentos de diseño interno usan el idioma de trabajo elegido'),
                ('RULES.md', 'ui_base_language'),
                ('RULES.md', 'release_notes_base_language'),
                ('features/i18n.md', 'Los idiomas base y de reserva de la interfaz de producto se registran en'),
                ('features/i18n.md', 'no asumas chino'),
                ('features/readme.md', 'Centra el área principal del README'),
                ('features/readme.md', 'Cuando cambie el contenido base'),
                ('features/readme.md', 'centra la navegación superior de cada idioma'),
                ('features/release.md', 'Las notas de release conservan por defecto la capacidad completa de cinco idiomas'),
                ('features/release.md', 'El destino de release y la fuente de actualización del cliente predeterminados son GitHub Releases del proyecto actual'),
                ('features/installer.md', 'Tras instalar, registra de forma fiable la ubicación real'),
                ('features/updater.md', 'La fuente de actualización predeterminada son los GitHub Releases del repositorio GitHub del proyecto actual'),
                ('features/updater.md', 'el botón Descargar solo entonces cambia a Instalar'),
                ('features/updater.md', 'Al terminar la descarga no se abre automáticamente el instalador'),
                ('features/updater.md', 'sin commitearlos al historial Git'),
                ('products/desktop.md', 'sustituyas por botones de relleno, implementaciones falsas o solo documentación'),
                ('platforms/windows.md', r'D:\Program Files (x86)\<nombre del software>'),
                ('platforms/windows.md', 'menú desplegable'),
                ('platforms/windows.md', r'E:\MyApps\Example'),
                ('platforms/windows.md', 'casilla «Iniciar software»'),
                ('platforms/windows.md', 'registro, los registros del instalador y la ubicación real del ejecutable'),
                ('platforms/windows.md', 'varias instalaciones, registros en conflicto'),
                ('features/readme.md', 'mantén el cuerpo alineado a la izquierda'),
                ('platforms/windows.md', 'detén los servicios o el control de hardware relacionado y restaura un estado seguro'),
                ('platforms/windows.md', 'admiten una desinstalación normal'),
                ('features/updater.md', 'instalador de versión estable'),
                ('features/updater.md', 'distinguiendo las firmas del paquete de actualización de la firma de código del sistema'),
                ('RULES.md', 'rutas de instalación, la configuración de idioma, los canales de release/actualización y la configuración de autorización'),
                ('features/release.md', 'el desarrollador puede configurar otros canales de release y actualización confiables'),
                ('products/desktop.md', 'Las aplicaciones residentes ofrecen bandeja cuando se admite'),
                ('products/desktop.md', 'guarda estado, detén tareas y libera recursos antes de cerrar o actualizar'),
                ('products/desktop.md', 'Evita renderizado continuo y sondeo innecesario en segundo plano'),
                ('platforms/windows.md', 'no sustituyas el cierre normal por la terminación forzada de procesos'),
                ('features/updater.md', 'fuentes de publicación/actualización confiables adecuadas a la tecnología del proyecto'),
            ],
            'ja': [
                ('RULES.md', '既定モジュール省略の承認にならない'),
                ('RULES.md', 'プログラムが検証できるのは構造、選択製品の任意既定クロージャ、確認申告の有無だけで、原文の真正性や意味的承認は証明できない'),
                ('RULES.md', '曖昧、反語的、未決定、条件付きの回答はまず利用者に確認し、確認を捏造'),
                ('RULES.md', '複合は複数可'),
                ('RULES.md', '新しい実際の開発タスクを受け入れるたびに'),
                ('RULES.md', 'CLI、MCP、プラグインなどの製品キーワード'),
                ('RULES.md', 'ルール、コードマップ、フローマップ、todo、内部設計文書などの開発者向け内部文書'),
                ('RULES.md', 'ui_base_language'),
                ('RULES.md', 'release_notes_base_language'),
                ('features/i18n.md', '製品UIの基準言語とフォールバック言語は'),
                ('features/i18n.md', '中国語を前提にしない'),
                ('features/readme.md', 'README の上部表示領域（プロジェクト名、紹介、実際に採用したバッジ）は中央揃え'),
                ('features/readme.md', '基準内容を変更するときは先に合意した基準を更新'),
                ('features/readme.md', '各言語の上部ナビゲーションを中央揃え'),
                ('features/release.md', '多言語リリース説明は既定で完全な5言語能力を保持'),
                ('features/release.md', '既定のリリース先とクライアントの更新元は現在のプロジェクトの GitHub Releases'),
                ('features/installer.md', 'インストール成功後は実際のインストール位置'),
                ('features/updater.md', '既定の更新元は現在のプロジェクトの GitHub リポジトリの GitHub Releases'),
                ('features/updater.md', 'その後だけ「ダウンロード」ボタンが「インストール」へ変わる'),
                ('features/updater.md', 'ダウンロード完了でインストーラーを自動起動せず、ソフトを自動終了せず、インストールを自動実行しない'),
                ('features/updater.md', 'GitHub Release Assets'),
                ('products/desktop.md', '飾りボタン・偽実装・文書だけで代替したりしてはならない'),
                ('platforms/windows.md', r'D:\Program Files (x86)\<ソフトウェア名>'),
                ('platforms/windows.md', 'ドライブ文字ドロップダウン'),
                ('platforms/windows.md', r'E:\MyApps\Example'),
                ('platforms/windows.md', '「ソフトウェアを起動」チェックボックス'),
                ('platforms/windows.md', 'レジストリ、インストーラーの記録、実行ファイルの実際の場所'),
                ('platforms/windows.md', '複数インストール、記録の競合'),
                ('features/readme.md', '本文は通常の左揃え'),
                ('platforms/windows.md', '関連サービスまたはハードウェア制御を停止して安全な状態に復元'),
                ('platforms/windows.md', '通常のアンインストールにも対応'),
                ('features/updater.md', '安定版インストーラー'),
                ('features/updater.md', '更新パッケージ署名とシステムコード署名を区別'),
                ('RULES.md', 'インストールパス、言語設定、リリース/更新チャネル、承認設定も保持'),
                ('features/release.md', '開発者は他の信頼できるリリース・更新チャネルを設定でき'),
                ('products/desktop.md', '常駐製品は対応環境でトレイ、単一起動、安全な終了を提供する'),
                ('products/desktop.md', '終了・更新前に状態保存、処理停止、資源解放を行い'),
                ('products/desktop.md', '非表示時の継続描画や不要なポーリングを避ける'),
                ('platforms/windows.md', '強制終了を通常終了の代わりにしない'),
                ('features/updater.md', 'プロジェクトの技術スタックに適した他の信頼できる配布・更新元'),
            ],
        }
        additional = {
            'zh-CN': [
                ('RULES.md', '安装模块不等于功能完成；实际开发还须按第1.4节'),
                ('RULES.md', '默认安装的桌面软件必须实际实现适用的安装、升级、卸载和软件内检测更新'),
                ('RULES.md', '不得以没有正式发布授权、仓库私有、尚无 GitHub Release 或未配置真实更新源为理由省略'),
                ('RULES.md', '不得仅凭规则已安装、计划、复选框、文件存在或 AI 自称判定完成'),
                ('RULES.md', '该清理与是否排除 features/updater 或其他模块无关'),
                ('products/desktop.md', '必须实际实现适用的安装、升级、卸载及软件内检测更新功能'),
                ('features/installer.md', '可安装产品必须提供实际可用的安装器构建配置'),
                ('features/updater.md', '软件内更新是默认必须实现的用户功能'),
                ('features/readme.md', '清理与是否排除 features/updater 或其他模块无关'),
                ('features/readme.md', '提交后核对本地 HEAD 提交树'),
            ],
            'en': [
                ('RULES.md', 'Installing modules does not complete a feature; actual development must implement applicable defaults'),
                ('RULES.md', 'Default installable desktop software must actually implement applicable installation, upgrade, uninstall and in-app update checks'),
                ('RULES.md', 'Never omit the installer, uninstall or in-app update because there is no formal release authorization'),
                ('RULES.md', 'never judge completion from installed rules, plans, checkboxes, file presence or an AI claim alone'),
                ('RULES.md', 'This cleanup is independent of excluding features/updater or any other module'),
                ('products/desktop.md', 'must actually implement applicable installation, upgrades, uninstall and in-app update checks'),
                ('features/installer.md', 'Installable products must provide a usable installer build configuration'),
                ('features/updater.md', 'In-app updates are a default user-facing feature that must be implemented'),
                ('features/readme.md', 'Cleanup is independent of excluding features/updater or any other module'),
                ('features/readme.md', 'after committing, verify the local HEAD commit tree'),
            ],
            'zh-TW': [
                ('RULES.md', '安裝模組不等於功能完成；實際開發還須依第1.4節'),
                ('RULES.md', '預設安裝的桌面軟體必須實際實作適用的安裝、升級、解除安裝及軟體內檢測更新'),
                ('RULES.md', '不得以沒有正式發布授權、倉庫私有、尚無 GitHub Release 或未設定真實更新來源為理由省略'),
                ('RULES.md', '不得僅憑規則已安裝、計畫、核取方塊、檔案存在或 AI 自稱判定完成'),
                ('RULES.md', '該清理與是否排除 features/updater 或其他模組無關'),
                ('products/desktop.md', '必須實際實作適用的安裝、升級、解除安裝及軟體內檢測更新功能'),
                ('features/installer.md', '可安裝產品必須提供實際可用的安裝器建置設定'),
                ('features/updater.md', '軟體內更新是預設必須實作的使用者功能'),
                ('features/readme.md', '清理與是否排除 features/updater 或其他模組無關'),
                ('features/readme.md', '提交後核對本機 HEAD 提交樹'),
            ],
            'es': [
                ('RULES.md', 'Instalar módulos no completa una función; el desarrollo real debe llevar las funciones predeterminadas aplicables'),
                ('RULES.md', 'El software de escritorio instalable predeterminado debe implementar realmente la instalación, actualización, desinstalación y comprobación de actualizaciones'),
                ('RULES.md', 'Nunca omitas el instalador, la desinstalación o la actualización dentro de la aplicación porque no haya autorización de release formal'),
                ('RULES.md', 'nunca juzgues la finalización solo por reglas instaladas, planes, casillas, presencia de archivos o afirmación de la IA'),
                ('RULES.md', 'Esta limpieza es independiente de excluir features/updater o cualquier otro módulo'),
                ('products/desktop.md', 'debe implementar realmente la instalación, actualización, desinstalación y comprobación de actualizaciones aplicables'),
                ('features/installer.md', 'Los productos instalables deben proporcionar una configuración de compilación de instalador utilizable'),
                ('features/updater.md', 'La actualización dentro de la aplicación es una función predeterminada para el usuario que debe implementarse'),
                ('features/readme.md', 'La limpieza es independiente de excluir features/updater o cualquier otro módulo'),
                ('features/readme.md', 'después del commit, verifica el árbol del commit HEAD local'),
            ],
            'ja': [
                ('RULES.md', 'モジュール導入は機能完成ではない。実際の開発では1.4節に従い'),
                ('RULES.md', '既定のインストール可能デスクトップソフトは、適用されるインストール、アップグレード、アンインストール、ソフト内更新確認'),
                ('RULES.md', '正式リリース承認がない、リポジトリが非公開、GitHub Release がまだない、実際の更新元が未設定、という理由でインストーラー、アンインストール、ソフト内更新を省略してはならない'),
                ('RULES.md', 'ルール導入済み、計画、チェックボックス、ファイル存在、AI の自称だけで完了と判定してはならない'),
                ('RULES.md', 'この整理は features/updater その他のモジュールを除外したかどうかに関係しません'),
                ('products/desktop.md', '適用されるインストール、アップグレード、アンインストール、ソフト内更新確認（設定またはバージョン情報の実際の入口と現実の状態遷移を含む）を実際に実装し'),
                ('features/installer.md', 'インストール可能な製品は、実際に使えるインストーラーのビルド設定を提供し'),
                ('features/updater.md', 'ソフト内更新は既定で実装すべき利用者向け機能であり'),
                ('features/readme.md', 'この掃除は features/updater その他のモジュールを除外したかどうかに関係しない'),
                ('features/readme.md', 'コミット後にローカル HEAD のコミットツリー'),
            ],
        }
        for locale, items in additional.items():
            anchors[locale].extend(items)
        for locale, items in anchors.items():
            for rel, needle in items:
                with self.subTest(locale=locale, path=rel, needle=needle):
                    text = (ROOT / 'languages' / locale / rel).read_text(encoding='utf-8')
                    self.assertIn(needle, text)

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
            evidence = folder / 'omission-evidence.json'
            evidence.write_text(json.dumps({'features/updater': {
                'kind': 'user_explicit',
                'basis': 'User explicitly confirmed excluding automatic updates for this test project.',
                'quote': 'I explicitly confirm: do not include automatic updates in this version.',
                'confirmed': True,
            }}), encoding='utf-8')
            command = [sys.executable, str(ROOT / 'bootstrap/assemble.py'), '--locale', 'en',
                       '--source', SOURCE, '--select', 'products/desktop',
                       '--omit', 'features/updater', '--omit-evidence', str(evidence),
                       '--properties', str(properties)]
            missing = subprocess.run(command[:command.index('--omit-evidence')] + command[command.index('--properties'):],
                                     capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(missing.returncode, 1)
            result = subprocess.run(command + ['--output', str(path)], capture_output=True,
                                    text=True, encoding='utf-8')
            self.assertEqual(result.returncode, 0)
            report = json.loads(result.stdout)
            self.assertNotIn('features/updater', report['modules'])
            self.assertEqual(report['properties']['readme'], 'partial')
            self.assertIn('omission_evidence', report)
            self.assertEqual(report['omission_evidence']['features/updater']['kind'],
                             'user_explicit')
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
                ('RULES.md', '仅用户只要求初始化且尚未确定产品时，允许以空模块集和通用规则完成初始化'),
                ('RULES.md', '不新建无实际用途的目录'),
                ('RULES.md', '不提前生成登录、支付或任何特定业务模块'),
                ('RULES.md', '保留用户文件、设计目录及其占位文件'),
                ('RULES.md', '每次接受新的实际开发任务'),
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
                ('RULES.md', '规则、代码地图、功能地图、todo、内部设计文档等开发者内部文档统一使用选定工作语言'),
                ('features/i18n.md', '本模块仅决定面向终端用户的产品界面语言'),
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
                ('RULES.md', 'Only when the user requested initialization alone and no product is determined may the empty module set and common rules complete generic initialization'),
                ('RULES.md', 'Do not create directories without real use.'),
                ('RULES.md', 'never pre-create login, payments or any other business-specific module'),
                ('RULES.md', 'preserve user files, design directories and their placeholder files'),
                ('RULES.md', 'On every new actual development task'),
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
                ('platforms/windows.md', 'installer wizard uses this fixed order'),
                ('RULES.md', 'by default generate only the selected-language README.md'),
                ('RULES.md', 'Rules, code maps, flow maps, todo and internal design documents use the selected developer working language'),
                ('features/i18n.md', 'This module governs only the product UI languages for end users'),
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
                ('RULES.md', 'puede completarse la inicialización genérica con el conjunto vacío de módulos y reglas comunes'),
                ('RULES.md', 'No crees directorios sin uso real.'),
                ('RULES.md', 'no precrees autenticación, pagos ni módulos concretos.'),
                ('RULES.md', 'Conserva archivos del usuario, directorios de diseño y sus archivos de marcador'),
                ('RULES.md', 'En cada nueva tarea real de desarrollo'),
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
                ('platforms/windows.md', 'sigue este orden fijo'),
                ('platforms/windows.md', 'si ninguna es utilizable'),
                ('RULES.md', 'por defecto genera solo README.md en el idioma seleccionado'),
                ('RULES.md', 'Las reglas, los mapas de código y flujo, el todo y los documentos de diseño interno usan el idioma de trabajo elegido por el desarrollador'),
                ('features/i18n.md', 'Este módulo rige solo los idiomas de la interfaz de producto para usuarios finales'),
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
                ('RULES.md', '空のモジュール集合と共通ルールで汎用初期化を完了'),
                ('RULES.md', '実用途のないディレクトリを作らない'),
                ('RULES.md', 'ログイン、決済等の特定機能モジュールを事前作成しない'),
                ('RULES.md', '利用者ファイル、設計ディレクトリとそのプレースホルダーファイルを保持'),
                ('RULES.md', '新しい実際の開発タスクを受け入れるたびに'),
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
                ('platforms/windows.md', 'インストーラーは固定順序'),
                ('RULES.md', '既定では選択言語の README.md のみ生成'),
                ('RULES.md', 'ルール、コードマップ、フローマップ、todo、内部設計文書などの開発者向け内部文書'),
                ('features/i18n.md', '本モジュールはエンドユーザー向け製品UIの言語だけを定め'),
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
                ('RULES.md', '僅使用者只要求初始化且尚未確定產品時，允許以空模組集合和通用規則完成初始化'),
                ('RULES.md', '不建無用途目錄'),
                ('RULES.md', '不預建登入、付款或任何特定功能模組'),
                ('RULES.md', '保留使用者檔案、設計目錄及其佔位檔案'),
                ('RULES.md', '每次接受新的實際開發任務'),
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
                ('platforms/windows.md', '安裝精靈固定順序'),
                ('platforms/windows.md', '預設沿用該位置'),
                ('RULES.md', '預設只產生所選語言的 README.md'),
                ('RULES.md', '規則、程式碼地圖、功能地圖、todo、內部設計文件等開發者內部文件統一使用選定工作語言'),
                ('features/i18n.md', '本模組僅決定面向終端使用者的產品介面語言'),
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
