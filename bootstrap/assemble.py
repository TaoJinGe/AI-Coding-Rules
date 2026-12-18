#!/usr/bin/env python3
"""Deterministic, read-only-by-default rule assembler. Python 3.8+, stdlib only."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys


def digest(data):
    return hashlib.sha256(data).hexdigest()


def blob_hash(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()


def read_checked(root, rel, expected):
    p = root / rel
    if root.resolve() not in p.resolve().parents:
        raise ValueError('path outside template: ' + rel)
    data = p.read_bytes()
    if blob_hash(data) != expected:
        canonical = data.replace(b'\r\n', b'\n')
        if blob_hash(canonical) != expected:
            raise ValueError('modified or invalid source: ' + rel)
        data = canonical
    data.decode('utf-8')
    if not data.endswith(b'\n'):
        raise ValueError('missing final newline: ' + rel)
    return data


def choose(manifest, selected, omitted):
    order = manifest['order']
    known, selected, omitted = set(order), set(selected), set(omitted)
    if (selected | omitted) - known:
        raise ValueError('unknown module: ' + ', '.join(sorted((selected | omitted) - known)))
    mandatory = set(manifest['required'])
    if (mandatory | selected) & omitted:
        raise ValueError('cannot omit required or explicitly selected module')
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
            raise ValueError('omitted dependency: ' + ', '.join(sorted(dependencies & omitted)))
        if not dependencies <= chosen:
            chosen |= dependencies
            changed = True
        if not changed:
            break
    if chosen - known:
        raise ValueError('unknown manifest module')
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


def fill_properties(core, manifest, locale, chosen, requested):
    labels = manifest['locales'][locale]['rows']
    words = manifest['locales'][locale]['values']
    scopes = manifest['locales'][locale].get('scopes', {})
    allowed = {'seo', 'new_tab', 'readme', 'installer', 'updater', 'ui_i18n',
               'release_notes', 'ci', 'product', 'areas', 'git_commit_auth',
               'git_push_auth', 'release_auth', 'release_policy'}
    if not isinstance(requested, dict) or set(requested) - allowed:
        raise ValueError('unknown property or non-object property input')
    auth_keys = {'git_commit_auth', 'git_push_auth', 'release_auth'}
    flags = {'seo': 'features/seo', 'installer': 'features/installer', 'updater': 'features/updater', 'ui_i18n': 'features/i18n'}
    statuses = {k: ('enabled' if v in chosen else 'not_applicable') for k, v in flags.items()}
    statuses.update(
        readme='enabled',
        release_notes='enabled',
        new_tab=('pending' if 'features/frontend' in chosen else 'not_applicable'),
        ci='local_first',
        git_commit_auth='unauthorized',
        git_push_auth='unauthorized',
        release_auth='unauthorized',
        release_policy='manual',
    )
    auth_details = {}
    for key in auth_keys & set(requested):
        raw = requested[key]
        if isinstance(raw, str):
            if raw not in {'unauthorized', 'one_time'}:
                raise ValueError('invalid authorization mode: ' + key)
            statuses[key] = raw
        elif isinstance(raw, dict):
            if set(raw) != {'mode', 'details'} or raw.get('mode') != 'standing':
                raise ValueError('invalid authorization object: ' + key)
            if not valid_auth_details(raw.get('details')):
                raise ValueError('invalid authorization details: ' + key)
            statuses[key] = 'standing'
            auth_details[key] = raw['details'].strip()
        else:
            raise ValueError('invalid authorization property: ' + key)
    if 'release_policy' in requested:
        policy = requested['release_policy']
        if not isinstance(policy, str) or policy not in {'manual', 'linked'}:
            raise ValueError('invalid release policy')
        statuses['release_policy'] = policy
    if statuses['release_policy'] == 'linked' and statuses['release_auth'] != 'standing':
        raise ValueError('linked release policy requires standing release authorization')
    areas = requested.get('areas', {})
    if not isinstance(areas, dict):
        raise ValueError('areas must be an object')
    status_keys = set(statuses)
    if set(areas) - status_keys:
        raise ValueError('area for unknown or unsupported property: ' + ', '.join(sorted(set(areas) - status_keys)))
    for k, v in requested.items():
        if k in {'areas', 'product'} or k in auth_keys or k == 'release_policy':
            continue
        valid = {'local_first', 'pending'} if k == 'ci' else {'enabled', 'disabled', 'pending', 'not_applicable', 'partial'}
        if not isinstance(v, str) or v not in valid:
            raise ValueError('invalid property: ' + k)
        if k in flags and v in {'enabled', 'partial'} and flags[k] not in chosen:
            raise ValueError('enabled property missing module: ' + k)
        if k in flags and v in {'disabled', 'not_applicable'} and flags[k] in chosen:
            raise ValueError('disabled property still selects module: ' + k)
        if k == 'new_tab' and v in {'enabled', 'partial'} and 'features/frontend' not in chosen:
            raise ValueError('enabled property missing module: new_tab')
        statuses[k] = v
    if 'product' in requested:
        if requested['product'] != 'other':
            raise ValueError('product property supports only other')
        statuses['product'] = 'other'
    elif not any(x.startswith('products/') for x in chosen):
        statuses['product'] = 'other'
    cleaned_areas = {}
    for k, area in areas.items():
        if not valid_area(area):
            raise ValueError('invalid area: ' + k)
        if statuses[k] != 'partial':
            raise ValueError('area without partial property: ' + k)
        cleaned_areas[k] = area.strip()
    for k, v in statuses.items():
        if v == 'partial' and k not in cleaned_areas:
            raise ValueError('partial property missing area: ' + k)
    types = [x.split('/')[1] for x in chosen if x.startswith('products/')]
    platforms = [x.split('/')[1] for x in chosen if x.startswith('platforms/')]
    product_parts = list(types)
    if statuses.get('product') == 'other':
        product_parts.append(words.get('other', words['pending']))
    values = {
        k: (
            words['standing_auth'].format(details=auth_details[k])
            if k in auth_keys and v == 'standing' else words[v]
        )
        for k, v in statuses.items() if k != 'product'
    }
    values.update(
        product=', '.join(product_parts) or words.get('other', words['pending']),
        platform=', '.join(platforms) or words['pending'],
        modules=', '.join(chosen),
    )
    lines = core.decode('utf-8').splitlines(keepends=True)
    for key, value in values.items():
        prefix = '| ' + labels[key] + ' | '
        hits = [i for i, line in enumerate(lines) if line.startswith(prefix)]
        if len(hits) != 1:
            raise ValueError('missing/duplicate property row: ' + key)
        i = hits[0]
        fields = lines[i].split('|')
        if len(fields) != 5:
            raise ValueError('invalid property row: ' + key)
        fields[2] = ' ' + value + ' '
        if key in {'product', 'platform'} and value != words['pending']:
            fields[3] = ' ' + value + ' '
        elif key in cleaned_areas:
            fields[3] = ' ' + cleaned_areas[key] + ' '
        elif key in scopes:
            fields[3] = ' ' + scopes[key] + ' '
        lines[i] = '|'.join(fields)
    return ''.join(lines).encode('utf-8'), statuses, cleaned_areas, auth_details


def assemble(root, manifest, locale, source, selected, omitted, properties):
    if not re.fullmatch(r'[0-9a-f]{40}', source) or source == '0' * 40:
        raise ValueError('source must be an exact 40-character upstream commit, not a placeholder')
    if locale not in manifest['locales']:
        raise ValueError('unsupported locale')
    chosen = choose(manifest, selected, omitted)
    hashes = manifest['locales'][locale]['blobs']
    prefix = 'languages/' + locale + '/'
    entry = read_checked(root, prefix + 'AGENTS.md', hashes['AGENTS.md'])
    original = read_checked(root, prefix + 'RULES.md', hashes['RULES.md'])
    core, statuses, areas, auth_details = fill_properties(original, manifest, locale, chosen, properties)
    parts = [core]
    evidence = {'AGENTS.md': digest(entry), 'RULES.md': digest(original)}
    for item in chosen:
        name = item + '.md'
        data = read_checked(root, prefix + name, hashes[name])
        parts.append(data)
        evidence[name] = digest(data)
    meta = {'source': source, 'locale': locale, 'selected': sorted(set(selected)), 'omitted': sorted(set(omitted)), 'modules': chosen, 'properties': statuses, 'areas': areas, 'auth_details': auth_details, 'source_sha256': evidence}
    payload = b'\n'.join(parts) + b'\n<!-- AI-Coding-Rules provenance: ' + json.dumps(meta, ensure_ascii=True, sort_keys=True, separators=(',', ':')).encode('ascii') + b' -->\n'
    return payload, dict(meta, output_sha256=digest(payload), output_bytes=len(payload))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--locale', required=True)
    parser.add_argument('--source', required=True)
    parser.add_argument('--select', nargs='*', default=[])
    parser.add_argument('--omit', nargs='*', default=[])
    parser.add_argument('--properties', type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--output', type=Path)
    group.add_argument('--verify', type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    try:
        manifest = json.loads((root / 'bootstrap/manifest.json').read_text(encoding='utf-8'))
        props = json.loads(args.properties.read_text(encoding='utf-8-sig')) if args.properties else {}
        payload, report = assemble(root, manifest, args.locale, args.source, args.select, args.omit, props)
        if args.output:
            with args.output.open('xb') as f:
                f.write(payload)
        if args.verify and args.verify.read_bytes() != payload:
            raise ValueError('assembled candidate differs from verified deterministic output')
        print(json.dumps(report, ensure_ascii=True, indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print('Assembly blocked: ' + str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
