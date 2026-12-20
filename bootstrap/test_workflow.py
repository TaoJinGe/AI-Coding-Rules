#!/usr/bin/env python3
"""Permanent initialization and upgrade regression tests for AI Coding Rules v2.6.

The tests use temporary projects and local bare remotes only.  They do not touch
GitHub, the upstream template checkout, or the external validation directories.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parent.parent
MANIFEST = json.loads((ROOT / 'bootstrap/manifest.json').read_text(encoding='utf-8'))
VERSION = MANIFEST['version']
SYNTHETIC_VERSION = 'v2.7'
README_ORDER = ['zh-CN', 'en', 'zh-TW', 'es', 'ja']
README_FILES = {
    'zh-CN': 'README.md',
    'en': 'README.en.md',
    'zh-TW': 'README.zh-TW.md',
    'es': 'README.es.md',
    'ja': 'README.ja.md',
}
LANG_LABEL = {
    'zh-CN': '简体中文',
    'en': 'English',
    'zh-TW': '繁體中文',
    'es': 'Español',
    'ja': '日本語',
}
BASELINE_V25 = '4b056849be900cc173a9557720b3114931385bfb'
SECRET_PATTERNS = [
    re.compile(r'ghp_[A-Za-z0-9]{20,}'),
    re.compile(r'github_pat_[A-Za-z0-9_]{20,}'),
    re.compile(r'AKIA[0-9A-Z]{16}'),
    re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
    re.compile(r'(?i)(?:password|passwd|secret|api[_-]?key|access[_-]?token)\s*[:=]\s*["\'][^"\']{8,}["\']'),
]


def run(args, cwd=None, check=True):
    proc = subprocess.run(
        [str(item) for item in args], cwd=cwd, capture_output=True, text=True,
        encoding='utf-8', errors='replace')
    if check and proc.returncode:
        raise RuntimeError(
            'command failed (%s): %s\nstdout:\n%s\nstderr:\n%s'
            % (proc.returncode, ' '.join(str(item) for item in args),
               proc.stdout, proc.stderr))
    return proc


def run_bytes(args, cwd=None, check=True):
    proc = subprocess.run([str(item) for item in args], cwd=cwd, capture_output=True)
    if check and proc.returncode:
        raise RuntimeError(
            'command failed (%s): %s\nstderr:\n%s'
            % (proc.returncode, ' '.join(str(item) for item in args),
               proc.stderr.decode('utf-8', 'replace')))
    return proc


def git(project, *args, check=True):
    return run(['git', '-C', project, *args], check=check)


def git_out(project, *args, check=True):
    return git(project, *args, check=check).stdout.strip()


def git_show(commit, path):
    return run_bytes(['git', '-C', ROOT, 'show', commit + ':' + path]).stdout


def project_show(project, commit, path):
    return run_bytes(['git', '-C', project, 'show', commit + ':' + path]).stdout


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='\n') as handle:
        handle.write(text)


def write_bytes(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def blob_hash(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()


def file_blob(path):
    return blob_hash(path.read_bytes())


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def tree_of(project, rev):
    result = {}
    for line in git_out(project, 'ls-tree', '-r', rev).splitlines():
        meta, path = line.split('\t', 1)
        result[path] = meta.split()[2]
    return result


def remove_tree(path):
    path = Path(path)
    if not path.exists():
        return
    def onerror(function, target, exc_info):
        os.chmod(target, stat.S_IWRITE)
        function(target)
    shutil.rmtree(path, onerror=onerror)


def head_commit():
    result = subprocess.run(
        ['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError('workflow tests require a Git checkout')
    return result.stdout.strip()


def current_source_tree():
    return tree_of(ROOT, SOURCE)


SOURCE = head_commit()
SOURCE_TREE = current_source_tree()


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def extract_template(destination):
    destination.mkdir(parents=True, exist_ok=True)
    archive = destination.parent / (destination.name + '-template.zip')
    if archive.exists():
        archive.unlink()
    run(['git', '-C', ROOT, 'archive', '--format=zip', '-o', archive, SOURCE])
    with zipfile.ZipFile(archive) as package:
        package.extractall(destination)
    archive.unlink()
    for path in destination.rglob('*'):
        if path.is_file():
            data = path.read_bytes()
            if b'\r\n' in data:
                path.write_bytes(data.replace(b'\r\n', b'\n'))


def initialize_git(project, message):
    run(['git', 'init', '-b', 'main', project])
    git(project, 'config', 'user.name', 'AI Rules Workflow Tests')
    git(project, 'config', 'user.email', 'workflow@example.invalid')
    git(project, 'config', 'core.autocrlf', 'false')
    git(project, 'config', 'commit.gpgsign', 'false')
    git(project, 'add', '-A')
    git(project, 'commit', '-m', message)
    return git_out(project, 'rev-parse', 'HEAD')


def create_bare(project, bare):
    if bare.exists():
        remove_tree(bare)
    run(['git', 'init', '--bare', '-b', 'main', bare])
    git(project, 'remote', 'add', 'origin', bare.as_posix())
    git(project, 'push', '-u', 'origin', 'main')


def write_todo(project, scenario, stage, report, record):
    locale = scenario['locale']
    mode = scenario['mode']
    local_only = mode in ('local_only_remote', 'local_only_no_remote')
    if stage == 'archived':
        remote_status = 'skipped: local-only' if local_only else 'pending remote verification'
    else:
        remote_status = 'pending'
    lines = [
        '# 001 Template initialization',
        '',
        '- Locale: ' + locale,
        '- Rules version: ' + MANIFEST['version'],
        '- Trusted template baseline: ' + record['baseline'],
        '- Upstream source commit: ' + SOURCE,
        '- Target remote / default branch: ' + (str(record['remote']) if record['remote'] else 'N/A') + ' / main',
        '- Starting commit: ' + record['baseline'],
        '- Authorization scope: one-time template initialization; no business development.',
        '- Module selection: ' + (', '.join(scenario['select']) or 'none'),
        '- Omitted modules: ' + (', '.join(scenario['omit']) or 'none'),
        '- Properties: ' + json.dumps(scenario['properties'], ensure_ascii=False, sort_keys=True),
        '- Candidate SHA-256: ' + (report['output_sha256'] if report else 'pending'),
        '- Local validation: ' + ('passed' if stage == 'archived' else 'pending'),
        '- Remote status: ' + remote_status,
        '- Completion criterion: local checks pass; where applicable, the initialization commit '
        'that introduced this archive exists on the specified remote default branch.',
        '- Status: ' + ('archived' if stage == 'archived' else 'in progress'),
    ]
    if scenario.get('user_files') or scenario.get('modify_files'):
        preserved = sorted(set(scenario.get('user_files', {})) | set(scenario.get('modify_files', {})))
        lines.append('- Preserved user/modified files: ' + ', '.join(preserved))
    if scenario.get('trigger'):
        lines.append('- Trigger: ' + scenario['trigger'])
    text = '\n'.join(lines) + '\n'
    active = project / 'docs/todo/001-template-initialization.md'
    completed = project / 'docs/todo/completed/001-template-initialization.md'
    if stage == 'archived':
        if active.exists():
            active.unlink()
        write_text(completed, text)
    else:
        completed.parent.mkdir(parents=True, exist_ok=True)
        if completed.exists():
            completed.unlink()
        write_text(active, text)


def assembler_command(project, locale, select, omit, properties_path, source,
                      output=None, verify=None):
    args = [
        sys.executable, '-B', 'bootstrap/assemble.py', '--locale', locale,
        '--source', source, '--select', *select,
    ]
    if omit:
        args += ['--omit', *omit]
    if properties_path:
        args += ['--properties', str(properties_path)]
    if output:
        args += ['--output', str(output)]
    if verify:
        args += ['--verify', str(verify)]
    return args


def command_string(locale, select, omit, properties, source):
    command = 'python bootstrap/assemble.py --locale %s --source %s --select %s' % (
        locale, source, ' '.join(select))
    if omit:
        command += ' --omit ' + ' '.join(omit)
    if properties:
        command += ' --properties <properties.json>'
    return command


def prepare_candidate(project, root, name, locale, select, omit, properties, source):
    folder = root / 'candidates' / name
    folder.mkdir(parents=True, exist_ok=True)
    props_path = folder / 'properties.json'
    write_text(props_path, json.dumps(properties, ensure_ascii=False, sort_keys=True) + '\n')
    candidate = folder / 'rules.md'
    base = assembler_command(project, locale, select, omit, props_path, source)
    plan = json.loads(run(base, cwd=project).stdout)
    written = json.loads(run(base + ['--output', str(candidate)], cwd=project).stdout)
    verified = json.loads(run(base + ['--verify', str(candidate)], cwd=project).stdout)
    check(plan['output_sha256'] == written['output_sha256'] == verified['output_sha256'],
          'assembler plan/output/verify digest mismatch')
    check(sha256(candidate.read_bytes()) == plan['output_sha256'],
          'candidate bytes do not match reported SHA-256')
    return candidate, verified


def readme_text(project_name, locale, selected):
    navigation = ' · '.join(LANG_LABEL[item] for item in README_ORDER if item in selected)
    return '# %s\n\n%s\n\nDisposable project initialized by workflow tests; no application features are implemented.\n' % (
        project_name, navigation)


def install_readmes(project, scenario):
    selected = set(scenario['readme_locales'])
    removed = []
    preserved = []
    for locale in README_ORDER:
        rel = README_FILES[locale]
        path = project / rel
        is_template = rel in SOURCE_TREE and path.exists() and file_blob(path) == SOURCE_TREE[rel]
        if locale in selected:
            if path.exists() and not is_template:
                preserved.append(rel)
                continue
            write_text(path, readme_text(scenario['project_name'], locale, selected))
        elif path.exists():
            if is_template:
                path.unlink()
                removed.append(rel)
            else:
                preserved.append(rel)
    return removed, preserved


def remove_empty_dirs(project, top):
    root = project / top
    if not root.exists():
        return
    for directory in sorted((path for path in root.rglob('*') if path.is_dir()),
                            key=lambda path: len(path.parts), reverse=True):
        try:
            directory.rmdir()
        except OSError:
            pass
    try:
        root.rmdir()
    except OSError:
        pass


def cleanup_template(project, locale):
    keep = {'languages/' + locale + '/AGENTS.md'}
    removed = []
    preserved = []
    for top in ('languages', 'bootstrap'):
        root = project / top
        if not root.exists():
            continue
        for path in sorted(root.rglob('*')):
            if not path.is_file():
                continue
            rel = path.relative_to(project).as_posix()
            if rel in keep:
                continue
            if rel in SOURCE_TREE and file_blob(path) == SOURCE_TREE[rel]:
                path.unlink()
                removed.append(rel)
            else:
                preserved.append(rel)
        remove_empty_dirs(project, top)
    return removed, preserved


def install_root_agents(project, locale):
    source = project / 'languages' / locale / 'AGENTS.md'
    check(source.exists(), 'selected language AGENTS.md is missing')
    data = source.read_bytes()
    check(blob_hash(data) == MANIFEST['locales'][locale]['blobs']['AGENTS.md'],
          'selected language AGENTS.md does not match the manifest')
    write_bytes(project / 'AGENTS.md', data)
    source.unlink()
    remove_empty_dirs(project, 'languages')
    remove_empty_dirs(project, 'bootstrap')
    return data


def secret_scan(project):
    matches = []
    for path in project.rglob('*'):
        if not path.is_file() or '.git' in path.parts:
            continue
        try:
            text = path.read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError):
            continue
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                matches.append(path.relative_to(project).as_posix())
                break
    return matches


def leftover_template_files(project):
    left = []
    for top in ('languages', 'bootstrap'):
        root = project / top
        if not root.exists():
            continue
        for path in root.rglob('*'):
            if not path.is_file():
                continue
            rel = path.relative_to(project).as_posix()
            if rel in SOURCE_TREE and file_blob(path) == SOURCE_TREE[rel]:
                left.append(rel)
    return sorted(left)


def unmodified_readme_copy(project, locale):
    rel = README_FILES[locale]
    path = project / rel
    return rel in SOURCE_TREE and path.exists() and file_blob(path) == SOURCE_TREE[rel]


def verify_remote(project, scenario, candidate, agents_bytes, record):
    remote = record['remote']
    local_head = git_out(project, 'rev-parse', 'HEAD')
    remote_head = run(['git', '--git-dir', remote, 'rev-parse', 'refs/heads/main']).stdout.strip()
    check(remote_head == local_head, 'remote HEAD differs from local HEAD')
    remote_rules = run_bytes(['git', '--git-dir', remote, 'show', remote_head + ':docs/RULES.md']).stdout
    check(remote_rules == candidate.read_bytes(), 'remote docs/RULES.md differs from the candidate')
    remote_agents = run_bytes(['git', '--git-dir', remote, 'show', remote_head + ':AGENTS.md']).stdout
    check(remote_agents == agents_bytes, 'remote AGENTS.md differs from the selected entry')
    remote_tree = {}
    for line in run(['git', '--git-dir', remote, 'ls-tree', '-r', remote_head]).stdout.splitlines():
        meta, path = line.split('\t', 1)
        remote_tree[path] = meta.split()[2]
    check('docs/todo/completed/001-template-initialization.md' in remote_tree,
          'archived setup todo is missing from the remote tree')
    check(all(path in remote_tree for path in ('docs/code-map/INDEX.md', 'docs/flow-map/INDEX.md')),
          'remote maps are incomplete')
    for locale in scenario['readme_locales']:
        rel = README_FILES[locale]
        check(rel in remote_tree, 'selected README is missing on the remote: ' + rel)
        if rel in SOURCE_TREE:
            check(remote_tree[rel] != SOURCE_TREE[rel],
                  'selected README is still an unmodified template copy: ' + rel)
    for path, blob in remote_tree.items():
        if (path.startswith('languages/') or path.startswith('bootstrap/')) and SOURCE_TREE.get(path) == blob:
            raise AssertionError('unmodified template file remains on the remote: ' + path)
    for locale in README_ORDER:
        if locale not in scenario['readme_locales']:
            rel = README_FILES[locale]
            if rel in remote_tree and SOURCE_TREE.get(rel) == remote_tree[rel]:
                raise AssertionError('unused template README remains on the remote: ' + rel)
    for rel in sorted(set(scenario.get('user_files', {})) | set(scenario.get('modify_files', {}))):
        check(rel in remote_tree and remote_tree[rel] == record['baseline_tree'][rel],
              'preserved user/modified file changed on the remote: ' + rel)
    check(git_out(project, 'status', '--porcelain') == '', 'worktree is not clean after push')
    return remote_head


def finish_initialization(project, scenario, candidate, report, root, record):
    agents_bytes = install_root_agents(project, scenario['locale'])
    left = leftover_template_files(project)
    check(not left, 'unmodified template files remain: ' + repr(left))
    for locale in scenario['readme_locales']:
        check(not unmodified_readme_copy(project, locale),
              'selected README was not converted: ' + README_FILES[locale])
    for locale in README_ORDER:
        if locale not in scenario['readme_locales']:
            check(not unmodified_readme_copy(project, locale),
                  'unused template README remains: ' + README_FILES[locale])
    check((project / 'docs/RULES.md').read_bytes() == candidate.read_bytes(),
          'installed rules do not match the verified candidate')
    check(all((project / path).exists() for path in ('docs/code-map/INDEX.md', 'docs/flow-map/INDEX.md')),
          'maps are missing')
    for rel in sorted(set(scenario.get('user_files', {})) | set(scenario.get('modify_files', {}))):
        path = project / rel
        check(path.exists() and file_blob(path) == record['baseline_tree'][rel],
              'preserved user/modified file changed: ' + rel)
    scanned = secret_scan(project)
    check(not scanned, 'secret-like content found: ' + repr(scanned))
    write_todo(project, scenario, 'archived', report, record)
    git(project, 'add', '-A')
    staged = [line for line in git_out(project, 'diff', '--cached', '--name-only').splitlines() if line]
    allowed = (
        set(README_FILES.values())
        | {'AGENTS.md'}
    )
    check(all(path in allowed or path.startswith(('docs/', 'languages/', 'bootstrap/'))
              for path in staged), 'staged path outside initialization scope: ' + repr(staged))
    git(project, 'commit', '-m', 'Initialize project from AI Coding Rules ' + VERSION)
    record['init_commit'] = git_out(project, 'rev-parse', 'HEAD')
    record['staged'] = staged
    check(git_out(project, 'status', '--porcelain') == '', 'worktree is not clean after commit')
    mode = scenario['mode']
    if mode == 'local_only_remote':
        remote_head = run(['git', '--git-dir', record['remote'], 'rev-parse', 'refs/heads/main']).stdout.strip()
        check(remote_head == record['baseline'], 'local-only initialization changed the remote')
        record['remote_status'] = 'skipped: local-only'
        record['remote_head'] = remote_head
    elif mode == 'local_only_no_remote':
        record['remote_status'] = 'skipped: local-only (no remote)'
    elif mode == 'recovery_push_fail':
        failed = git(project, 'push', 'origin', 'main', check=False)
        check(failed.returncode != 0, 'expected the pre-receive hook to reject the first push')
        remote_head = run(['git', '--git-dir', record['remote'], 'rev-parse', 'refs/heads/main']).stdout.strip()
        check(remote_head == record['baseline'], 'failed push changed the remote')
        hook = Path(record['remote']) / 'hooks/pre-receive'
        if hook.exists():
            hook.unlink()
        git(project, 'push', 'origin', 'main')
        record['remote_status'] = 'recovered and pushed'
        record['remote_head'] = verify_remote(project, scenario, candidate, agents_bytes, record)
    else:
        git(project, 'push', 'origin', 'main')
        record['remote_status'] = 'pushed'
        record['remote_head'] = verify_remote(project, scenario, candidate, agents_bytes, record)
    return record


def simulate_partial_cleanup(project, scenario):
    """Delete a few key originals, then recover them from the trusted baseline."""
    targets = [
        'bootstrap/assemble.py',
        'bootstrap/manifest.json',
        'languages/' + scenario['locale'] + '/RULES.md',
        'languages/' + scenario['locale'] + '/features/build.md',
    ]
    deleted = []
    for rel in targets:
        path = project / rel
        if path.exists():
            path.unlink()
            deleted.append(rel)
    return deleted


def restore_missing_template(project, record):
    restored = []
    for rel, blob in record['baseline_tree'].items():
        if rel not in SOURCE_TREE or blob != SOURCE_TREE[rel]:
            continue
        if (project / rel).exists():
            continue
        data = project_show(project, record['baseline'], rel)
        check(blob_hash(data) == blob, 'trusted baseline restore hash mismatch: ' + rel)
        write_bytes(project / rel, data)
        restored.append(rel)
    return restored


def prepare_project(root, scenario):
    project = root / 'projects' / scenario['name']
    extract_template(project)
    for path, text in scenario.get('modify_files', {}).items():
        write_text(project / path, text)
    for path, text in scenario.get('user_files', {}).items():
        write_text(project / path, text)
    baseline = initialize_git(project, 'Template snapshot for workflow tests')
    remote = None
    if scenario['mode'] in ('push', 'local_only_remote', 'recovery_push_fail'):
        remote = root / 'remotes' / (scenario['name'] + '.git')
        create_bare(project, remote)
        if scenario['mode'] == 'recovery_push_fail':
            write_text(remote / 'hooks/pre-receive',
                       "#!/bin/sh\necho 'push rejected by workflow test hook' >&2\nexit 1\n")
    return project, {
        'project': project,
        'remote': remote,
        'baseline': baseline,
        'baseline_tree': tree_of(project, baseline),
    }


def run_initialization_scenario(root, scenario):
    project, record = prepare_project(root, scenario)
    check(file_blob(project / 'AGENTS.md') == SOURCE_TREE['AGENTS.md'],
          'root AGENTS.md was unexpectedly modified')
    check(not (project / 'docs/RULES.md').exists(), 'a fresh template project already has docs/RULES.md')
    write_todo(project, scenario, 'in_progress', None, record)
    candidate, report = prepare_candidate(
        project, root, scenario['name'], scenario['locale'], scenario['select'],
        scenario['omit'], scenario['properties'], SOURCE)
    write_bytes(project / 'docs/RULES.md', candidate.read_bytes())
    install_readmes(project, scenario)
    write_text(project / 'docs/code-map/INDEX.md',
               '# Code map\n\nNo business source exists yet. This entry is intentionally empty.\n')
    write_text(project / 'docs/flow-map/INDEX.md',
               '# Flow map\n\nNo business flow exists yet. This entry is intentionally empty.\n')
    write_todo(project, scenario, 'in_progress', report, record)
    if scenario['mode'] == 'recovery_push_fail':
        record['partial_cleanup_deleted'] = simulate_partial_cleanup(project, scenario)
        restored = restore_missing_template(project, record)
        record['restored_from_baseline'] = restored
        candidate, report = prepare_candidate(
            project, root, scenario['name'] + '-resume', scenario['locale'],
            scenario['select'], scenario['omit'], scenario['properties'], SOURCE)
        check((project / 'docs/RULES.md').read_bytes() == candidate.read_bytes(),
              'recreated candidate does not match installed docs/RULES.md')
        cleanup_template(project, scenario['locale'])
        return finish_initialization(project, scenario, candidate, report, root, record)
    cleanup_template(project, scenario['locale'])
    return finish_initialization(project, scenario, candidate, report, root, record)


def parse_rows(text):
    rows = {}
    for line in text.splitlines():
        if line.startswith('| ') and line.endswith(' |'):
            fields = line.split('|')
            if len(fields) == 5:
                rows[fields[1].strip()] = fields[2].strip()
    return rows


def replace_row_value(text, label, value):
    lines = text.splitlines(keepends=True)
    for index, line in enumerate(lines):
        if not line.startswith('| ' + label + ' |'):
            continue
        newline = line.endswith('\n')
        body = line[:-1] if newline else line
        fields = body.split('|')
        if len(fields) != 5:
            continue
        fields[2] = ' ' + value + ' '
        lines[index] = '|'.join(fields) + ('\n' if newline else '')
        return ''.join(lines)
    raise KeyError('property row not found: ' + label)


def insert_before_provenance(text, section):
    marker = '<!-- AI-Coding-Rules provenance:'
    index = text.rfind(marker)
    check(index >= 0, 'provenance marker is missing')
    return text[:index].rstrip('\n') + '\n\n' + section.strip() + '\n\n' + text[index:]


def provenance(text):
    marker = '<!-- AI-Coding-Rules provenance: '
    index = text.rfind(marker)
    check(index >= 0, 'provenance marker is missing')
    end = text.find(' -->', index)
    check(end >= 0, 'provenance marker is incomplete')
    return json.loads(text[index + len(marker):end])


def resolve_provenance_conflict(text):
    lines = text.splitlines(keepends=True)
    starts = [index for index, line in enumerate(lines) if line.startswith('<<<<<<<')]
    mids = [index for index, line in enumerate(lines) if line.startswith('=======')]
    ends = [index for index, line in enumerate(lines) if line.startswith('>>>>>>>')]
    check(len(starts) == 1 and len(mids) == 1 and len(ends) == 1,
          'expected exactly one provenance conflict block')
    start, mid, end = starts[0], mids[0], ends[0]
    check(start < mid < end, 'invalid conflict block')
    ours = lines[start + 1:mid]
    theirs = lines[mid + 1:end]
    old_provenance = next(
        (index for index, line in enumerate(ours)
         if line.startswith('<!-- AI-Coding-Rules provenance:')), None)
    new_provenance = next(
        (line for line in theirs if line.startswith('<!-- AI-Coding-Rules provenance:')), None)
    check(old_provenance is not None and new_provenance is not None,
          'conflict is not at the provenance/custom boundary')
    custom = list(ours[:old_provenance])
    check(any(line.strip() for line in custom), 'local custom section missing from conflict')
    while custom and not custom[-1].strip():
        custom.pop()
    custom.append('\n')
    if not new_provenance.endswith('\n'):
        new_provenance += '\n'
    result = ''.join(lines[:start] + custom + [new_provenance] + lines[end + 1:])
    check('<<<<<<<' not in result and '>>>>>>>' not in result,
          'conflict markers remain after resolution')
    return result


SCENARIOS = [
    {
        'name': 'desktop-windows-zh',
        'locale': 'zh-CN',
        'project_name': 'Workflow Desktop',
        'select': ['products/desktop', 'platforms/windows'],
        'omit': [],
        'properties': {},
        'mode': 'push',
        'readme_locales': README_ORDER,
        'user_files': {'PROJECT-NOTES.md': 'User-maintained notes for the workflow project.\n'},
    },
    {
        'name': 'website-seo-en',
        'locale': 'en',
        'project_name': 'Workflow Website',
        'select': ['features/seo'],
        'omit': [],
        'properties': {},
        'mode': 'local_only_remote',
        'readme_locales': README_ORDER,
        'user_files': {'languages/user-notes.txt': 'User-owned note inside the template tree.\n'},
        'modify_files': {
            'README.en.md': '# Workflow Website\n\nUser-customized English README to preserve.\n',
        },
    },
    {
        'name': 'mobile-android-zh-tw',
        'locale': 'zh-TW',
        'project_name': 'Workflow Mobile',
        'select': ['products/mobile', 'platforms/android'],
        'omit': ['features/i18n'],
        'properties': {'ui_i18n': 'disabled'},
        'mode': 'push',
        'readme_locales': README_ORDER,
    },
    {
        'name': 'mcp-ja',
        'locale': 'ja',
        'project_name': 'Workflow MCP',
        'select': ['products/mcp'],
        'omit': [],
        'properties': {},
        'mode': 'push',
        'readme_locales': README_ORDER,
    },
    {
        'name': 'unknown-es',
        'locale': 'es',
        'project_name': 'Workflow Unknown Type',
        'select': ['features/build', 'features/security', 'platforms/linux'],
        'omit': [],
        'properties': {
            'readme': 'partial',
            'areas': {'readme': 'Simplified Chinese and English READMEs only'},
        },
        'mode': 'push',
        'readme_locales': ['zh-CN', 'en'],
    },
    {
        'name': 'mixed-en',
        'locale': 'en',
        'project_name': 'Workflow Mixed',
        'select': ['products/website', 'products/desktop', 'platforms/windows',
                   'platforms/macos', 'features/seo'],
        'omit': [],
        'properties': {'product': 'other'},
        'mode': 'push',
        'readme_locales': README_ORDER,
        'modify_files': {
            'languages/ja/features/api.md': '## API contracts\n\nUser-modified template file; preserve it.\n',
        },
    },
    {
        'name': 'recovery-library-en',
        'locale': 'en',
        'project_name': 'Workflow Library',
        'select': ['products/library'],
        'omit': [],
        'properties': {},
        'mode': 'recovery_push_fail',
        'readme_locales': README_ORDER,
    },
    {
        'name': 'first-task-cli-en',
        'locale': 'en',
        'project_name': 'Workflow CLI',
        'select': ['products/cli', 'platforms/linux'],
        'omit': [],
        'properties': {},
        'mode': 'local_only_no_remote',
        'readme_locales': README_ORDER,
        'trigger': ('First actionable development task triggered this one-time initialization; '
                    'no business code was written during setup.'),
    },
]


def create_v25_project(root):
    result = run(['git', '-C', ROOT, 'cat-file', '-e', BASELINE_V25 + '^{commit}'], check=False)
    check(result.returncode == 0, 'v2.5 baseline commit is not available: ' + BASELINE_V25)
    project = root / 'projects' / 'upgrade-v25-zh'
    project.mkdir(parents=True)
    old_agents = git_show(BASELINE_V25, 'languages/zh-CN/AGENTS.md').decode('utf-8')
    old_rules = git_show(BASELINE_V25, 'languages/zh-CN/RULES.md').decode('utf-8')
    custom_agents_line = '- 项目自定义入口：升级前保留本项目的人工检查约定。'
    custom_section = (
        '## 项目自定义规则\n\n'
        '- 保留 v2.5 项目已有的发布前人工检查清单。\n'
        '- 保留 v2.5 项目已有的 API 兼容性说明。'
    )
    local_agents = old_agents.rstrip('\n') + '\n' + custom_agents_line + '\n'
    local_rules = old_rules.rstrip('\n') + '\n\n' + custom_section + '\n'
    values = {
        '工作语言': '简体中文',
        '项目类型': 'desktop',
        'SEO': '不适用',
        '新标签页导航': '启用',
        '对外README国际化': '启用',
        '安装包发布': '启用',
        '软件自动更新': '启用',
        'Git提交授权': '长期授权（本项目 main；2026-01-01 起）',
        'Git推送授权': '单次授权',
        '正式发布授权': '未授权',
        '正式发布策略': '手动',
        '发布说明国际化': '启用',
    }
    for label, value in values.items():
        local_rules = replace_row_value(local_rules, label, value)
    write_text(project / 'AGENTS.md', local_agents)
    write_text(project / 'docs/RULES.md', local_rules)
    write_bytes(project / 'LICENSE', git_show(BASELINE_V25, 'LICENSE'))
    write_text(project / 'README.md', '# Upgrade V2.5 Project\n\nUser-maintained README.\n')
    write_text(project / 'docs/code-map/INDEX.md', '# Code map\n\nUnchanged v2.5 map.\n')
    write_text(project / 'docs/flow-map/INDEX.md', '# Flow map\n\nUnchanged v2.5 map.\n')
    write_text(project / 'docs/todo/completed/001-v25-project.md', '# 001 v2.5 project\n\nUnchanged task.\n')
    write_text(project / 'docs/design/README.md', '# v2.5 design entry\n\nUnchanged design.\n')
    initialize_git(project, 'v2.5 initialized project with custom rules')
    return project, old_agents, old_rules, local_agents, local_rules, custom_agents_line, custom_section


def create_synthetic_fixture(root):
    fixture = root / 'fixtures' / 'v2.7-synthetic-template'
    extract_template(fixture)
    for locale in MANIFEST['locales']:
        for rel in ('RULES.md', 'AGENTS.md'):
            path = fixture / 'languages' / locale / rel
            write_text(path, path.read_text(encoding='utf-8').replace(VERSION, SYNTHETIC_VERSION))
    bullet = {
        'zh-CN': '- 合成升级测试规则：验证新版模块条款可以合入已初始化的模块化项目。',
        'en': '- Synthetic upgrade test rule: verify new module clauses merge into an initialized modular project.',
        'zh-TW': '- 合成升級測試規則：驗證新版模組條款可合併到已初始化的模組化專案。',
        'es': '- Regla sintética de prueba de actualización: verifica que las cláusulas nuevas se fusionan en un proyecto modular inicializado.',
        'ja': '- 合成更新テスト規則：新しいモジュール条項が初期化済みモジュールプロジェクトへマージされることを検証する。',
    }
    for locale, line in bullet.items():
        path = fixture / 'languages' / locale / 'features/build.md'
        write_text(path, path.read_text(encoding='utf-8').rstrip('\n') + '\n' + line + '\n')
    write_text(fixture / 'AGENTS.md',
               (fixture / 'AGENTS.md').read_text(encoding='utf-8').replace(VERSION, SYNTHETIC_VERSION))
    manifest_path = fixture / 'bootstrap/manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    manifest['version'] = SYNTHETIC_VERSION
    for locale, spec in manifest['locales'].items():
        for rel in list(spec['blobs']):
            data = (fixture / 'languages' / locale / rel).read_bytes().replace(b'\r\n', b'\n')
            spec['blobs'][rel] = blob_hash(data)
    write_text(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    write_text(fixture / 'SYNTHETIC-FIXTURE.md',
               'Synthetic future-version test fixture for workflow tests. It is not a release.\n')
    source = initialize_git(fixture, 'Synthetic v2.7 upgrade fixture')
    return fixture, source


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='acr-workflow-'))
        self.addCleanup(remove_tree, self.root)

    def test_initialization_scenarios(self):
        for scenario in SCENARIOS:
            with self.subTest(scenario=scenario['name']):
                record = run_initialization_scenario(self.root, scenario)
                if scenario.get('trigger'):
                    archived = (record['project'] / 'docs/todo/completed/001-template-initialization.md')
                    self.assertIn(scenario['trigger'], archived.read_text(encoding='utf-8'))
                if scenario['mode'] == 'recovery_push_fail':
                    self.assertTrue(record['restored_from_baseline'])
                    self.assertTrue({'bootstrap/assemble.py', 'bootstrap/manifest.json'}
                                    <= set(record['restored_from_baseline']))
                self.assertTrue((record['project'] / 'docs/todo/completed/001-template-initialization.md').exists())

    def test_v25_to_v26_upgrade(self):
        project, old_agents, old_rules, local_agents, local_rules, custom_agents_line, custom_section = (
            create_v25_project(self.root))
        before = git_out(project, 'status', '--porcelain')
        self.assertEqual(before, '')
        head_before = git_out(project, 'rev-parse', 'HEAD')
        candidate, report = prepare_candidate(
            ROOT, self.root, 'upgrade-v25-zh', 'zh-CN',
            ['products/desktop', 'platforms/windows'], [], {'new_tab': 'enabled'}, SOURCE)
        new_rules = candidate.read_text(encoding='utf-8')
        old_rows = parse_rows(old_rules)
        local_rows = parse_rows(local_rules)
        new_rows = parse_rows(new_rules)
        changed = {}
        for label, old_value in old_rows.items():
            if label in local_rows and label in new_rows and local_rows[label] != old_value:
                changed[label] = local_rows[label]
                new_rules = replace_row_value(new_rules, label, local_rows[label])
        new_rules = insert_before_provenance(new_rules, custom_section)
        new_agents = git_show(SOURCE, 'languages/zh-CN/AGENTS.md').decode('utf-8')
        extra_agents = [
            line for line in local_agents.splitlines()
            if line.strip() and line not in old_agents.splitlines()
        ]
        merged_agents = new_agents.rstrip('\n')
        for line in extra_agents:
            if line not in merged_agents.splitlines():
                merged_agents += '\n' + line
        merged_agents += '\n'
        write_text(project / 'docs/RULES.md', new_rules)
        write_text(project / 'AGENTS.md', merged_agents)
        status = git(project, 'status', '--porcelain').stdout
        changed_files = sorted(line[3:] for line in status.splitlines() if line.strip())
        self.assertEqual(changed_files, ['AGENTS.md', 'docs/RULES.md'])
        self.assertIn(VERSION, new_rules)
        self.assertIn(VERSION, merged_agents)
        self.assertIn('release: ' + VERSION, new_rules)
        self.assertIn('release: ' + VERSION, merged_agents)
        self.assertIn('保留 v2.5 项目已有的发布前人工检查清单', new_rules)
        self.assertIn(custom_agents_line, merged_agents)
        self.assertTrue(all('| %s | %s |' % (label, value) in new_rules
                            for label, value in changed.items()))
        self.assertIn('| Git提交授权 | 长期授权（本项目 main；2026-01-01 起） |', new_rules)
        self.assertEqual(provenance(new_rules)['source'], SOURCE)
        self.assertEqual(git_out(project, 'rev-parse', 'HEAD'), head_before)

    def test_module_to_synthetic_v27_upgrade(self):
        project = self.root / 'projects' / 'upgrade-module-zh'
        candidate, report = prepare_candidate(
            ROOT, self.root, 'upgrade-module-base', 'zh-CN',
            ['products/desktop', 'platforms/windows'], [], {}, SOURCE)
        metadata = provenance(candidate.read_text(encoding='utf-8'))
        old_source = metadata['source']
        selected = metadata['selected']
        omitted = metadata['omitted']
        properties = metadata['properties']
        areas = metadata.get('areas', {})
        write_text(project / 'docs/RULES.md', candidate.read_text(encoding='utf-8'))
        write_text(project / 'AGENTS.md',
                   git_show(old_source, 'languages/zh-CN/AGENTS.md').decode('utf-8'))
        write_text(project / 'README.md', '# Module Upgrade Project\n\nUser README.\n')
        initialize_git(project, 'Module-based v2.6 project')
        baseline_rules = (project / 'docs/RULES.md').read_text(encoding='utf-8')
        baseline_agents = (project / 'AGENTS.md').read_text(encoding='utf-8')
        custom_section = (
            '## 项目自定义规则\n\n'
            '- 保留模块基线项目的本地发布前检查清单。\n'
            '- 保留模块基线项目的兼容性说明。'
        )
        custom_agents_line = '- 本地升级测试约定：保留模块化项目的自定义入口规则。'
        local_rules = replace_row_value(baseline_rules, 'Git提交授权', '长期授权（模块基线升级测试）')
        local_rules = insert_before_provenance(local_rules, custom_section)
        local_agents = baseline_agents.rstrip('\n') + '\n' + custom_agents_line + '\n'
        write_text(project / 'docs/RULES.md', local_rules)
        write_text(project / 'AGENTS.md', local_agents)
        git(project, 'add', '-A')
        git(project, 'commit', '-m', 'Local custom rules in module-based project')
        custom_head = git_out(project, 'rev-parse', 'HEAD')
        baseline_reconstructed, _ = prepare_candidate(
            ROOT, self.root, 'upgrade-module-old-baseline', 'zh-CN',
            selected, omitted, dict(properties, areas=areas), old_source)
        self.assertEqual(baseline_reconstructed.read_text(encoding='utf-8'), baseline_rules)
        fixture, new_source = create_synthetic_fixture(self.root)
        new_official, _ = prepare_candidate(
            fixture, self.root, 'upgrade-module-new-official', 'zh-CN',
            selected, omitted, dict(properties, areas=areas), new_source)
        new_agents = (fixture / 'languages/zh-CN/AGENTS.md').read_text(encoding='utf-8')
        merge_dir = self.root / 'merge'
        write_text(merge_dir / 'current-rules.md', local_rules)
        write_text(merge_dir / 'base-rules.md', baseline_rules)
        write_text(merge_dir / 'new-rules.md', new_official.read_text(encoding='utf-8'))
        write_text(merge_dir / 'current-agents.md', local_agents)
        write_text(merge_dir / 'base-agents.md', baseline_agents)
        write_text(merge_dir / 'new-agents.md', new_agents)
        rules_merge = run_bytes([
            'git', 'merge-file', '-p', merge_dir / 'current-rules.md',
            merge_dir / 'base-rules.md', merge_dir / 'new-rules.md'], check=False)
        agents_merge = run_bytes([
            'git', 'merge-file', '-p', merge_dir / 'current-agents.md',
            merge_dir / 'base-agents.md', merge_dir / 'new-agents.md'], check=False)
        self.assertEqual(rules_merge.returncode, 1, 'expected a provenance-boundary conflict')
        self.assertEqual(agents_merge.returncode, 0, 'AGENTS merge should be clean')
        merged_rules = resolve_provenance_conflict(rules_merge.stdout.decode('utf-8'))
        merged_agents = agents_merge.stdout.decode('utf-8')
        write_text(project / 'docs/RULES.md', merged_rules)
        write_text(project / 'AGENTS.md', merged_agents)
        changed_files = sorted(
            line[3:] for line in git(project, 'status', '--porcelain').stdout.splitlines()
            if line.strip())
        self.assertEqual(changed_files, ['AGENTS.md', 'docs/RULES.md'])
        self.assertIn(SYNTHETIC_VERSION, merged_rules)
        self.assertIn(SYNTHETIC_VERSION, merged_agents)
        self.assertIn('release: ' + SYNTHETIC_VERSION, merged_rules)
        self.assertIn('release: ' + SYNTHETIC_VERSION, merged_agents)
        self.assertIn('合成升级测试规则', merged_rules)
        self.assertIn('保留模块基线项目的本地发布前检查清单', merged_rules)
        self.assertIn('长期授权（模块基线升级测试）', merged_rules)
        self.assertIn(custom_agents_line, merged_agents)
        self.assertEqual(provenance(merged_rules)['source'], new_source)
        self.assertEqual(git_out(project, 'rev-parse', 'HEAD'), custom_head)


if __name__ == '__main__':
    unittest.main(verbosity=2)
