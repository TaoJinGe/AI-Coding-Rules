#!/usr/bin/env python3
"""Deterministic, read-only-by-default rule assembler. Python 3.8+, stdlib only."""
import hashlib
import json
from pathlib import Path
import re
import sys


DEFAULT_LOCALE = 'en'
MANIFEST_LOAD_ERROR = {
    'zh-CN': '组装被阻止：无法读取或解析 bootstrap/manifest.json',
    'en': 'Assembly blocked: cannot read or parse bootstrap/manifest.json',
    'zh-TW': '組裝被阻止：無法讀取或解析 bootstrap/manifest.json',
    'es': 'Ensamblaje bloqueado: no se puede leer o analizar bootstrap/manifest.json',
    'ja': '組立を阻止しました：bootstrap/manifest.json を読み込めないか解析できません',
}
FALLBACK_MESSAGES = {
    'path_outside': 'path outside template: {rel}',
    'modified_source': 'modified or invalid source: {rel}',
    'missing_final_newline': 'missing final newline: {rel}',
    'unknown_module': 'unknown module: {detail}',
    'cannot_omit_required': 'cannot omit required or explicitly selected module',
    'omitted_dependency': 'omitted dependency: {detail}',
    'unknown_manifest_module': 'unknown manifest module',
}
VALUE_OPTIONS = ('locale', 'source', 'properties', 'output', 'verify', 'omit-evidence')
LIST_OPTIONS = ('select', 'omit')
HELP_OPTIONS = (
    ('--locale <locale>', 'help_locale'),
    ('--source <commit>', 'help_source'),
    ('--select <ID...>', 'help_select'),
    ('--omit <ID...>', 'help_omit'),
    ('--omit-evidence <file>', 'help_omit_evidence'),
    ('--properties <file>', 'help_properties'),
    ('--output <file>', 'help_output'),
    ('--verify <file>', 'help_verify'),
    ('-h, --help', 'help_help'),
)


class UsageError(Exception):
    pass


def messages_for(manifest, locale):
    locales = manifest.get('locales', {})
    if locale in locales:
        return locales[locale]['messages']
    return locales[DEFAULT_LOCALE]['messages']


def find_requested_locale(argv):
    requested = None
    index = 0
    while index < len(argv):
        token = argv[index]
        if token == '--locale' and index + 1 < len(argv):
            requested = argv[index + 1]
            index += 2
            continue
        if token.startswith('--locale='):
            requested = token.split('=', 1)[1]
        index += 1
    return requested


def parse_cli(argv, messages):
    options = {'select': [], 'omit': []}
    index = 0
    while index < len(argv):
        token = argv[index]
        if token in ('-h', '--help'):
            return None
        if not token.startswith('--'):
            if token.startswith('-'):
                raise UsageError(messages['unknown_option'].format(option=token))
            raise UsageError(messages['unexpected_argument'].format(argument=token))
        name, separator, value = token.partition('=')
        key = name[2:]
        if key in VALUE_OPTIONS:
            if separator:
                options[key] = value
                index += 1
            else:
                if index + 1 >= len(argv) or argv[index + 1].startswith('--'):
                    raise UsageError(messages['missing_option_value'].format(option=name))
                options[key] = argv[index + 1]
                index += 2
        elif key in LIST_OPTIONS:
            values = []
            if separator:
                if value:
                    values.append(value)
                index += 1
            else:
                index += 1
                while index < len(argv) and not argv[index].startswith('--'):
                    values.append(argv[index])
                    index += 1
            options[key] = values
        else:
            raise UsageError(messages['unknown_option'].format(option=name))
    missing = ['--' + key for key in ('locale', 'source') if key not in options]
    if missing:
        raise UsageError(messages['missing_required'].format(options=', '.join(missing)))
    if 'output' in options and 'verify' in options:
        raise UsageError(messages['mutually_exclusive'].format(first='--output', second='--verify'))
    return options


def help_text(messages):
    lines = [messages['usage'], '', messages['description'], '', messages['options_heading']]
    for label, key in HELP_OPTIONS:
        lines.append('  %-24s %s' % (label, messages[key]))
    return '\n'.join(lines)


def configure_output():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def blob_hash(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()


def read_checked(root, rel, expected, messages=None):
    messages = messages or FALLBACK_MESSAGES
    p = root / rel
    if root.resolve() not in p.resolve().parents:
        raise ValueError(messages['path_outside'].format(rel=rel))
    data = p.read_bytes()
    if blob_hash(data) != expected:
        canonical = data.replace(b'\r\n', b'\n')
        if blob_hash(canonical) != expected:
            raise ValueError(messages['modified_source'].format(rel=rel))
        data = canonical
    data.decode('utf-8')
    if not data.endswith(b'\n'):
        raise ValueError(messages['missing_final_newline'].format(rel=rel))
    return data


def choose(manifest, selected, omitted, messages=None):
    messages = messages or FALLBACK_MESSAGES
    order = manifest['order']
    known, selected, omitted = set(order), set(selected), set(omitted)
    if (selected | omitted) - known:
        raise ValueError(messages['unknown_module'].format(
            detail=', '.join(sorted((selected | omitted) - known))))
    mandatory = set(manifest['required'])
    if (mandatory | selected) & omitted:
        raise ValueError(messages['cannot_omit_required'])
    chosen = mandatory | selected
    expanded = set()
    while True:
        changed = False
        # Defaults apply to every chosen product, including a product added as
        # another module's dependency. An explicitly omitted default stays out.
        for item in list(chosen):
            if item in expanded:
                continue
            expanded.add(item)
            for default in manifest['defaults'].get(item, []):
                if default not in omitted and default not in chosen:
                    chosen.add(default)
                    changed = True
        dependencies = {dep for item in chosen for dep in manifest['dependencies'].get(item, [])}
        if dependencies & omitted:
            raise ValueError(messages['omitted_dependency'].format(
                detail=', '.join(sorted(dependencies & omitted))))
        if not dependencies <= chosen:
            chosen |= dependencies
            changed = True
        if not changed:
            break
    if chosen - known:
        raise ValueError(messages['unknown_manifest_module'])
    return [item for item in order if item in chosen]


def valid_area(value):
    return (
        isinstance(value, str)
        and bool(value.strip())
        and len(value.strip()) <= 120
        and not any(ch in value for ch in '|\r\n\u2028\u2029')
        and not any(ord(ch) < 32 for ch in value)
    )


def valid_auth_details(value):
    if not isinstance(value, str):
        return False
    value = value.strip()
    return (
        bool(value)
        and len(value) <= 300
        and not any(ch in value for ch in '|\r\n\u2028\u2029')
        and not any(ord(ch) < 32 for ch in value)
    )


LANGUAGE_KEYS = {'ui_base_language', 'ui_fallback_language', 'release_notes_base_language'}
OMISSION_EVIDENCE_KINDS = {'user_explicit', 'applicability', 'platform_limit'}
EXPLICIT_EXCLUSION_MARKERS = (
    '不要', '不需', '不用', '不含', '不包含', '不提供', '不安装', '不启用', '不加',
    '排除', '移除', '去掉', '禁用', '停用', '关闭', '省略', '无需', '無需', '無',
    '不包含', '不提供', '不安裝', '不啟用', '排除', '移除', '去掉', '停用', '關閉',
    '省略', 'なし', '無し', '除く', '除外', '無効', '使わない', '入れない',
    '含まない', 'いらない', '不要です', 'sin ', 'no ', 'excluir', 'omitir',
    'eliminar', 'desactivar', 'no incluir', 'no añadir', 'no agregar', 'evitar',
    'not ', 'without', 'exclude', 'omit', 'remove', 'disable', 'skip', "don't",
    'do not', 'dont', 'never',
)


def valid_language_tag(value):
    return (
        isinstance(value, str)
        and bool(value)
        and len(value) <= 35
        and re.fullmatch(r'[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*', value) is not None
    )


def validate_omission_evidence(manifest, omitted, evidence, messages):
    omitted_set = set(omitted)
    if not omitted_set:
        if evidence not in (None, {}):
            raise ValueError(messages['omission_evidence_extra'].format(
                detail=', '.join(sorted(evidence))))
        return {}
    if evidence is None:
        raise ValueError(messages['omission_evidence_required'].format(
            detail=', '.join(sorted(omitted_set))))
    if not isinstance(evidence, dict):
        raise ValueError(messages['invalid_omission_evidence'])
    missing = omitted_set - set(evidence)
    extra = set(evidence) - omitted_set
    if missing:
        raise ValueError(messages['omission_evidence_required'].format(
            detail=', '.join(sorted(missing))))
    if extra:
        raise ValueError(messages['omission_evidence_extra'].format(
            detail=', '.join(sorted(extra))))
    cleaned = {}
    for module in sorted(omitted_set):
        item = evidence[module]
        if not isinstance(item, dict):
            raise ValueError(messages['invalid_omission_evidence'])
        kind = item.get('kind')
        if kind not in OMISSION_EVIDENCE_KINDS:
            raise ValueError(messages['omission_evidence_kind'].format(
                key=module, detail=repr(kind)))
        allowed = {'kind', 'basis', 'quote'} if kind == 'user_explicit' else {'kind', 'basis'}
        if set(item) != allowed:
            raise ValueError(messages['invalid_omission_evidence'])
        if not valid_auth_details(item.get('basis')):
            raise ValueError(messages['invalid_omission_basis'].format(key=module))
        entry = {'kind': kind, 'basis': item['basis'].strip()}
        if kind == 'user_explicit':
            quote = item.get('quote')
            if not valid_auth_details(quote):
                raise ValueError(messages['invalid_omission_quote'].format(key=module))
            if not any(marker in quote.casefold() for marker in EXPLICIT_EXCLUSION_MARKERS):
                raise ValueError(messages['omission_quote_not_explicit'].format(key=module))
            entry['quote'] = quote.strip()
        cleaned[module] = entry
    return cleaned


def fill_properties(core, manifest, locale, chosen, requested):
    locale_spec = manifest['locales'][locale]
    labels = locale_spec['rows']
    words = locale_spec['values']
    scopes = locale_spec.get('scopes', {})
    messages = locale_spec['messages']
    allowed = {'seo', 'new_tab', 'readme', 'installer', 'updater', 'ui_i18n',
               'release_notes', 'ci', 'product', 'areas', 'git_commit_auth',
               'git_push_auth', 'release_auth', 'release_policy'} | LANGUAGE_KEYS
    if not isinstance(requested, dict) or set(requested) - allowed:
        raise ValueError(messages['unknown_property_or_non_object'])
    auth_keys = {'git_commit_auth', 'git_push_auth', 'release_auth'}
    flags = {'seo': 'features/seo', 'installer': 'features/installer', 'updater': 'features/updater', 'ui_i18n': 'features/i18n'}
    statuses = {k: ('enabled' if v in chosen else 'not_applicable') for k, v in flags.items()}
    statuses.update(
        readme='disabled',
        release_notes='enabled',
        new_tab=('pending' if 'features/frontend' in chosen else 'not_applicable'),
        ci='local_first',
        git_commit_auth='unauthorized',
        git_push_auth='unauthorized',
        release_auth='unauthorized',
        release_policy='manual',
        ui_base_language='pending',
        ui_fallback_language='pending',
        release_notes_base_language='pending',
    )
    auth_details = {}
    for key in auth_keys & set(requested):
        raw = requested[key]
        if isinstance(raw, str):
            if raw not in {'unauthorized', 'one_time'}:
                raise ValueError(messages['invalid_auth_mode'].format(key=key))
            statuses[key] = raw
        elif isinstance(raw, dict):
            if set(raw) != {'mode', 'details'} or raw.get('mode') != 'standing':
                raise ValueError(messages['invalid_auth_object'].format(key=key))
            if not valid_auth_details(raw.get('details')):
                raise ValueError(messages['invalid_auth_details'].format(key=key))
            statuses[key] = 'standing'
            auth_details[key] = raw['details'].strip()
        else:
            raise ValueError(messages['invalid_auth_property'].format(key=key))
    if 'release_policy' in requested:
        policy = requested['release_policy']
        if not isinstance(policy, str) or policy not in {'manual', 'linked'}:
            raise ValueError(messages['invalid_release_policy'])
        statuses['release_policy'] = policy
    if statuses['release_policy'] == 'linked' and statuses['release_auth'] != 'standing':
        raise ValueError(messages['linked_requires_standing'])
    areas = requested.get('areas', {})
    if not isinstance(areas, dict):
        raise ValueError(messages['areas_must_be_object'])
    status_keys = set(statuses)
    if set(areas) - status_keys:
        raise ValueError(messages['area_unknown_property'].format(
            detail=', '.join(sorted(set(areas) - status_keys))))
    for k, v in requested.items():
        if k in {'areas', 'product'} or k in auth_keys or k == 'release_policy':
            continue
        if k in LANGUAGE_KEYS:
            continue
        valid = {'local_first', 'pending'} if k == 'ci' else {'enabled', 'disabled', 'pending', 'not_applicable', 'partial'}
        if not isinstance(v, str) or v not in valid:
            raise ValueError(messages['invalid_property'].format(key=k))
        if k in flags and v in {'enabled', 'partial'} and flags[k] not in chosen:
            raise ValueError(messages['enabled_missing_module'].format(key=k))
        if k in flags and v in {'disabled', 'not_applicable'} and flags[k] in chosen:
            raise ValueError(messages['disabled_still_selects'].format(key=k))
        if k == 'new_tab' and v in {'enabled', 'partial'} and 'features/frontend' not in chosen:
            raise ValueError(messages['enabled_missing_module'].format(key='new_tab'))
        statuses[k] = v
    for k in LANGUAGE_KEYS:
        if k not in requested:
            continue
        value = requested[k]
        if not isinstance(value, str) or (
                value != 'pending' and not valid_language_tag(value)):
            raise ValueError(messages['invalid_language_tag'].format(key=k))
        if value != 'pending':
            if k in {'ui_base_language', 'ui_fallback_language'} and 'features/i18n' not in chosen:
                raise ValueError(messages['language_requires_ui'].format(key=k))
            if k == 'release_notes_base_language' and statuses['release_notes'] not in {'enabled', 'partial'}:
                raise ValueError(messages['language_requires_release_notes'].format(key=k))
        statuses[k] = value
    if 'product' in requested:
        if requested['product'] != 'other':
            raise ValueError(messages['product_only_other'])
        statuses['product'] = 'other'
    elif not any(x.startswith('products/') for x in chosen):
        statuses['product'] = 'other'
    cleaned_areas = {}
    for k, area in areas.items():
        if not valid_area(area):
            raise ValueError(messages['invalid_area'].format(key=k))
        if statuses[k] != 'partial':
            raise ValueError(messages['area_without_partial'].format(key=k))
        cleaned_areas[k] = area.strip()
    for k, v in statuses.items():
        if v == 'partial' and k not in cleaned_areas:
            raise ValueError(messages['partial_missing_area'].format(key=k))
    product_parts = [locale_spec['product_labels'][item]
                     for item in chosen if item.startswith('products/')]
    if statuses.get('product') == 'other':
        product_parts.append(words.get('other', words['pending']))
    platform_parts = [locale_spec['platform_labels'][item]
                      for item in chosen if item.startswith('platforms/')]
    separator = locale_spec.get('list_separator', ', ')
    values = {}
    for k, v in statuses.items():
        if k == 'product':
            continue
        if k in LANGUAGE_KEYS:
            values[k] = words[v] if v == 'pending' else v
        elif k in auth_keys and v == 'standing':
            values[k] = words['standing_auth'].format(details=auth_details[k])
        else:
            values[k] = words[v]
    values.update(
        product=separator.join(product_parts) or words.get('other', words['pending']),
        platform=separator.join(platform_parts) or words['pending'],
        modules=', '.join(chosen),
    )
    lines = core.decode('utf-8').splitlines(keepends=True)
    for key, value in values.items():
        prefix = '| ' + labels[key] + ' | '
        hits = [i for i, line in enumerate(lines) if line.startswith(prefix)]
        if len(hits) != 1:
            raise ValueError(messages['missing_property_row'].format(key=key))
        i = hits[0]
        fields = lines[i].split('|')
        if len(fields) != 5:
            raise ValueError(messages['invalid_property_row'].format(key=key))
        fields[2] = ' ' + value + ' '
        if key in cleaned_areas:
            fields[3] = ' ' + cleaned_areas[key] + ' '
        elif key in scopes:
            fields[3] = ' ' + scopes[key] + ' '
        lines[i] = '|'.join(fields)
    return ''.join(lines).encode('utf-8'), statuses, cleaned_areas, auth_details


def provenance_json(meta):
    """Serialize provenance without raw angle brackets inside the HTML comment."""
    encoded = json.dumps(meta, ensure_ascii=True, sort_keys=True, separators=(',', ':'))
    return encoded.replace('<', '\\u003c').replace('>', '\\u003e')


def assemble(root, manifest, locale, source, selected, omitted, properties,
             omission_evidence=None):
    messages = messages_for(manifest, locale)
    if not re.fullmatch(r'[0-9a-f]{40}', source) or source == '0' * 40:
        raise ValueError(messages['invalid_source'])
    if locale not in manifest['locales']:
        raise ValueError(messages['unsupported_locale'])
    cleaned_evidence = validate_omission_evidence(
        manifest, omitted, omission_evidence, messages)
    chosen = choose(manifest, selected, omitted, messages)
    hashes = manifest['locales'][locale]['blobs']
    prefix = 'languages/' + locale + '/'
    entry = read_checked(root, prefix + 'AGENTS.md', hashes['AGENTS.md'], messages)
    original = read_checked(root, prefix + 'RULES.md', hashes['RULES.md'], messages)
    core, statuses, areas, auth_details = fill_properties(original, manifest, locale, chosen, properties)
    parts = [core]
    evidence = {'AGENTS.md': digest(entry), 'RULES.md': digest(original)}
    for item in chosen:
        name = item + '.md'
        data = read_checked(root, prefix + name, hashes[name], messages)
        parts.append(data)
        evidence[name] = digest(data)
    meta = {'source': source, 'locale': locale, 'selected': sorted(set(selected)), 'omitted': sorted(set(omitted)), 'modules': chosen, 'properties': statuses, 'areas': areas, 'auth_details': auth_details, 'omission_evidence': cleaned_evidence, 'source_sha256': evidence}
    payload = b'\n'.join(parts) + b'\n<!-- AI-Coding-Rules provenance: ' + provenance_json(meta).encode('ascii') + b' -->\n'
    return payload, dict(meta, output_sha256=digest(payload), output_bytes=len(payload))


def main():
    configure_output()
    argv = sys.argv[1:]
    root = Path(__file__).resolve().parent.parent
    requested = find_requested_locale(argv)
    try:
        manifest = json.loads((root / 'bootstrap/manifest.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        print(MANIFEST_LOAD_ERROR.get(requested, MANIFEST_LOAD_ERROR[DEFAULT_LOCALE]), file=sys.stderr)
        return 1
    messages = messages_for(manifest, requested)
    try:
        options = parse_cli(argv, messages)
    except UsageError as exc:
        print(messages['usage'], file=sys.stderr)
        print(messages['cli_error_prefix'] + str(exc), file=sys.stderr)
        return 2
    if options is None:
        print(help_text(messages))
        return 0
    locale = options['locale']
    messages = messages_for(manifest, locale)
    try:
        if 'properties' in options:
            try:
                props = json.loads(Path(options['properties']).read_text(encoding='utf-8-sig'))
            except json.JSONDecodeError as exc:
                raise ValueError(messages['invalid_properties_json'].format(
                    lineno=exc.lineno, colno=exc.colno))
        else:
            props = {}
        evidence = None
        if 'omit-evidence' in options:
            try:
                evidence = json.loads(Path(options['omit-evidence']).read_text(encoding='utf-8-sig'))
            except json.JSONDecodeError as exc:
                raise ValueError(messages['invalid_omission_evidence_json'].format(
                    lineno=exc.lineno, colno=exc.colno))
        payload, report = assemble(root, manifest, locale, options['source'],
                                   options.get('select', []), options.get('omit', []),
                                   props, evidence)
        if 'output' in options:
            with Path(options['output']).open('xb') as f:
                f.write(payload)
        if 'verify' in options and Path(options['verify']).read_bytes() != payload:
            raise ValueError(messages['verify_mismatch'])
        print(json.dumps(report, ensure_ascii=True, indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(messages['error_prefix'] + str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
