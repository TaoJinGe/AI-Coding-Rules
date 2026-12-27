#!/usr/bin/env python3
"""Permanent initialization and upgrade regression tests for the AI Coding Rules v2.6.2 candidate.

The tests use temporary projects and local bare remotes only.  They do not touch
GitHub, the upstream template checkout, or the external validation directories.
They simulate the documented initialization and upgrade outcomes and do not claim
to validate a real AI agent's behavior; the real AI validation is recorded separately.

The test environment must have complete Git history, including the v2.5 baseline
commit and the v2.6.1 tag/commit; shallow clones are not sufficient.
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
RELEASE_MARKER = 'pending' if VERSION.endswith('-candidate') else VERSION
SYNTHETIC_VERSION = 'v2.7'
README_ORDER = ['zh-CN', 'en', 'zh-TW', 'es', 'ja']
README_FILES = {
    'zh-CN': 'README.md',
    'en': 'README.en.md',
    'zh-TW': 'README.zh-TW.md',
    'es': 'README.es.md',
    'ja': 'README.ja.md',
}
GUIDE_FILES = {
    'zh-CN': 'bootstrap/INITIALIZATION.md',
    'en': 'bootstrap/INITIALIZATION.en.md',
    'zh-TW': 'bootstrap/INITIALIZATION.zh-TW.md',
    'es': 'bootstrap/INITIALIZATION.es.md',
    'ja': 'bootstrap/INITIALIZATION.ja.md',
}
STANDARD_INIT_FILES = {
    'AGENTS.md',
    'LICENSE',
    'README.md',
    'docs/RULES.md',
    'docs/code-map/INDEX.md',
    'docs/flow-map/INDEX.md',
    'docs/design/product/.gitkeep',
    'docs/design/technical/.gitkeep',
    'docs/todo/completed/001-initialization.md',
}
STANDARD_INIT_DIRS = {
    'docs',
    'docs/code-map',
    'docs/flow-map',
    'docs/design',
    'docs/design/product',
    'docs/design/technical',
    'docs/todo',
    'docs/todo/completed',
}
EXTENSION_SELECT = ['products/desktop', 'platforms/windows']
EXTENSION_OMIT = ['features/updater']
EXTENSION_OMISSION_EVIDENCE = {'features/updater': {
    'kind': 'user_explicit',
    'basis': 'Test fixture: the user explicitly confirmed excluding the updater in the extension baseline.',
    'quote': 'I explicitly confirm: exclude the updater from this test project.',
    'confirmed': True,
}}
EXTENSION_ADD = ['features/seo', 'platforms/macos']
EXTENSION_BASE_MODULES = [
    'features/frontend', 'features/build', 'features/readme', 'features/release',
    'features/branding', 'features/ci', 'features/i18n', 'features/installer',
    'features/responsive', 'features/security', 'platforms/windows', 'products/desktop',
]
EXTENSION_MODULES = [
    'features/frontend', 'features/seo', 'features/build', 'features/readme',
    'features/release', 'features/branding', 'features/ci', 'features/i18n',
    'features/installer', 'features/responsive', 'features/security',
    'platforms/macos', 'platforms/windows', 'products/desktop', 'products/website',
]
EXTENSION_CUSTOM = {
    'zh-CN': '## 项目自定义规则\n\n- 保留本项目已有的本地检查约定。',
    'en': "## Project custom rule\n\n- Preserve this project's existing local check convention.",
    'zh-TW': '## 專案自訂規則\n\n- 保留本專案既有的本機檢查約定。',
    'es': '## Regla personalizada del proyecto\n\n- Conserva esta convención local de comprobación del proyecto.',
    'ja': '## プロジェクト固有ルール\n\n- このプロジェクト既存のローカル確認規約を保持する。',
}
EXTENSION_AREA = {
    'zh-CN': '仅简体中文', 'en': 'Simplified Chinese only', 'zh-TW': '僅繁體中文',
    'es': 'Solo chino simplificado', 'ja': '簡体字中国語のみ',
}
EXTENSION_AUTH = {
    'zh-CN': '2026-01-01；本仓库；origin；main；提交；无例外',
    'en': '2026-01-01; this repository; origin; main; commit; no exceptions',
    'zh-TW': '2026-01-01；本儲存庫；origin；main；提交；無例外',
    'es': '2026-01-01; este repositorio; origin; main; commit; sin excepciones',
    'ja': '2026-01-01；本リポジトリ；origin；main；commit；例外なし',
}
LANG_LABEL = {
    'zh-CN': '简体中文',
    'en': 'English',
    'zh-TW': '繁體中文',
    'es': 'Español',
    'ja': '日本語',
}
README_DESCRIPTION = {
    'zh-CN': '这是一个用于验证 AI Coding Rules 初始化流程的临时测试项目。当前尚无应用功能。',
    'en': 'This is a disposable test project for validating the AI Coding Rules initialization workflow. No application features exist yet.',
    'zh-TW': '這是一個用於驗證 AI Coding Rules 初始化流程的暫時測試專案。目前尚無應用功能。',
    'es': 'Este es un proyecto de prueba desechable para validar el flujo de inicialización de AI Coding Rules. Todavía no existe ninguna función de aplicación.',
    'ja': 'AI Coding Rules の初期化手順を検証するための使い捨てテストプロジェクトです。アプリケーション機能はまだありません。',
}
MAP_TEXT = {
    'zh-CN': {
        'code': '# 代码地图\n\n当前没有业务源码、运行配置或脚本。此入口如实记录为空；后续出现真实文件时，按第2节建立详细子索引。\n',
        'flow': '# 功能地图\n\n当前没有业务功能或链路。此入口如实记录为空；后续出现真实功能时，按第3节建立功能域详细索引。\n',
    },
    'en': {
        'code': '# Code map\n\nNo business source, runtime configuration or scripts yet. This entry records the empty state; when real files appear, create detailed child indexes under section 2.\n',
        'flow': '# Flow map\n\nNo business features or flows yet. This entry records the empty state; when real features appear, create detailed functional-domain indexes under section 3.\n',
    },
    'zh-TW': {
        'code': '# 程式碼地圖\n\n目前沒有業務原始碼、執行設定或指令碼。此入口如實記錄為空；日後出現真實檔案時，依第2節建立詳細子索引。\n',
        'flow': '# 功能地圖\n\n目前沒有業務功能或鏈路。此入口如實記錄為空；日後出現真實功能時，依第3節建立功能域詳細索引。\n',
    },
    'es': {
        'code': '# Mapa de código\n\nAún no hay código de negocio, configuración de ejecución ni scripts. Esta entrada registra el estado vacío; cuando aparezcan archivos reales, crea los subíndices detallados según la sección 2.\n',
        'flow': '# Mapa de flujo\n\nAún no hay funciones ni flujos de negocio. Esta entrada registra el estado vacío; cuando aparezcan funciones reales, crea los índices detallados de dominio funcional según la sección 3.\n',
    },
    'ja': {
        'code': '# コードマップ\n\n業務ソース、実行設定、スクリプトはまだありません。この入口は空の状態を記録します。実際のファイルが現れたら、第2節に従って詳細な子索引を作成します。\n',
        'flow': '# フローマップ\n\n業務機能やフローはまだありません。この入口は空の状態を記録します。実際の機能が現れたら、第3節に従って機能領域の詳細索引を作成します。\n',
    },
}
TODO_TEXT = {
    'zh-CN': {
        'title': '模板初始化', 'language': '工作语言', 'version': '规则版本',
        'baseline': '可信模板基线', 'source': '上游来源提交', 'remote': '目标远程/默认分支',
        'start': '起始提交', 'scope': '授权范围', 'modules': '模块选择', 'omitted': '排除模块', 'omission_evidence': '排除依据',
        'properties': '属性', 'sha': '候选 SHA-256', 'local': '本地验证',
        'remote_status': '远程状态', 'completion': '完成判据', 'status': '任务状态',
        'preserved': '保留的用户/修改文件', 'none': '无', 'pending': '待完成',
        'passed': '通过', 'remote_pending': '待推送后核验',
        'remote_skipped': '未执行（仅本地）', 'in_progress': '进行中', 'archived': '已归档',
        'scope_value': '一次性模板初始化；不开展业务开发。',
        'completion_value': '本地检查通过；适用时，引入归档的初始化提交已存在于指定远程默认分支。',
        'trigger': '触发',
    },
    'en': {
        'title': 'Template initialization', 'language': 'Working language',
        'version': 'Rules version', 'baseline': 'Trusted template baseline',
        'source': 'Upstream source commit', 'remote': 'Target remote/default branch',
        'start': 'Starting commit', 'scope': 'Authorization scope',
        'modules': 'Module selection', 'omitted': 'Omitted modules', 'omission_evidence': 'Omission evidence', 'properties': 'Properties',
        'sha': 'Candidate SHA-256', 'local': 'Local validation', 'remote_status': 'Remote status',
        'completion': 'Completion criterion', 'status': 'Task status',
        'preserved': 'Preserved user/modified files', 'none': 'None', 'pending': 'Pending',
        'passed': 'Passed', 'remote_pending': 'Pending verification after push',
        'remote_skipped': 'Not executed (local-only)', 'in_progress': 'In progress',
        'archived': 'Archived',
        'scope_value': 'One-time template initialization; no business development.',
        'completion_value': 'Local checks pass; where applicable, the initialization commit that introduced this archive exists on the specified remote default branch.',
        'trigger': 'Trigger',
    },
    'zh-TW': {
        'title': '範本初始化', 'language': '工作語言', 'version': '規則版本',
        'baseline': '可信範本基準', 'source': '上游來源提交', 'remote': '目標遠端/預設分支',
        'start': '起始提交', 'scope': '授權範圍', 'modules': '模組選擇', 'omitted': '排除模組', 'omission_evidence': '排除依據',
        'properties': '屬性', 'sha': '候選 SHA-256', 'local': '本機驗證',
        'remote_status': '遠端狀態', 'completion': '完成判據', 'status': '任務狀態',
        'preserved': '保留的使用者/修改檔案', 'none': '無', 'pending': '待完成',
        'passed': '通過', 'remote_pending': '待推送後核驗',
        'remote_skipped': '未執行（僅本機）', 'in_progress': '進行中', 'archived': '已歸檔',
        'scope_value': '一次性範本初始化；不開展業務開發。',
        'completion_value': '本機檢查通過；適用時，引入歸檔的初始化提交已存在於指定遠端預設分支。',
        'trigger': '觸發',
    },
    'es': {
        'title': 'Inicialización de plantilla', 'language': 'Idioma de trabajo',
        'version': 'Versión de reglas', 'baseline': 'Base de plantilla confiable',
        'source': 'Commit de origen upstream', 'remote': 'Remoto objetivo/rama predeterminada',
        'start': 'Commit inicial', 'scope': 'Alcance de autorización',
        'modules': 'Selección de módulos', 'omitted': 'Módulos omitidos', 'omission_evidence': 'Evidencia de exclusión',
        'properties': 'Propiedades', 'sha': 'SHA-256 del candidato',
        'local': 'Validación local', 'remote_status': 'Estado remoto',
        'completion': 'Criterio de finalización', 'status': 'Estado de la tarea',
        'preserved': 'Archivos de usuario/modificados conservados', 'none': 'Ninguno',
        'pending': 'Pendiente', 'passed': 'Aprobada',
        'remote_pending': 'Pendiente de verificación tras el push',
        'remote_skipped': 'No ejecutado (solo local)', 'in_progress': 'En curso',
        'archived': 'Archivado',
        'scope_value': 'Inicialización única de plantilla; sin desarrollo de negocio.',
        'completion_value': 'Las comprobaciones locales pasan; cuando corresponda, el commit de inicialización que introdujo este archivo existe en la rama predeterminada remota indicada.',
        'trigger': 'Disparador',
    },
    'ja': {
        'title': 'テンプレート初期化', 'language': '作業言語', 'version': 'ルール版',
        'baseline': '信頼できるテンプレート基準', 'source': '上流ソースコミット',
        'remote': '対象リモート/既定ブランチ', 'start': '開始コミット',
        'scope': '承認範囲', 'modules': 'モジュール選択', 'omitted': '除外モジュール', 'omission_evidence': '除外根拠',
        'properties': '属性', 'sha': '候補 SHA-256', 'local': 'ローカル検証',
        'remote_status': 'リモート状態', 'completion': '完了条件', 'status': 'タスク状態',
        'preserved': '保持した利用者/変更ファイル', 'none': 'なし', 'pending': '待機中',
        'passed': '通過', 'remote_pending': 'push後の検証待ち',
        'remote_skipped': '未実施（ローカルのみ）', 'in_progress': '進行中',
        'archived': '保管済み',
        'scope_value': '一回限りのテンプレート初期化。業務開発は行いません。',
        'completion_value': 'ローカル確認が通り、該当する場合は、この保管を導入した初期化commitが指定リモート既定ブランチに存在します。',
        'trigger': 'トリガー',
    },
}
# Independent expected fixtures for generated output. Do not derive these from
# README_DESCRIPTION, TODO_TEXT, MAP_TEXT or readme_navigation.
EXPECTED_README_DESCRIPTION = {'zh-CN': '这是一个用于验证 AI Coding Rules 初始化流程的临时测试项目。当前尚无应用功能。',
 'en': 'This is a disposable test project for validating the AI Coding Rules initialization '
       'workflow. No application features exist yet.',
 'zh-TW': '這是一個用於驗證 AI Coding Rules 初始化流程的暫時測試專案。目前尚無應用功能。',
 'es': 'Este es un proyecto de prueba desechable para validar el flujo de inicialización de AI '
       'Coding Rules. Todavía no existe ninguna función de aplicación.',
 'ja': 'AI Coding Rules の初期化手順を検証するための使い捨てテストプロジェクトです。アプリケーション機能はまだありません。'}

EXPECTED_MAP_TEXT = {'zh-CN': {'code': '# 代码地图\n\n当前没有业务源码、运行配置或脚本。此入口如实记录为空；后续出现真实文件时，按第2节建立详细子索引。\n',
           'flow': '# 功能地图\n\n当前没有业务功能或链路。此入口如实记录为空；后续出现真实功能时，按第3节建立功能域详细索引。\n'},
 'en': {'code': '# Code map\n'
                '\n'
                'No business source, runtime configuration or scripts yet. This entry records the '
                'empty state; when real files appear, create detailed child indexes under section '
                '2.\n',
        'flow': '# Flow map\n'
                '\n'
                'No business features or flows yet. This entry records the empty state; when real '
                'features appear, create detailed functional-domain indexes under section 3.\n'},
 'zh-TW': {'code': '# 程式碼地圖\n\n目前沒有業務原始碼、執行設定或指令碼。此入口如實記錄為空；日後出現真實檔案時，依第2節建立詳細子索引。\n',
           'flow': '# 功能地圖\n\n目前沒有業務功能或鏈路。此入口如實記錄為空；日後出現真實功能時，依第3節建立功能域詳細索引。\n'},
 'es': {'code': '# Mapa de código\n'
                '\n'
                'Aún no hay código de negocio, configuración de ejecución ni scripts. Esta entrada '
                'registra el estado vacío; cuando aparezcan archivos reales, crea los subíndices '
                'detallados según la sección 2.\n',
        'flow': '# Mapa de flujo\n'
                '\n'
                'Aún no hay funciones ni flujos de negocio. Esta entrada registra el estado vacío; '
                'cuando aparezcan funciones reales, crea los índices detallados de dominio '
                'funcional según la sección 3.\n'},
 'ja': {'code': '# コードマップ\n'
                '\n'
                '業務ソース、実行設定、スクリプトはまだありません。この入口は空の状態を記録します。実際のファイルが現れたら、第2節に従って詳細な子索引を作成します。\n',
        'flow': '# フローマップ\n'
                '\n'
                '業務機能やフローはまだありません。この入口は空の状態を記録します。実際の機能が現れたら、第3節に従って機能領域の詳細索引を作成します。\n'}}

EXPECTED_TODO_TEXT = {'zh-CN': {'title': '模板初始化',
           'language': '工作语言',
           'version': '规则版本',
           'baseline': '可信模板基线',
           'source': '上游来源提交',
           'remote': '目标远程/默认分支',
           'start': '起始提交',
           'scope': '授权范围',
           'modules': '模块选择',
           'omitted': '排除模块',
           'properties': '属性',
           'sha': '候选 SHA-256',
           'local': '本地验证',
           'remote_status': '远程状态',
           'completion': '完成判据',
           'status': '任务状态',
           'preserved': '保留的用户/修改文件',
           'none': '无',
           'pending': '待完成',
           'passed': '通过',
           'remote_pending': '待推送后核验',
           'remote_skipped': '未执行（仅本地）',
           'in_progress': '进行中',
           'archived': '已归档',
           'scope_value': '一次性模板初始化；不开展业务开发。',
           'completion_value': '本地检查通过；适用时，引入归档的初始化提交已存在于指定远程默认分支。',
           'trigger': '触发'},
 'en': {'title': 'Template initialization',
        'language': 'Working language',
        'version': 'Rules version',
        'baseline': 'Trusted template baseline',
        'source': 'Upstream source commit',
        'remote': 'Target remote/default branch',
        'start': 'Starting commit',
        'scope': 'Authorization scope',
        'modules': 'Module selection',
        'omitted': 'Omitted modules',
        'properties': 'Properties',
        'sha': 'Candidate SHA-256',
        'local': 'Local validation',
        'remote_status': 'Remote status',
        'completion': 'Completion criterion',
        'status': 'Task status',
        'preserved': 'Preserved user/modified files',
        'none': 'None',
        'pending': 'Pending',
        'passed': 'Passed',
        'remote_pending': 'Pending verification after push',
        'remote_skipped': 'Not executed (local-only)',
        'in_progress': 'In progress',
        'archived': 'Archived',
        'scope_value': 'One-time template initialization; no business development.',
        'completion_value': 'Local checks pass; where applicable, the initialization commit that '
                            'introduced this archive exists on the specified remote default '
                            'branch.',
        'trigger': 'Trigger'},
 'zh-TW': {'title': '範本初始化',
           'language': '工作語言',
           'version': '規則版本',
           'baseline': '可信範本基準',
           'source': '上游來源提交',
           'remote': '目標遠端/預設分支',
           'start': '起始提交',
           'scope': '授權範圍',
           'modules': '模組選擇',
           'omitted': '排除模組',
           'properties': '屬性',
           'sha': '候選 SHA-256',
           'local': '本機驗證',
           'remote_status': '遠端狀態',
           'completion': '完成判據',
           'status': '任務狀態',
           'preserved': '保留的使用者/修改檔案',
           'none': '無',
           'pending': '待完成',
           'passed': '通過',
           'remote_pending': '待推送後核驗',
           'remote_skipped': '未執行（僅本機）',
           'in_progress': '進行中',
           'archived': '已歸檔',
           'scope_value': '一次性範本初始化；不開展業務開發。',
           'completion_value': '本機檢查通過；適用時，引入歸檔的初始化提交已存在於指定遠端預設分支。',
           'trigger': '觸發'},
 'es': {'title': 'Inicialización de plantilla',
        'language': 'Idioma de trabajo',
        'version': 'Versión de reglas',
        'baseline': 'Base de plantilla confiable',
        'source': 'Commit de origen upstream',
        'remote': 'Remoto objetivo/rama predeterminada',
        'start': 'Commit inicial',
        'scope': 'Alcance de autorización',
        'modules': 'Selección de módulos',
        'omitted': 'Módulos omitidos',
        'properties': 'Propiedades',
        'sha': 'SHA-256 del candidato',
        'local': 'Validación local',
        'remote_status': 'Estado remoto',
        'completion': 'Criterio de finalización',
        'status': 'Estado de la tarea',
        'preserved': 'Archivos de usuario/modificados conservados',
        'none': 'Ninguno',
        'pending': 'Pendiente',
        'passed': 'Aprobada',
        'remote_pending': 'Pendiente de verificación tras el push',
        'remote_skipped': 'No ejecutado (solo local)',
        'in_progress': 'En curso',
        'archived': 'Archivado',
        'scope_value': 'Inicialización única de plantilla; sin desarrollo de negocio.',
        'completion_value': 'Las comprobaciones locales pasan; cuando corresponda, el commit de '
                            'inicialización que introdujo este archivo existe en la rama '
                            'predeterminada remota indicada.',
        'trigger': 'Disparador'},
 'ja': {'title': 'テンプレート初期化',
        'language': '作業言語',
        'version': 'ルール版',
        'baseline': '信頼できるテンプレート基準',
        'source': '上流ソースコミット',
        'remote': '対象リモート/既定ブランチ',
        'start': '開始コミット',
        'scope': '承認範囲',
        'modules': 'モジュール選択',
        'omitted': '除外モジュール',
        'properties': '属性',
        'sha': '候補 SHA-256',
        'local': 'ローカル検証',
        'remote_status': 'リモート状態',
        'completion': '完了条件',
        'status': 'タスク状態',
        'preserved': '保持した利用者/変更ファイル',
        'none': 'なし',
        'pending': '待機中',
        'passed': '通過',
        'remote_pending': 'push後の検証待ち',
        'remote_skipped': '未実施（ローカルのみ）',
        'in_progress': '進行中',
        'archived': '保管済み',
        'scope_value': '一回限りのテンプレート初期化。業務開発は行いません。',
        'completion_value': 'ローカル確認が通り、該当する場合は、この保管を導入した初期化commitが指定リモート既定ブランチに存在します。',
        'trigger': 'トリガー'}}

EXPECTED_PROJECT_NAV = {('en', ('zh-CN', 'en')): {'zh-CN': '<strong>简体中文</strong> · <a href="README.md">English</a>',
                           'en': '<a href="README.zh-CN.md">简体中文</a> · <strong>English</strong>'},
 ('en', ('zh-CN', 'en', 'ja')): {'zh-CN': '<strong>简体中文</strong> · <a href="README.md">English</a> · <a '
                                          'href="README.ja.md">日本語</a>',
                                 'en': '<a href="README.zh-CN.md">简体中文</a> · <strong>English</strong> · <a '
                                       'href="README.ja.md">日本語</a>',
                                 'ja': '<a href="README.zh-CN.md">简体中文</a> · <a href="README.md">English</a> '
                                       '· <strong>日本語</strong>'},
 ('zh-CN', ('zh-CN', 'en', 'zh-TW', 'es', 'ja')): {'zh-CN': '<strong>简体中文</strong> · <a '
                                                            'href="README.en.md">English</a> · <a '
                                                            'href="README.zh-TW.md">繁體中文</a> · <a '
                                                            'href="README.es.md">Español</a> · <a '
                                                            'href="README.ja.md">日本語</a>',
                                                   'en': '<a href="README.md">简体中文</a> · '
                                                         '<strong>English</strong> · <a '
                                                         'href="README.zh-TW.md">繁體中文</a> · <a '
                                                         'href="README.es.md">Español</a> · <a '
                                                         'href="README.ja.md">日本語</a>',
                                                   'zh-TW': '<a href="README.md">简体中文</a> · <a '
                                                            'href="README.en.md">English</a> · '
                                                            '<strong>繁體中文</strong> · <a '
                                                            'href="README.es.md">Español</a> · <a '
                                                            'href="README.ja.md">日本語</a>',
                                                   'es': '<a href="README.md">简体中文</a> · <a '
                                                         'href="README.en.md">English</a> · <a '
                                                         'href="README.zh-TW.md">繁體中文</a> · '
                                                         '<strong>Español</strong> · <a '
                                                         'href="README.ja.md">日本語</a>',
                                                   'ja': '<a href="README.md">简体中文</a> · <a '
                                                         'href="README.en.md">English</a> · <a '
                                                         'href="README.zh-TW.md">繁體中文</a> · <a '
                                                         'href="README.es.md">Español</a> · '
                                                         '<strong>日本語</strong>'},
 ('en', ('zh-CN', 'en', 'zh-TW', 'es', 'ja')): {'zh-CN': '<strong>简体中文</strong> · <a '
                                                         'href="README.md">English</a> · <a '
                                                         'href="README.zh-TW.md">繁體中文</a> · <a '
                                                         'href="README.es.md">Español</a> · <a '
                                                         'href="README.ja.md">日本語</a>',
                                                'en': '<a href="README.zh-CN.md">简体中文</a> · '
                                                      '<strong>English</strong> · <a '
                                                      'href="README.zh-TW.md">繁體中文</a> · <a '
                                                      'href="README.es.md">Español</a> · <a '
                                                      'href="README.ja.md">日本語</a>',
                                                'zh-TW': '<a href="README.zh-CN.md">简体中文</a> · <a '
                                                         'href="README.md">English</a> · '
                                                         '<strong>繁體中文</strong> · <a '
                                                         'href="README.es.md">Español</a> · <a '
                                                         'href="README.ja.md">日本語</a>',
                                                'es': '<a href="README.zh-CN.md">简体中文</a> · <a '
                                                      'href="README.md">English</a> · <a '
                                                      'href="README.zh-TW.md">繁體中文</a> · '
                                                      '<strong>Español</strong> · <a '
                                                      'href="README.ja.md">日本語</a>',
                                                'ja': '<a href="README.zh-CN.md">简体中文</a> · <a '
                                                      'href="README.md">English</a> · <a '
                                                      'href="README.zh-TW.md">繁體中文</a> · <a '
                                                      'href="README.es.md">Español</a> · '
                                                      '<strong>日本語</strong>'},
 ('zh-TW', ('zh-CN', 'en', 'zh-TW', 'es', 'ja')): {'zh-CN': '<strong>简体中文</strong> · <a '
                                                            'href="README.en.md">English</a> · <a '
                                                            'href="README.md">繁體中文</a> · <a '
                                                            'href="README.es.md">Español</a> · <a '
                                                            'href="README.ja.md">日本語</a>',
                                                   'en': '<a href="README.zh-CN.md">简体中文</a> · '
                                                         '<strong>English</strong> · <a '
                                                         'href="README.md">繁體中文</a> · <a '
                                                         'href="README.es.md">Español</a> · <a '
                                                         'href="README.ja.md">日本語</a>',
                                                   'zh-TW': '<a href="README.zh-CN.md">简体中文</a> · <a '
                                                            'href="README.en.md">English</a> · '
                                                            '<strong>繁體中文</strong> · <a '
                                                            'href="README.es.md">Español</a> · <a '
                                                            'href="README.ja.md">日本語</a>',
                                                   'es': '<a href="README.zh-CN.md">简体中文</a> · <a '
                                                         'href="README.en.md">English</a> · <a '
                                                         'href="README.md">繁體中文</a> · '
                                                         '<strong>Español</strong> · <a '
                                                         'href="README.ja.md">日本語</a>',
                                                   'ja': '<a href="README.zh-CN.md">简体中文</a> · <a '
                                                         'href="README.en.md">English</a> · <a '
                                                         'href="README.md">繁體中文</a> · <a '
                                                         'href="README.es.md">Español</a> · '
                                                         '<strong>日本語</strong>'},
 ('es', ('zh-CN', 'en', 'zh-TW', 'es', 'ja')): {'zh-CN': '<strong>简体中文</strong> · <a '
                                                         'href="README.en.md">English</a> · <a '
                                                         'href="README.zh-TW.md">繁體中文</a> · <a '
                                                         'href="README.md">Español</a> · <a '
                                                         'href="README.ja.md">日本語</a>',
                                                'en': '<a href="README.zh-CN.md">简体中文</a> · '
                                                      '<strong>English</strong> · <a '
                                                      'href="README.zh-TW.md">繁體中文</a> · <a '
                                                      'href="README.md">Español</a> · <a '
                                                      'href="README.ja.md">日本語</a>',
                                                'zh-TW': '<a href="README.zh-CN.md">简体中文</a> · <a '
                                                         'href="README.en.md">English</a> · '
                                                         '<strong>繁體中文</strong> · <a '
                                                         'href="README.md">Español</a> · <a '
                                                         'href="README.ja.md">日本語</a>',
                                                'es': '<a href="README.zh-CN.md">简体中文</a> · <a '
                                                      'href="README.en.md">English</a> · <a '
                                                      'href="README.zh-TW.md">繁體中文</a> · '
                                                      '<strong>Español</strong> · <a '
                                                      'href="README.ja.md">日本語</a>',
                                                'ja': '<a href="README.zh-CN.md">简体中文</a> · <a '
                                                      'href="README.en.md">English</a> · <a '
                                                      'href="README.zh-TW.md">繁體中文</a> · <a '
                                                      'href="README.md">Español</a> · <strong>日本語</strong>'},
 ('ja', ('zh-CN', 'en', 'zh-TW', 'es', 'ja')): {'zh-CN': '<strong>简体中文</strong> · <a '
                                                         'href="README.en.md">English</a> · <a '
                                                         'href="README.zh-TW.md">繁體中文</a> · <a '
                                                         'href="README.es.md">Español</a> · <a '
                                                         'href="README.md">日本語</a>',
                                                'en': '<a href="README.zh-CN.md">简体中文</a> · '
                                                      '<strong>English</strong> · <a '
                                                      'href="README.zh-TW.md">繁體中文</a> · <a '
                                                      'href="README.es.md">Español</a> · <a '
                                                      'href="README.md">日本語</a>',
                                                'zh-TW': '<a href="README.zh-CN.md">简体中文</a> · <a '
                                                         'href="README.en.md">English</a> · '
                                                         '<strong>繁體中文</strong> · <a '
                                                         'href="README.es.md">Español</a> · <a '
                                                         'href="README.md">日本語</a>',
                                                'es': '<a href="README.zh-CN.md">简体中文</a> · <a '
                                                      'href="README.en.md">English</a> · <a '
                                                      'href="README.zh-TW.md">繁體中文</a> · '
                                                      '<strong>Español</strong> · <a '
                                                      'href="README.md">日本語</a>',
                                                'ja': '<a href="README.zh-CN.md">简体中文</a> · <a '
                                                      'href="README.en.md">English</a> · <a '
                                                      'href="README.zh-TW.md">繁體中文</a> · <a '
                                                      'href="README.es.md">Español</a> · '
                                                      '<strong>日本語</strong>'}}



def expected_project_readme_navigation(primary, locale, selected):
    ordered = tuple(item for item in README_ORDER if item in selected)
    if len(ordered) == 1:
        check(locale == ordered[0], 'single expected README locale differs')
        return None
    key = (primary, ordered)
    if key not in EXPECTED_PROJECT_NAV:
        raise AssertionError('no independent expected navigation for project set: ' + repr(key))
    return EXPECTED_PROJECT_NAV[key][locale]

BASELINE_V25 = '4b056849be900cc173a9557720b3114931385bfb'
V261_BASELINE = 'a679c8ef189fb14d003ed06d56e03c3fa9a20533'
SECRET_PATTERNS = [
    re.compile(r'ghp_[A-Za-z0-9]{20,}'),
    re.compile(r'github_pat_[A-Za-z0-9_]{20,}'),
    re.compile(r'AKIA[0-9A-Z]{16}'),
    re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
    re.compile(r'(?i)(?:password|passwd|secret|api[_-]?key|access[_-]?token)\s*[:=]\s*["\'][^"\']{8,}["\']'),
]
ZH_PAIRS = {
    '这': '這', '为': '為', '个': '個', '发': '發', '规': '規', '项': '項', '与': '與',
    '后': '後', '创': '創', '见': '見', '实': '實', '体': '體', '验': '驗', '设': '設',
    '计': '計', '语': '語', '码': '碼', '备': '備', '产': '產', '开': '開', '内': '內',
    '门': '門', '问': '問', '读': '讀', '讨': '討', '论': '論', '审': '審', '联': '聯',
    '链': '鏈', '结': '結', '选': '選', '择': '擇', '确': '確', '认': '認', '应': '應',
    '务': '務', '档': '檔', '记': '記', '录': '錄', '历': '歷', '进': '進', '层': '層',
    '级': '級', '权': '權', '术': '術', '类': '類', '较': '較', '场': '場', '图': '圖',
    '线': '線', '页': '頁', '标': '標', '签': '簽', '传': '傳', '现': '現', '从': '從',
    '来': '來', '对': '對', '过': '過', '还': '還', '运': '運', '输': '輸', '变': '變',
    '处': '處', '检': '檢', '测': '測', '试': '試', '须': '須', '详': '詳', '细': '細',
    '节': '節', '约': '約', '将': '將', '数': '數', '据': '據', '没': '沒', '无': '無',
    '时': '時', '间': '間', '长': '長', '属': '屬', '证': '證', '专': '專', '暂': '暫',
    '写': '寫', '关': '關', '闭': '閉', '单': '單', '复': '複', '题': '題', '网': '網',
    '络': '絡', '资': '資', '杂': '雜', '乱': '亂', '么': '麼', '简': '簡', '并': '並',
    '远': '遠', '随': '隨', '让': '讓', '书': '書', '里': '裡',
}
SIMPLIFIED_CHARS = set(ZH_PAIRS)
TRADITIONAL_CHARS = set(ZH_PAIRS.values())
KANA_RE = re.compile(r'[\u3040-\u30ff]')
HAN_RE = re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff]')
LATIN_RE = re.compile(r'[a-záéíóúüñ]+')
ACCENT_RE = re.compile(r'[áéíóúüñ]')
EN_WORDS = set(
    'the and of to in is are was were for with that this from as on by at be '
    'should must not no only all when before after if then their there which '
    'has have its it project files file workflow template current source entry '
    'empty new real details user users contains each one two into than or '
    'these those such can cannot will would'.split())
ES_WORDS = set(
    'el la los las de del que y en un una por para con se al lo como este esta '
    'estos estas proyecto proyectos archivo archivos flujo flujos plantilla '
    'inicialización actualmente todavía ninguna ninguno cuando aparezcan según '
    'sección detallado detallada usuario usuarios debe deben puede pueden solo '
    'todos todas desde hasta sin sobre entre también más después antes durante '
    'es son está están hay sus su le les nos'.split())


def language_sample(text):
    text = re.sub(r'```.*?```', ' ', text, flags=re.S)
    text = re.sub(r'`[^`]*`', ' ', text)
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'https?://\S+', ' ', text)
    return text


def language_metrics(text):
    sample = language_sample(text)
    words = LATIN_RE.findall(sample.lower())
    return {
        'han': len(HAN_RE.findall(sample)),
        'kana': len(KANA_RE.findall(sample)),
        'simp': sum(1 for ch in sample if ch in SIMPLIFIED_CHARS),
        'trad': sum(1 for ch in sample if ch in TRADITIONAL_CHARS),
        'en': sum(1 for word in words if word in EN_WORDS),
        'es': sum(1 for word in words if word in ES_WORDS),
        'accents': len(ACCENT_RE.findall(sample.lower())),
    }


def check_language(text, locale, label='text', min_han=8):
    metrics = language_metrics(text)
    if locale == 'zh-CN':
        check(metrics['kana'] == 0, label + ' contains kana: ' + repr(metrics))
        check(metrics['han'] >= min_han, label + ' has too little Han: ' + repr(metrics))
        check(metrics['simp'] > metrics['trad'], label + ' is not simplified Chinese: ' + repr(metrics))
        check(metrics['simp'] >= 2, label + ' lacks simplified forms: ' + repr(metrics))
    elif locale == 'zh-TW':
        check(metrics['kana'] == 0, label + ' contains kana: ' + repr(metrics))
        check(metrics['han'] >= min_han, label + ' has too little Han: ' + repr(metrics))
        check(metrics['trad'] > metrics['simp'], label + ' is not traditional Chinese: ' + repr(metrics))
        check(metrics['trad'] >= 2, label + ' lacks traditional forms: ' + repr(metrics))
    elif locale == 'ja':
        check(metrics['kana'] >= 5, label + ' has too little kana: ' + repr(metrics))
        check(metrics['kana'] + metrics['han'] >= min_han, label + ' is too short for Japanese: ' + repr(metrics))
    elif locale == 'en':
        check(metrics['en'] >= 4 and metrics['en'] > metrics['es'],
              label + ' is not clearly English: ' + repr(metrics))
        check(metrics['accents'] <= 1, label + ' has unexpected Spanish accents: ' + repr(metrics))
    elif locale == 'es':
        check(metrics['es'] >= 4 and metrics['es'] > metrics['en'],
              label + ' is not clearly Spanish: ' + repr(metrics))
        check(metrics['accents'] >= 1, label + ' lacks Spanish accents: ' + repr(metrics))
    else:
        raise AssertionError('unknown locale: ' + locale)


def readme_navigation(locale, selected):
    parts = []
    for item in README_ORDER:
        if item not in selected:
            continue
        label = LANG_LABEL[item]
        if item == locale:
            parts.append('<strong>' + label + '</strong>')
        else:
            parts.append('<a href="' + README_FILES[item] + '">' + label + '</a>')
    return ' · '.join(parts)


def project_readme_file(primary, locale):
    return 'README.md' if locale == primary else 'README.' + locale + '.md'


def project_readme_files(primary, selected):
    return {
        locale: project_readme_file(primary, locale)
        for locale in README_ORDER if locale in selected
    }


def project_readme_navigation(locale, primary, selected):
    ordered = [item for item in README_ORDER if item in selected]
    if len(ordered) <= 1:
        return None
    parts = []
    for item in ordered:
        label = LANG_LABEL[item]
        if item == locale:
            parts.append('<strong>' + label + '</strong>')
        else:
            parts.append('<a href="' + project_readme_file(primary, item) + '">' + label + '</a>')
    return ' · '.join(parts)


def without_leading_nav(text):
    return re.sub(r'<p align="center">.*?</p>\s*', '', text, count=1, flags=re.S)


def leading_nav(text):
    match = re.search(r'<p align="center">\s*(.*?)\s*</p>', text, flags=re.S)
    return match.group(1) if match else ''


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


def extract_template(destination, source=None):
    destination.mkdir(parents=True, exist_ok=True)
    archive = destination.parent / (destination.name + '-template.zip')
    if archive.exists():
        archive.unlink()
    run(['git', '-C', ROOT, 'archive', '--format=zip', '-o', archive,
         SOURCE if source is None else source])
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
    t = TODO_TEXT[locale]
    mode = scenario['mode']
    local_only = mode in ('local_only_remote', 'local_only_no_remote')
    if stage == 'archived':
        remote_status = t['remote_skipped'] if local_only else t['remote_pending']
    else:
        remote_status = t['pending']
    lines = [
        '# 001 ' + t['title'],
        '',
        '- ' + t['language'] + ': ' + locale,
        '- ' + t['version'] + ': ' + MANIFEST['version'],
        '- ' + t['baseline'] + ': ' + record['baseline'],
        '- ' + t['source'] + ': ' + SOURCE,
        '- ' + t['remote'] + ': ' + (str(record['remote']) if record['remote'] else t['none']) + ' / main',
        '- ' + t['start'] + ': ' + record['baseline'],
        '- ' + t['scope'] + ': ' + t['scope_value'],
        '- ' + t['modules'] + ': ' + (', '.join(scenario['select']) or t['none']),
        '- ' + t['omitted'] + ': ' + (', '.join(scenario['omit']) or t['none']),
        '- ' + t['omission_evidence'] + ': ' + (
            json.dumps(scenario.get('omission_evidence', {}), ensure_ascii=False, sort_keys=True)
            if scenario.get('omission_evidence') else t['none']),
        '- ' + t['properties'] + ': ' + json.dumps(scenario['properties'], ensure_ascii=False, sort_keys=True),
        '- ' + t['sha'] + ': ' + (report['output_sha256'] if report else t['pending']),
        '- ' + t['local'] + ': ' + (t['passed'] if stage == 'archived' else t['pending']),
        '- ' + t['remote_status'] + ': ' + remote_status,
        '- ' + t['completion'] + ': ' + t['completion_value'],
        '- ' + t['status'] + ': ' + (t['archived'] if stage == 'archived' else t['in_progress']),
    ]
    preserved = sorted(set(scenario.get('user_files', {})) | set(scenario.get('modify_files', {})))
    lines.append('- ' + t['preserved'] + ': ' + (', '.join(preserved) or t['none']))
    if scenario.get('trigger'):
        lines.append('- ' + t['trigger'] + ': ' + scenario['trigger'])
    text = '\n'.join(lines) + '\n'
    active = project / 'docs/todo/001-initialization.md'
    completed = project / 'docs/todo/completed/001-initialization.md'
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
                      output=None, verify=None, omission_evidence_path=None):
    args = [
        sys.executable, '-B', 'bootstrap/assemble.py', '--locale', locale,
        '--source', source, '--select', *select,
    ]
    if omit:
        args += ['--omit', *omit]
    if omission_evidence_path:
        args += ['--omit-evidence', str(omission_evidence_path)]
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


def prepare_candidate(project, root, name, locale, select, omit, properties, source,
                      omission_evidence=None):
    folder = root / 'candidates' / name
    folder.mkdir(parents=True, exist_ok=True)
    props_path = folder / 'properties.json'
    write_text(props_path, json.dumps(properties, ensure_ascii=False, sort_keys=True) + '\n')
    evidence_path = None
    if omission_evidence:
        evidence_path = folder / 'omission-evidence.json'
        write_text(evidence_path, json.dumps(
            omission_evidence, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    candidate = folder / 'rules.md'
    base = assembler_command(project, locale, select, omit, props_path, source,
                             omission_evidence_path=evidence_path)
    plan = json.loads(run(base, cwd=project).stdout)
    written = json.loads(run(base + ['--output', str(candidate)], cwd=project).stdout)
    verified = json.loads(run(base + ['--verify', str(candidate)], cwd=project).stdout)
    check(plan['output_sha256'] == written['output_sha256'] == verified['output_sha256'],
          'assembler plan/output/verify digest mismatch')
    check(sha256(candidate.read_bytes()) == plan['output_sha256'],
          'candidate bytes do not match reported SHA-256')
    return candidate, verified


def readme_text(project_name, locale, selected, primary):
    navigation = project_readme_navigation(locale, primary, selected)
    if navigation:
        return '<h1 align="center">%s</h1>\n\n<p align="center">\n  %s\n</p>\n\n%s\n' % (
            project_name, navigation, README_DESCRIPTION[locale])
    return '<h1 align="center">%s</h1>\n\n%s\n' % (project_name, README_DESCRIPTION[locale])


def install_readmes(project, scenario):
    primary = scenario['locale']
    selected = set(scenario['readme_locales'])
    check(primary in selected, 'primary README locale is not selected')
    requested = project_readme_files(primary, selected)
    custom = set(scenario.get('modify_files', {})) | set(scenario.get('user_files', {}))
    removed = []
    preserved = []
    for locale, rel in requested.items():
        path = project / rel
        if rel in custom:
            preserved.append(rel)
            continue
        if path.exists() and not (rel in SOURCE_TREE and file_blob(path) == SOURCE_TREE[rel]):
            preserved.append(rel)
            continue
        write_text(path, readme_text(scenario['project_name'], locale, selected, primary))
    target_paths = set(requested.values())
    for locale in README_ORDER:
        rel = README_FILES[locale]
        if rel in target_paths:
            continue
        path = project / rel
        if not path.exists():
            continue
        if rel in custom:
            preserved.append(rel)
            continue
        if rel in SOURCE_TREE and file_blob(path) == SOURCE_TREE[rel]:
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
    gitattributes = project / '.gitattributes'
    if gitattributes.exists():
        rel = '.gitattributes'
        if rel in SOURCE_TREE and file_blob(gitattributes) == SOURCE_TREE[rel]:
            gitattributes.unlink()
            removed.append(rel)
        else:
            preserved.append(rel)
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


def parse_generated_readme(text):
    match = re.fullmatch(
        r'<h1 align="center">(.*?)</h1>\n\n(?:<p align="center">\n  (.*?)\n</p>\n\n)?(.*)\n',
        text, flags=re.S)
    check(match is not None, 'generated README structure is invalid')
    return match.groups()


def allowed_root_readme_names(scenario):
    names = set(project_readme_files(scenario['locale'], set(scenario['readme_locales'])).values())
    for rel in set(scenario.get('user_files', {})) | set(scenario.get('modify_files', {})):
        if '/' not in rel and re.fullmatch(r'README(?:\.[A-Za-z-]+)?\.md', rel):
            names.add(rel)
    return names


def worktree_root_readme_names(project):
    return {
        path.name for path in project.iterdir()
        if path.is_file() and re.fullmatch(r'README(?:\.[A-Za-z-]+)?\.md', path.name)
    }


def index_root_readme_names(project):
    return {
        rel for rel in git_out(project, 'ls-files').splitlines()
        if '/' not in rel and re.fullmatch(r'README(?:\.[A-Za-z-]+)?\.md', rel)
    }


def tree_root_readme_names(paths):
    return {
        rel for rel in paths
        if '/' not in rel and re.fullmatch(r'README(?:\.[A-Za-z-]+)?\.md', rel)
    }


def verify_readme_delivery(project, scenario, committed=False):
    expected = allowed_root_readme_names(scenario)
    check(worktree_root_readme_names(project) == expected,
          'root README worktree set differs from the requested/default single-language set')
    check(index_root_readme_names(project) == expected,
          'root README index set differs from the requested/default single-language set')
    verify_readmes(project, scenario)
    if committed:
        head_names = tree_root_readme_names(
            git_out(project, 'ls-tree', '-r', '--name-only', 'HEAD').splitlines())
        check(head_names == expected,
              'root README HEAD tree set differs from the requested/default single-language set')


def verify_readmes(project, scenario):
    primary = scenario['locale']
    selected = set(scenario['readme_locales'])
    check(primary in selected, 'primary README locale is not selected')
    custom = dict(scenario.get('user_files', {}))
    custom.update(scenario.get('modify_files', {}))
    requested = project_readme_files(primary, selected)
    target_paths = set(requested.values())
    for locale, rel in requested.items():
        path = project / rel
        check(path.exists(), 'selected README is missing: ' + rel)
        if rel in custom:
            check(path.read_text(encoding='utf-8') == custom[rel],
                  'custom README content changed: ' + rel)
            continue
        title, nav, body = parse_generated_readme(path.read_text(encoding='utf-8'))
        check(title == scenario['project_name'], 'README title is not the project name: ' + rel)
        check(nav == expected_project_readme_navigation(primary, locale, selected),
              'README navigation does not match selected languages: ' + rel)
        check(body == EXPECTED_README_DESCRIPTION[locale], 'README body differs from expected language: ' + rel)
        if nav is not None:
            expected_links = {
                project_readme_file(primary, item): LANG_LABEL[item]
                for item in README_ORDER if item in selected and item != locale
            }
            links = dict(re.findall(r'<a href="([^"]+)">([^<]+)</a>', nav))
            check(links == expected_links, 'README language links are incorrect: ' + rel)
            check('<strong>' + LANG_LABEL[locale] + '</strong>' in nav,
                  'README current language is not marked: ' + rel)
            for target in expected_links:
                check((project / target).exists(), 'README language link target is missing: ' + target)
        check_language(body, locale, 'README ' + rel)
        for other in README_ORDER:
            if other != locale:
                check(EXPECTED_README_DESCRIPTION[other] not in body,
                      'README contains another language body: ' + rel)
    for locale in README_ORDER:
        rel = README_FILES[locale]
        if rel in target_paths:
            continue
        path = project / rel
        if not path.exists():
            continue
        if rel in custom:
            check(path.read_text(encoding='utf-8') == custom[rel],
                  'custom unrequested README changed: ' + rel)
        else:
            check(not (rel in SOURCE_TREE and file_blob(path) == SOURCE_TREE[rel]),
                  'unneeded template README remains: ' + rel)
    for rel, text in custom.items():
        if re.fullmatch(r'README(?:\.[A-Za-z-]+)?\.md', rel):
            check((project / rel).exists() and (project / rel).read_text(encoding='utf-8') == text,
                  'custom README was not preserved: ' + rel)


def verify_todo(project, scenario, report, record):
    locale = scenario['locale']
    t = EXPECTED_TODO_TEXT[locale]
    text = (project / 'docs/todo/completed/001-initialization.md').read_text(encoding='utf-8')
    check(text.splitlines()[0] == '# 001 ' + t['title'], 'setup todo title is not localized')
    local_only = scenario['mode'] in ('local_only_remote', 'local_only_no_remote')
    preserved = sorted(set(scenario.get('user_files', {})) | set(scenario.get('modify_files', {})))
    expected = {
        t['language']: locale,
        t['version']: MANIFEST['version'],
        t['baseline']: record['baseline'],
        t['source']: SOURCE,
        t['remote']: (str(record['remote']) if record['remote'] else t['none']) + ' / main',
        t['start']: record['baseline'],
        t['scope']: t['scope_value'],
        t['modules']: ', '.join(scenario['select']) or t['none'],
        t['omitted']: ', '.join(scenario['omit']) or t['none'],
        t['properties']: json.dumps(scenario['properties'], ensure_ascii=False, sort_keys=True),
        t['sha']: report['output_sha256'],
        t['local']: t['passed'],
        t['remote_status']: t['remote_skipped'] if local_only else t['remote_pending'],
        t['completion']: t['completion_value'],
        t['status']: t['archived'],
        t['preserved']: ', '.join(preserved) or t['none'],
    }
    for label, value in expected.items():
        check('- ' + label + ': ' + value in text.splitlines(),
              'setup todo field is missing or not localized: ' + label)
    if scenario.get('trigger'):
        check('- ' + t['trigger'] + ': ' + scenario['trigger'] in text.splitlines(),
              'setup todo trigger field is not localized')
    check_language(text, locale, 'setup todo')


def verify_project_language(project, scenario, candidate, report, record):
    locale = scenario['locale']
    agents = (project / 'AGENTS.md').read_text(encoding='utf-8')
    check_language(agents, locale, 'installed AGENTS.md')
    check('locale: ' + locale in agents and MANIFEST['version'] in agents,
          'installed AGENTS.md markers are incomplete')
    rules = (project / 'docs/RULES.md').read_text(encoding='utf-8')
    check_language(rules, locale, 'docs/RULES.md', min_han=30)
    check('AI Coding Rules ' + MANIFEST['version'] in rules,
          'installed rules version marker is missing')
    check((project / 'docs/RULES.md').read_bytes() == candidate.read_bytes(),
          'installed rules do not match the candidate')
    for key, rel in (('code', 'docs/code-map/INDEX.md'), ('flow', 'docs/flow-map/INDEX.md')):
        text = (project / rel).read_text(encoding='utf-8')
        check(text == EXPECTED_MAP_TEXT[locale][key], 'map content is not localized correctly: ' + rel)
        check_language(text, locale, rel)
    verify_todo(project, scenario, report, record)
    verify_readmes(project, scenario)


def is_standard_scenario(scenario):
    return (
        not scenario.get('user_files')
        and not scenario.get('modify_files')
        and scenario['readme_locales'] == [scenario['locale']]
        and scenario.get('properties', {}).get('readme', 'disabled') == 'disabled'
    )


def verify_standard_tree(project):
    files = set()
    dirs = set()
    for path in project.rglob('*'):
        rel = path.relative_to(project)
        if '.git' in rel.parts:
            continue
        if path.is_dir():
            dirs.add(rel.as_posix())
        else:
            files.add(rel.as_posix())
    check(files == STANDARD_INIT_FILES,
          'standard initialized file set differs: ' + repr(sorted(files)))
    check(dirs == STANDARD_INIT_DIRS,
          'standard initialized directory set differs: ' + repr(sorted(dirs)))


def parse_documented_directory_tree(block):
    files = set()
    dirs = set()
    stack = []
    for line in block.splitlines():
        if not line.strip():
            continue
        prefix_len = 0
        while line[prefix_len:prefix_len + 4] in ('│   ', '    '):
            prefix_len += 4
        rest = line[prefix_len:]
        if rest.startswith(('├── ', '└── ')):
            name = rest[4:].strip()
            parent = stack[:prefix_len // 4 + 1]
        else:
            check(prefix_len == 0, 'invalid root entry in documented directory tree: ' + line)
            name = rest.strip()
            parent = []
        check(bool(name), 'empty entry in documented directory tree')
        if name.endswith('/'):
            path = '/'.join(parent + [name[:-1]])
            check(path not in dirs, 'duplicate documented directory: ' + path)
            dirs.add(path)
            stack = parent + [name[:-1]]
        else:
            path = '/'.join(parent + [name])
            check(path not in files, 'duplicate documented file: ' + path)
            files.add(path)
            stack = parent
    return files, dirs


def documented_initialized_tree(text):
    blocks = re.findall(r'```text\n(.*?)\n```', text, flags=re.S)
    matches = [block for block in blocks
               if 'AGENTS.md' in block.splitlines() and '├── RULES.md' in block.splitlines()]
    check(len(matches) == 1, 'README must contain exactly one initialized directory example')
    return parse_documented_directory_tree(matches[0])


def initialization_staging_allowed(project, scenario, staged):
    targets = set(project_readme_files(
        scenario['locale'], set(scenario['readme_locales'])).values())
    allowed_files = targets | {
        'AGENTS.md',
        'docs/RULES.md',
        'docs/code-map/INDEX.md',
        'docs/flow-map/INDEX.md',
        'docs/todo/completed/001-initialization.md',
    }
    for rel in staged:
        if rel in allowed_files:
            continue
        if rel == '.gitattributes':
            if not (project / rel).exists():
                continue
            return False
        if rel in README_FILES.values():
            if rel not in targets and not (project / rel).exists():
                continue
            return False
        if rel.startswith(('languages/', 'bootstrap/')):
            if rel in SOURCE_TREE and not (project / rel).exists():
                continue
            return False
        return False
    return True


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
    check('docs/todo/completed/001-initialization.md' in remote_tree,
          'archived setup todo is missing from the remote tree')
    check(all(path in remote_tree for path in ('docs/code-map/INDEX.md', 'docs/flow-map/INDEX.md')),
          'remote maps are incomplete')
    check(tree_root_readme_names(remote_tree) == allowed_root_readme_names(scenario),
          'remote root README set differs from the requested/default single-language set')
    primary = scenario['locale']
    requested = project_readme_files(primary, set(scenario['readme_locales']))
    target_paths = set(requested.values())
    for locale in README_ORDER:
        if locale not in requested:
            continue
        rel = requested[locale]
        check(rel in remote_tree, 'selected README is missing on the remote: ' + rel)
        if rel in SOURCE_TREE:
            check(remote_tree[rel] != SOURCE_TREE[rel],
                  'selected README is still an unmodified template copy: ' + rel)
    for path, blob in remote_tree.items():
        if (path.startswith('languages/') or path.startswith('bootstrap/')) and SOURCE_TREE.get(path) == blob:
            raise AssertionError('unmodified template file remains on the remote: ' + path)
    if ('.gitattributes' in remote_tree
            and '.gitattributes' not in scenario.get('modify_files', {})
            and '.gitattributes' not in scenario.get('user_files', {})):
        raise AssertionError('unmodified template .gitattributes remains on the remote')
    for locale in README_ORDER:
        rel = README_FILES[locale]
        if rel in target_paths:
            continue
        if rel in remote_tree and SOURCE_TREE.get(rel) == remote_tree[rel]:
            raise AssertionError('unused template README remains on the remote: ' + rel)
    for rel in sorted(set(scenario.get('user_files', {})) | set(scenario.get('modify_files', {}))):
        check(rel in remote_tree and remote_tree[rel] == record['baseline_tree'][rel],
              'preserved user/modified file changed on the remote: ' + rel)
    content_paths = [
        'AGENTS.md', 'docs/RULES.md',
        'docs/code-map/INDEX.md', 'docs/flow-map/INDEX.md',
        'docs/todo/completed/001-initialization.md',
    ] + [requested[locale] for locale in README_ORDER if locale in requested]
    for rel in content_paths:
        check(remote_tree.get(rel) == file_blob(project / rel),
              'remote content differs from local verified content: ' + rel)
    check(git_out(project, 'status', '--porcelain') == '', 'worktree is not clean after push')
    return remote_head


def finish_initialization(project, scenario, candidate, report, root, record):
    agents_bytes = install_root_agents(project, scenario['locale'])
    left = leftover_template_files(project)
    check(not left, 'unmodified template files remain: ' + repr(left))
    for locale in README_ORDER:
        check(not unmodified_readme_copy(project, locale),
              'template README remains: ' + README_FILES[locale])
    check((project / 'docs/RULES.md').read_bytes() == candidate.read_bytes(),
          'installed rules do not match the verified candidate')
    check(all((project / path).exists() for path in ('docs/code-map/INDEX.md', 'docs/flow-map/INDEX.md')),
          'maps are missing')
    for path in ('docs/design/product', 'docs/design/technical'):
        check((project / path).is_dir(), 'original design directory missing: ' + path)
    for rel in sorted(set(scenario.get('user_files', {})) | set(scenario.get('modify_files', {}))):
        path = project / rel
        check(path.exists() and file_blob(path) == record['baseline_tree'][rel],
              'preserved user/modified file changed: ' + rel)
    if '.gitattributes' in scenario.get('user_files', {}) or '.gitattributes' in scenario.get('modify_files', {}):
        path = project / '.gitattributes'
        check(path.exists() and file_blob(path) == record['baseline_tree']['.gitattributes'],
              'preserved custom .gitattributes changed')
    else:
        check(not (project / '.gitattributes').exists(),
              'unmodified template .gitattributes remains after cleanup')
    scanned = secret_scan(project)
    check(not scanned, 'secret-like content found: ' + repr(scanned))
    write_todo(project, scenario, 'archived', report, record)
    verify_project_language(project, scenario, candidate, report, record)
    if is_standard_scenario(scenario):
        verify_standard_tree(project)
    for rel, text in scenario.get('_injected_business_artifacts', {}).items():
        write_text(project / rel, text)
    git(project, 'add', '-A')
    staged = [line for line in git_out(project, 'diff', '--cached', '--name-only').splitlines() if line]
    check(initialization_staging_allowed(project, scenario, staged),
          'staged path outside initialization scope: ' + repr(staged))
    verify_readme_delivery(project, scenario)
    git(project, 'commit', '-m', 'Initialize project from AI Coding Rules ' + VERSION)
    record['init_commit'] = git_out(project, 'rev-parse', 'HEAD')
    record['staged'] = staged
    check(git_out(project, 'status', '--porcelain') == '', 'worktree is not clean after commit')
    verify_readme_delivery(project, scenario, committed=True)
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
        if rel.startswith('README'):
            continue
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
            (remote / 'hooks/pre-receive').chmod(0o755)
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
        scenario['omit'], scenario['properties'], SOURCE,
        scenario.get('omission_evidence'))
    write_bytes(project / 'docs/RULES.md', candidate.read_bytes())
    install_readmes(project, scenario)
    write_text(project / 'docs/code-map/INDEX.md', MAP_TEXT[scenario['locale']]['code'])
    write_text(project / 'docs/flow-map/INDEX.md', MAP_TEXT[scenario['locale']]['flow'])
    write_todo(project, scenario, 'in_progress', report, record)
    if scenario['mode'] == 'recovery_push_fail':
        record['partial_cleanup_deleted'] = simulate_partial_cleanup(project, scenario)
        restored = restore_missing_template(project, record)
        record['restored_from_baseline'] = restored
        candidate, report = prepare_candidate(
            project, root, scenario['name'] + '-resume', scenario['locale'],
            scenario['select'], scenario['omit'], scenario['properties'], SOURCE,
            scenario.get('omission_evidence'))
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
    new_content = list(theirs[:next(
        index for index, line in enumerate(theirs)
        if line.startswith('<!-- AI-Coding-Rules provenance:'))])
    while new_content and not new_content[0].strip():
        new_content.pop(0)
    while new_content and not new_content[-1].strip():
        new_content.pop()
    replacement = []
    if custom:
        replacement.extend(custom)
    if new_content:
        if replacement:
            replacement.append('\n')
        replacement.extend(new_content)
    if replacement:
        replacement.append('\n')
    replacement.extend(theirs[
        next(index for index, line in enumerate(theirs)
             if line.startswith('<!-- AI-Coding-Rules provenance:')):])
    result = ''.join(lines[:start] + replacement + lines[end + 1:])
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
        'readme_locales': ['zh-CN'],
        'user_files': {'PROJECT-NOTES.md': 'User-maintained notes for the workflow project.\n'},
    },
    {
        'name': 'desktop-exclude-updater-zh',
        'locale': 'zh-CN',
        'project_name': 'Workflow Single README',
        'select': ['products/desktop', 'platforms/windows'],
        'omit': ['features/updater'],
        'omission_evidence': {'features/updater': {
            'kind': 'user_explicit',
            'basis': 'User explicitly confirmed excluding only the updater while retaining the installer and all other defaults.',
            'quote': '我明确确认：只需要安装程序，不需要软件内自动更新或更新检查；其他默认能力保留。',
            'confirmed': True,
        }},
        'properties': {'updater': 'disabled', 'readme': 'disabled'},
        'mode': 'push',
        'readme_locales': ['zh-CN'],
    },
    {
        'name': 'website-seo-en',
        'locale': 'en',
        'project_name': 'Workflow Website',
        'select': ['features/seo'],
        'omit': [],
        'properties': {},
        'mode': 'local_only_remote',
        'readme_locales': ['en'],
        'user_files': {'languages/user-notes.txt': 'User-owned note inside the template tree.\n'},
        'modify_files': {
            'README.md': '# Workflow Website\n\nUser-customized README to preserve.\n',
        },
    },
    {
        'name': 'mobile-android-zh-tw',
        'locale': 'zh-TW',
        'project_name': 'Workflow Mobile',
        'select': ['products/mobile', 'platforms/android'],
        'omit': ['features/i18n'],
        'omission_evidence': {'features/i18n': {
            'kind': 'user_explicit',
            'basis': 'Test fixture: the user explicitly confirmed excluding product UI localization.',
            'quote': 'I explicitly confirm: do not localize the product UI in this test project.',
            'confirmed': True,
        }},
        'properties': {'ui_i18n': 'disabled'},
        'mode': 'push',
        'readme_locales': ['zh-TW'],
    },
    {
        'name': 'mcp-ja',
        'locale': 'ja',
        'project_name': 'Workflow MCP',
        'select': ['products/mcp'],
        'omit': [],
        'properties': {},
        'mode': 'push',
        'readme_locales': ['ja'],
    },
    {
        'name': 'unknown-es',
        'locale': 'es',
        'project_name': 'Workflow Generic Init',
        'select': [],
        'omit': [],
        'properties': {},
        'mode': 'push',
        'readme_locales': ['es'],
    },
    {
        'name': 'mixed-en',
        'locale': 'en',
        'project_name': 'Workflow Mixed',
        'select': ['products/website', 'products/desktop', 'platforms/windows',
                   'platforms/macos', 'features/seo'],
        'omit': [],
        'properties': {
            'product': 'other',
            'readme': 'partial',
            'areas': {'readme': 'English, Simplified Chinese and Japanese READMEs only'},
        },
        'mode': 'push',
        'readme_locales': ['zh-CN', 'en', 'ja'],
        'modify_files': {
            'languages/ja/features/api.md': '## API contracts\n\nUser-modified template file; preserve it.\n',
            '.gitattributes': '*.py text eol=lf\n*.md text eol=lf\n',
            'README.es.md': '# Workflow Mixed\n\nUser-customized Spanish README to preserve.\n',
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
        'readme_locales': ['en'],
    },
    {
        'name': 'first-task-cli-en',
        'locale': 'en',
        'project_name': 'Workflow CLI',
        'select': ['products/cli', 'platforms/linux'],
        'omit': [],
        'properties': {
            'readme': 'partial',
            'areas': {'readme': 'English and Simplified Chinese READMEs only'},
        },
        'mode': 'local_only_no_remote',
        'readme_locales': ['zh-CN', 'en'],
        'trigger': ('First actionable development task triggered this one-time initialization; '
                    'the user explicitly requested English and Simplified Chinese READMEs; '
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


def create_v261_fixture(root):
    result = run(['git', '-C', ROOT, 'cat-file', '-e', V261_BASELINE + '^{commit}'],
                 check=False)
    check(result.returncode == 0,
          'v2.6.1 baseline commit is not available (full Git history is required): ' +
          V261_BASELINE)
    fixture = root / 'fixtures' / 'v2.6.1-template'
    extract_template(fixture, V261_BASELINE)
    return fixture


def legacy_v261_readme(project_name, locale):
    navigation = readme_navigation(locale, set(README_ORDER))
    return '<h1 align="center">%s</h1>\n\n<p align="center">\n  %s\n</p>\n\n%s\n' % (
        project_name, navigation, README_DESCRIPTION[locale])


def create_synthetic_fixture(root):
    fixture = root / 'fixtures' / 'v2.7-synthetic-template'
    extract_template(fixture)
    for locale in MANIFEST['locales']:
        for rel in ('RULES.md', 'AGENTS.md'):
            path = fixture / 'languages' / locale / rel
            text = path.read_text(encoding='utf-8')
            text = text.replace('AI Coding Rules ' + VERSION, 'AI Coding Rules ' + SYNTHETIC_VERSION)
            text = text.replace('release: ' + RELEASE_MARKER, 'release: ' + SYNTHETIC_VERSION)
            write_text(path, text)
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
               (fixture / 'AGENTS.md').read_text(encoding='utf-8')
               .replace('AI Coding Rules ' + VERSION, 'AI Coding Rules ' + SYNTHETIC_VERSION)
               .replace('release: ' + RELEASE_MARKER, 'release: ' + SYNTHETIC_VERSION))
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


def project_file_snapshot(project):
    result = {}
    for path in project.rglob('*'):
        if not path.is_file():
            continue
        rel = path.relative_to(project)
        if '.git' in rel.parts:
            continue
        result[rel.as_posix()] = sha256(path.read_bytes())
    return result


def extension_properties(locale):
    return {
        'auto_local_ci': 'disabled',
        'auto_version_push': 'disabled',
        'new_tab': 'partial',
        'areas': {'new_tab': EXTENSION_AREA[locale]},
        'git_commit_auth': {'mode': 'standing', 'details': EXTENSION_AUTH[locale]},
    }


def properties_from_provenance(metadata):
    properties = dict(metadata.get('properties', {}))
    auth_details = metadata.get('auth_details', {})
    for key in ('git_commit_auth', 'git_push_auth', 'release_auth'):
        if properties.get(key) == 'standing':
            properties[key] = {'mode': 'standing', 'details': auth_details[key]}
    if metadata.get('areas'):
        properties['areas'] = dict(metadata['areas'])
    return properties


def verify_extension_source(source_root, source_commit, expected_version, locale):
    check(source_root.is_dir(), 'upstream source is unavailable: ' + str(source_root))
    manifest_path = source_root / 'bootstrap/manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    check(manifest.get('version') == expected_version,
          'source version differs from current version: ' + repr(manifest.get('version')))
    check(git_out(source_root, 'rev-parse', 'HEAD') == source_commit,
          'source checkout HEAD differs from the expected commit')
    check(git_out(source_root, 'status', '--porcelain') == '',
          'source checkout is not clean')
    release_marker = 'pending' if expected_version.endswith('-candidate') else expected_version
    for rel in ('RULES.md', 'AGENTS.md'):
        header = (source_root / 'languages' / locale / rel).read_text(encoding='utf-8')[:600]
        check('AI Coding Rules ' + expected_version in header,
              'source language marker does not match ' + expected_version + ': ' + rel)
        check('release: ' + release_marker in header,
              'source release marker does not match ' + expected_version + ': ' + rel)
    spec = manifest['locales'][locale]
    for rel, expected_blob in spec['blobs'].items():
        data = (source_root / 'languages' / locale / rel).read_bytes().replace(b'\r\n', b'\n')
        check(blob_hash(data) == expected_blob, 'source module hash differs: ' + rel)
    return manifest


def extend_same_version(project, source_root, expected_source, expected_version, locale,
                        add_modules, work_root, attempt, authorized=True, required_text=None,
                        property_updates=None, authorization_todo=None,
                        authorization_record=None):
    check(authorized, 'same-version module authorization is missing')
    verify_extension_source(source_root, expected_source, expected_version, locale)
    current_path = project / 'docs/RULES.md'
    current = current_path.read_text(encoding='utf-8')
    release_marker = 'pending' if expected_version.endswith('-candidate') else expected_version
    check('AI Coding Rules ' + expected_version in current[:600],
          'current rule version marker does not match ' + expected_version)
    check('release: ' + release_marker in current[:600],
          'current rule release marker does not match ' + expected_version)
    metadata = provenance(current)
    check(metadata['source'] == expected_source,
          'current source record differs from the expected source')
    properties = properties_from_provenance(metadata)
    new_properties = dict(properties)
    if property_updates:
        new_properties.update(property_updates)
    old_candidate, _ = prepare_candidate(
        source_root, work_root, attempt + '-official-old', locale,
        metadata['selected'], metadata['omitted'], properties, expected_source,
        metadata.get('omission_evidence'))
    new_selected = list(metadata['selected'])
    for module in add_modules:
        if module not in new_selected:
            new_selected.append(module)
    new_candidate, new_report = prepare_candidate(
        source_root, work_root, attempt + '-official-new', locale,
        new_selected, metadata['omitted'], new_properties, expected_source,
        metadata.get('omission_evidence'))
    merge_result = run_bytes(
        ['git', 'merge-file', '-p', current_path, old_candidate, new_candidate],
        check=False)
    if merge_result.returncode == 0:
        merged = merge_result.stdout.decode('utf-8')
    elif merge_result.returncode == 1:
        merged = resolve_provenance_conflict(merge_result.stdout.decode('utf-8'))
    else:
        raise RuntimeError('same-version three-way merge failed: ' +
                           merge_result.stderr.decode('utf-8', 'replace'))
    check('AI Coding Rules ' + expected_version in merged[:600],
          'merged rule version marker does not match ' + expected_version)
    if required_text is not None:
        check(merged.count(required_text) == 1,
              'custom rule content was not preserved exactly once')
    write_text(current_path, merged)
    if authorization_todo:
        check(authorization_todo.startswith('docs/todo/'),
              'authorized task record must be a todo file')
        check(authorization_record is not None,
              'authorized todo content is missing')
        write_text(project / authorization_todo, authorization_record)
    return {
        'merged': merged,
        'metadata': provenance(merged),
        'new_report': new_report,
    }


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='acr-workflow-'))
        self.addCleanup(remove_tree, self.root)

    def test_same_version_module_extension(self):
        fixture, fixture_source = create_synthetic_fixture(self.root)
        bad_hash_source = self.root / 'fixtures' / 'bad-hash-source'
        shutil.copytree(fixture, bad_hash_source)
        write_text(bad_hash_source / 'languages' / 'zh-CN' / 'features' / 'security.md',
                   (bad_hash_source / 'languages' / 'zh-CN' / 'features' / 'security.md').read_text(
                       encoding='utf-8').rstrip('\n') + '\n- Unexpected local change.\n')
        git(bad_hash_source, 'add', '-A')
        git(bad_hash_source, 'commit', '-m', 'Change module without updating manifest')
        bad_hash_commit = git_out(bad_hash_source, 'rev-parse', 'HEAD')
        expected_base_selected = sorted(EXTENSION_SELECT)
        expected_expanded_selected = sorted(set(EXTENSION_SELECT + EXTENSION_ADD))
        expected_omitted = sorted(EXTENSION_OMIT)
        for locale in README_ORDER:
            with self.subTest(locale=locale):
                scenario = {
                    'name': 'extension-' + locale,
                    'locale': locale,
                    'project_name': 'Extension ' + locale,
                    'select': list(EXTENSION_SELECT),
                    'omit': list(EXTENSION_OMIT),
                    'omission_evidence': dict(EXTENSION_OMISSION_EVIDENCE),
                    'properties': extension_properties(locale),
                    'mode': 'local_only_no_remote',
                    'readme_locales': [locale],
                }
                record = run_initialization_scenario(self.root, scenario)
                project = record['project']
                rules_path = project / 'docs/RULES.md'
                custom = EXTENSION_CUSTOM[locale]
                todo_rel = 'docs/todo/002-extension.md'
                todo_initial = (
                    '# Module extension authorization\n\n'
                    '- Requested modules: features/seo, platforms/macos\n'
                    '- Status: authorized; verification pending.\n')
                todo_final = (
                    '# Module extension authorization\n\n'
                    '- Requested modules: features/seo, platforms/macos\n'
                    '- Status: source verified; rules and provenance updated.\n')
                custom_rules = insert_before_provenance(
                    rules_path.read_text(encoding='utf-8'), custom)
                write_text(rules_path, custom_rules)
                write_text(project / todo_rel, todo_initial)
                git(project, 'add', 'docs/RULES.md', todo_rel)
                git(project, 'commit', '-m', 'Add project custom rule and extension authorization')
                base_metadata = provenance(custom_rules)
                check(base_metadata['selected'] == expected_base_selected,
                      'base selected modules differ: ' + repr(base_metadata['selected']))
                check(base_metadata['omitted'] == expected_omitted,
                      'base omitted modules differ: ' + repr(base_metadata['omitted']))
                check(base_metadata['omission_evidence'] == EXTENSION_OMISSION_EVIDENCE,
                      'base omission evidence differs')
                check(base_metadata['modules'] == EXTENSION_BASE_MODULES,
                      'base module closure differs: ' + repr(base_metadata['modules']))
                before = project_file_snapshot(project)
                work_root = self.root / 'extensions' / locale
                result = extend_same_version(
                    project, ROOT, SOURCE, VERSION, locale, EXTENSION_ADD, work_root,
                    'first', required_text=custom, property_updates={'seo': 'enabled'},
                    authorization_todo=todo_rel, authorization_record=todo_final)
                metadata = result['metadata']
                check(metadata['source'] == SOURCE, 'extension source changed')
                check(metadata['selected'] == expected_expanded_selected,
                      'expanded selected modules differ: ' + repr(metadata['selected']))
                check(metadata['omitted'] == expected_omitted,
                      'extension changed omitted modules: ' + repr(metadata['omitted']))
                check(metadata['omission_evidence'] == EXTENSION_OMISSION_EVIDENCE,
                      'extension changed omission evidence')
                check(metadata['modules'] == EXTENSION_MODULES,
                      'expanded module closure differs: ' + repr(metadata['modules']))
                expected_properties = extension_properties(locale)
                check(metadata['properties']['seo'] == 'enabled',
                      'newly authorized capability property was not enabled')
                check(metadata['properties']['new_tab'] == 'partial',
                      'new_tab property was not preserved')
                for key, value in base_metadata['properties'].items():
                    if key == 'seo':
                        continue
                    check(metadata['properties'][key] == value,
                          'unrelated property changed: ' + key)
                check(metadata['properties']['git_commit_auth'] == 'standing',
                      'authorization property was not preserved')
                check(metadata['auth_details']['git_commit_auth'] ==
                      expected_properties['git_commit_auth']['details'],
                      'authorization details were not preserved')
                check(metadata['areas']['new_tab'] == expected_properties['areas']['new_tab'],
                      'property area was not preserved')
                check(result['merged'].count(custom) == 1,
                      'custom rule was not preserved exactly once')
                heading_lines = result['merged'].splitlines()
                for module in EXTENSION_MODULES:
                    heading = (ROOT / 'languages' / locale / (module + '.md')).read_text(
                        encoding='utf-8').splitlines()[0]
                    check(heading_lines.count(heading) == 1,
                          'module heading is missing or duplicated: ' + module)
                omitted_heading = (ROOT / 'languages' / locale / 'features' / 'updater.md').read_text(
                    encoding='utf-8').splitlines()[0]
                check(omitted_heading not in heading_lines,
                      'omitted module reappeared after extension')
                check(result['merged'].splitlines()[:3] == custom_rules.splitlines()[:3],
                      'version or source marker changed during same-version extension')
                after = project_file_snapshot(project)
                check(set(after) == set(before),
                      'extension added or removed project files')
                changed = sorted(rel for rel in before if before[rel] != after[rel])
                check(changed == ['docs/RULES.md', todo_rel],
                      'extension modified unexpected files: ' + repr(changed))
                check((project / todo_rel).read_text(encoding='utf-8') == todo_final,
                      'authorized extension todo was not updated')
                repeat = extend_same_version(
                    project, ROOT, SOURCE, VERSION, locale, EXTENSION_ADD, work_root,
                    'repeat', required_text=custom, property_updates={'seo': 'enabled'},
                    authorization_todo=todo_rel, authorization_record=todo_final)
                check(repeat['merged'] == result['merged'],
                      'repeated extension is not idempotent')
                check(project_file_snapshot(project) == after,
                      'repeated extension changed files')
                failure_snapshot = project_file_snapshot(project)
                with self.assertRaises(AssertionError):
                    extend_same_version(
                        project, ROOT, fixture_source, VERSION, locale, EXTENSION_ADD,
                        work_root, 'wrong-commit', required_text=custom,
                        authorization_todo=todo_rel, authorization_record=todo_final)
                with self.assertRaises(AssertionError):
                    extend_same_version(
                        project, fixture, fixture_source, VERSION, locale, EXTENSION_ADD,
                        work_root, 'wrong-version', required_text=custom,
                        authorization_todo=todo_rel, authorization_record=todo_final)
                with self.assertRaises(AssertionError):
                    extend_same_version(
                        project, self.root / 'missing-source', SOURCE, VERSION, locale,
                        EXTENSION_ADD, work_root, 'fetch-failure', required_text=custom,
                        authorization_todo=todo_rel, authorization_record=todo_final)
                with self.assertRaises(AssertionError):
                    extend_same_version(
                        project, ROOT, SOURCE, VERSION, locale, EXTENSION_ADD, work_root,
                        'unauthorized', authorized=False, required_text=custom,
                        authorization_todo=todo_rel, authorization_record=todo_final)
                with self.assertRaises(AssertionError):
                    verify_extension_source(
                        bad_hash_source, bad_hash_commit, SYNTHETIC_VERSION, 'zh-CN')
                check(project_file_snapshot(project) == failure_snapshot,
                      'failed extension modified project files')

    def test_sequential_generic_init_then_desktop_mcp_cli_modules(self):
        scenario = {
            'name': 'sequential-module-add',
            'locale': 'zh-CN',
            'project_name': 'Sequential Module Project',
            'select': [],
            'omit': [],
            'properties': {'git_commit_auth': {
                'mode': 'standing',
                'details': '2026-12-25; test fixture; origin; main; commit; condition test; no exceptions',
            }},
            'mode': 'local_only_no_remote',
            'readme_locales': ['zh-CN'],
        }
        record = run_initialization_scenario(self.root, scenario)
        project = record['project']
        rules_path = project / 'docs/RULES.md'
        custom = '## 项目自定义规则\n\n- 连续追加模块测试自定义条款保持一次。'
        custom_rules = insert_before_provenance(rules_path.read_text(encoding='utf-8'), custom)
        write_text(rules_path, custom_rules)
        git(project, 'add', 'docs/RULES.md')
        git(project, 'commit', '-m', 'Add custom project rule before sequential module restoration')
        initial_metadata = provenance(custom_rules)
        self.assertEqual(initial_metadata['selected'], [])
        self.assertEqual(initial_metadata['omitted'], [])
        self.assertEqual(initial_metadata['omission_evidence'], {})
        expected_desktop = [
            'features/frontend', 'features/build', 'features/readme', 'features/release',
            'features/branding', 'features/ci', 'features/i18n', 'features/installer',
            'features/responsive', 'features/security', 'features/updater',
            'platforms/windows', 'products/desktop',
        ]
        expected_mcp = expected_desktop + ['products/mcp']
        expected_cli = [
            'features/frontend', 'features/build', 'features/readme', 'features/release',
            'features/branding', 'features/ci', 'features/i18n', 'features/installer',
            'features/responsive', 'features/security', 'features/updater',
            'platforms/windows', 'products/cli', 'products/desktop', 'products/mcp',
        ]
        steps = [
            ('desktop', ['products/desktop', 'platforms/windows'],
             {'ui_i18n': 'enabled', 'installer': 'enabled', 'updater': 'enabled'},
             expected_desktop,
             ['platforms/windows', 'products/desktop']),
            ('mcp', ['products/mcp'], {}, expected_mcp,
             ['platforms/windows', 'products/desktop', 'products/mcp']),
            ('cli', ['products/cli'], {}, expected_cli,
             ['platforms/windows', 'products/cli', 'products/desktop', 'products/mcp']),
        ]
        for index, (name, add, updates, expected_modules, expected_selected) in enumerate(steps, 1):
            with self.subTest(step=name):
                todo_rel = 'docs/todo/%03d-restore-%s.md' % (index + 1, name)
                authorization_record = (
                    '# 同版本专项补齐授权\n\n'
                    '- Requested modules: %s\n'
                    '- Status: authorized; source and hashes verified.\n' % ', '.join(add)
                )
                result = extend_same_version(
                    project, ROOT, SOURCE, VERSION, 'zh-CN', add, self.root,
                    'sequential-' + name, authorized=True,
                    required_text='连续追加模块测试自定义条款保持一次。',
                    property_updates=updates,
                    authorization_todo=todo_rel,
                    authorization_record=authorization_record)
                metadata = result['metadata']
                self.assertEqual(metadata['source'], SOURCE)
                self.assertEqual(metadata['selected'], expected_selected)
                self.assertEqual(metadata['omitted'], [])
                self.assertEqual(metadata['omission_evidence'], {})
                self.assertEqual(metadata['modules'], expected_modules)
                self.assertEqual(metadata['properties']['git_commit_auth'], 'standing')
                self.assertEqual(metadata['properties']['ui_base_language'], 'pending')
                self.assertEqual(result['merged'].count('连续追加模块测试自定义条款保持一次。'), 1)
                if name == 'desktop':
                    self.assertEqual(metadata['properties']['ui_i18n'], 'enabled')
                    self.assertEqual(metadata['properties']['installer'], 'enabled')
                    self.assertEqual(metadata['properties']['updater'], 'enabled')
                heading_lines = result['merged'].splitlines()
                for module in expected_modules:
                    heading = (ROOT / 'languages/zh-CN' / (module + '.md')).read_text(
                        encoding='utf-8').splitlines()[0]
                    self.assertEqual(heading_lines.count(heading), 1,
                                     'module heading missing or duplicated: ' + module)
        cli_metadata = provenance(rules_path.read_text(encoding='utf-8'))
        self.assertIn('products/cli', cli_metadata['modules'])
        self.assertIn('products/mcp', cli_metadata['modules'])
        self.assertIn('products/desktop', cli_metadata['modules'])
        self.assertIn('features/updater', cli_metadata['modules'])

    def test_formal_release_metadata_consistency(self):
        release_marker = 'pending' if VERSION.endswith('-candidate') else VERSION
        base_version = VERSION[:-len('-candidate')] if VERSION.endswith('-candidate') else VERSION
        badge = base_version + ' candidate' if VERSION.endswith('-candidate') else VERSION
        for locale in README_ORDER:
            rel = README_FILES[locale]
            text = (ROOT / rel).read_text(encoding='utf-8')
            self.assertIn('<code>' + badge, text, rel + ' badge does not match manifest version')
            self.assertIn(base_version, text.splitlines()[18],
                          rel + ' introduction does not match manifest version')
        for locale in README_ORDER:
            for rel in ('RULES.md', 'AGENTS.md'):
                header = (ROOT / 'languages' / locale / rel).read_text(encoding='utf-8')[:600]
                self.assertIn('AI Coding Rules ' + VERSION, header)
                self.assertIn('release: ' + release_marker, header)
        root_agents = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')[:600]
        self.assertIn('AI Coding Rules ' + VERSION, root_agents)
        self.assertIn('release: ' + release_marker, root_agents)
        validation = (ROOT / 'bootstrap/VALIDATION.md').read_text(encoding='utf-8')
        self.assertIn('当前版本标记', validation)
        self.assertIn(VERSION, validation)
        self.assertIn('release: ' + release_marker, validation)

    def test_public_readmes_language_navigation_and_links(self):
        bootstrap_tokens = [
            '--locale', '--source', '--select', '--omit', '--properties', '--output',
            '--verify', '--omit-evidence', 'seo', 'new_tab', 'readme', 'installer',
            'updater', 'ui_i18n', 'ui_base_language', 'ui_fallback_language',
            'release_notes_base_language',
            'release_notes', 'ci', 'product', 'areas', 'git_commit_auth',
            'git_push_auth', 'release_auth', 'release_policy', 'enabled', 'disabled',
            'auto_local_ci', 'auto_version_push',
            'pending', 'not_applicable', 'partial', 'local_first', 'unauthorized',
            'one_time', 'standing', 'manual', 'linked', 'VERIFIED_COMMIT',
            'products/desktop', 'platforms/windows', 'confirmed', 'user_explicit',
            'BCP 47',
        ]
        root_shapes = set()
        bootstrap_shapes = set()
        root_policy = {
            'zh-CN': '默认只生成所选语言的 README.md',
            'en': 'Generate only the selected-language README.md by default',
            'zh-TW': '預設只產生所選語言的 README.md',
            'es': 'Genera por defecto solo README.md en el idioma seleccionado',
            'ja': '既定では選択言語の README.md のみを生成',
        }
        bootstrap_policy = {
            'zh-CN': '派生项目默认只生成所选语言的 README.md',
            'en': 'A derived project generates only the selected-language README.md by default',
            'zh-TW': '派生專案預設只產生所選語言的 README.md',
            'es': 'Un proyecto derivado genera por defecto solo README.md en el idioma seleccionado',
            'ja': '派生プロジェクトは既定で選択言語の README.md のみを生成',
        }
        bootstrap_history = {
            'zh-CN': 'v2.5 基线提交和 v2.6.1 tag 的完整 Git 历史',
            'en': 'complete Git history including the v2.5 baseline commit and the v2.6.1 tag',
            'zh-TW': 'v2.5 基線提交與 v2.6.1 tag 的完整 Git 歷史',
            'es': 'historial Git completo, incluidos el commit base v2.5 y la etiqueta v2.6.1',
            'ja': 'v2.5 基準コミットと v2.6.1 タグを含む完全なGit履歴',
        }
        root_limits = {
            'zh-CN': '不能证明用户原文真实性或语义授权',
            'en': 'cannot prove quote authenticity or semantic authorization',
            'zh-TW': '不能證明使用者原文真實性或語義授權',
            'es': 'no puede probar autenticidad de citas ni autorización semántica',
            'ja': '利用者原文の真正性や意味的承認は証明できません',
        }
        bootstrap_limits = {
            'zh-CN': '不能证明用户原文真实性或语义授权，也不是不可绕过的证明',
            'en': 'it cannot prove quote authenticity or semantic authorization and is not an unbypassable proof',
            'zh-TW': '不能證明使用者原文真實性或語義授權，也不是不可繞過的證明',
            'es': 'no puede probar autenticidad de la cita ni autorización semántica y no es una prueba infranqueable',
            'ja': '原文の真正性や意味的承認は証明できず、回避不能な証明でもない',
        }
        for locale in README_ORDER:
            rel = README_FILES[locale]
            text = (ROOT / rel).read_text(encoding='utf-8')
            self.assertIn(root_policy[locale], text, rel + ' lacks the README default policy')
            self.assertIn(root_limits[locale], text, rel + ' lacks validation limits')
            for forbidden in ('硬校验', 'hard validation', '不可绕过'):
                self.assertNotIn(forbidden, text, rel + ' contains an overstated validation claim')
            self.assertEqual(leading_nav(text), readme_navigation(locale, README_ORDER))
            check_language(without_leading_nav(text), locale, rel, min_han=30)
            root_shapes.add((len(re.findall(r'^## ', text, re.M)), text.count('```')))
            self.assertEqual(re.findall(r'\]\(bootstrap/(README[^)]*\.md)\)', text),
                             [README_FILES[locale]])
            bootstrap_rel = 'bootstrap/' + README_FILES[locale]
            bootstrap_text = (ROOT / bootstrap_rel).read_text(encoding='utf-8')
            self.assertIn(bootstrap_policy[locale], bootstrap_text,
                          bootstrap_rel + ' lacks the README default policy')
            self.assertIn(bootstrap_history[locale], bootstrap_text,
                          bootstrap_rel + ' lacks the full Git history test requirement')
            self.assertIn(bootstrap_limits[locale], bootstrap_text,
                          bootstrap_rel + ' lacks validation limits')
            self.assertEqual(leading_nav(bootstrap_text),
                             readme_navigation(locale, README_ORDER))
            check_language(without_leading_nav(bootstrap_text), locale, bootstrap_rel, min_han=30)
            bootstrap_shapes.add((
                len(re.findall(r'^- ', bootstrap_text, re.M)),
                bootstrap_text.count('```'),
                len(re.findall(r'^# ', bootstrap_text, re.M)),
            ))
            for token in bootstrap_tokens:
                self.assertIn(token, bootstrap_text, bootstrap_rel + ' lacks ' + token)
        self.assertEqual(root_shapes, {(7, 4)})  # No manual initialization command.
        self.assertEqual(bootstrap_shapes, {(10, 2, 1)})

    def test_multilingual_readme_for_all_primary_languages(self):
        selected = list(README_ORDER)
        for primary in README_ORDER:
            with self.subTest(primary=primary):
                scenario = {
                    'name': 'multilingual-all-five-' + primary.lower(),
                    'project_name': 'Multilingual README Project ' + primary,
                    'locale': primary,
                    'select': ['products/mcp'],
                    'omit': [],
                    'properties': {'readme': 'enabled'},
                    'mode': 'local_only_no_remote',
                    'readme_locales': selected,
                }
                record = run_initialization_scenario(self.root, scenario)
                project = record['project']
                requested = project_readme_files(primary, set(selected))
                self.assertEqual(set(requested.values()),
                                 {'README.md'} | {'README.' + locale + '.md'
                                                  for locale in README_ORDER
                                                  if locale != primary})
                readmes = sorted(path.name for path in project.glob('README*.md'))
                self.assertEqual(readmes, sorted(requested.values()))

    def test_root_readme_initialization_directory_examples(self):
        for locale in README_ORDER:
            rel = README_FILES[locale]
            text = (ROOT / rel).read_text(encoding='utf-8')
            files, dirs = documented_initialized_tree(text)
            self.assertEqual(files, STANDARD_INIT_FILES,
                             rel + ' documented initialized files differ from the standard tree')
            self.assertEqual(dirs, STANDARD_INIT_DIRS,
                             rel + ' documented initialized directories differ from the standard tree')
            self.assertEqual(
                sorted(line for line in text.splitlines()
                       if re.fullmatch(r'README(?:\.[A-Za-z-]+)?\.md', line)),
                ['README.md'], rel + ' directory example must show only README.md')

    def test_root_agents_and_initialization_guides(self):
        root = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
        headings = re.findall(r'^## (.+)$', root, re.M)
        expected_headings = [
            '简体中文（zh-CN）', 'English (en)', '繁體中文（zh-TW）',
            'Español (es)', '日本語（ja）',
        ]
        self.assertEqual(headings, expected_headings)
        self.assertNotRegex(root, r'(?m)^\d+\. \*\*')
        sections = re.split(r'^## .+$', root, flags=re.M)[1:]
        self.assertEqual(len(sections), 5)
        for locale, section in zip(README_ORDER, sections):
            guide = GUIDE_FILES[locale]
            self.assertEqual(re.findall(r'\[[^\]]+\]\((bootstrap/INITIALIZATION[^)]+)\)', section),
                             [guide])
            check_language(section, locale, 'root AGENTS ' + locale)
        guide_tokens = [
            'bootstrap/manifest.json', 'bootstrap/assemble.py', 'docs/RULES.md',
            'docs/todo/', 'docs/code-map/INDEX.md', 'docs/flow-map/INDEX.md',
            'languages/zh-CN/RULES.md', 'TaoJinGe/AI-Coding-Rules',
            'TaoJinGe/ai-index-protocol-template', '--locale', '--source', '--select',
            '--omit', '--properties', '--output', '--verify', 'products/desktop',
            '--omit-evidence', 'ui_base_language', 'ui_fallback_language',
            'release_notes_base_language', 'confirmed=true', 'BCP 47', 'user_explicit',
            'auto_local_ci', 'auto_version_push',
            'git ls-files', 'git ls-tree -r --name-only HEAD', 'git diff --cached',
            'platforms/windows', 'products/website', 'features/seo', 'products/mcp',
            'LICENSE', 'README', '001-initialization.md', '.gitattributes',
        ]
        anchors = {
            'zh-CN': [
                '工作语言优先采用用户明确指定的语言',
                '缺失的模板原件从可信基线恢复，不编造规则或覆盖用户修改。',
                '禁止强推、覆盖远程、绕过保护、改写历史、改远程地址或发布。',
                '推送失败或结果未知时保留本地提交及真实进度，报告未完成',
                '授权不包括已有项目迁移、后续开发提交推送、发布、部署或其他仓库。',
                '保留用户文件、LICENSE、docs/RULES.md、地图、todo、设计目录及其占位文件。',
                '标准初始化完成后不保留',
                '禁止AI改写、摘要、重排、重编号规则',
                '默认只生成所选工作语言的 README.md',
                '派生项目默认只生成所选语言的 README.md',
                'readme 默认禁用',
                '初始化阶段不得编写业务代码、业务设计文档或业务任务记录',
                '确认未混入业务成果后提交',
                '必须在适用的初始化闭环完成后才能开始首次业务开发',
                '用户明确要求仅本地或不推送时',
                '初始化授权不得由AI自行扩大',
                '默认单语（readme=disabled）时，根目录除经核实的用户自定义 README 外只保留',
                '提交前必须检查实际文件树',
                '暂存后再次核对实际 Git 暂存区',
                '安装模块不等于功能完成：首次及后续开发必须按已安装 RULES 第1.4节',
            ],
            'en': [
                'Prefer an explicitly requested working language',
                'Recover missing template originals from the trusted baseline; never invent rules or overwrite user changes.',
                'Never force-push, overwrite remote work, bypass branch protection, rewrite history, change remotes or create a release.',
                'If push fails or its result is unknown, retain the local commit and true progress and report incomplete initialization',
                'This authorization excludes existing-project migration, later development commits/pushes, releases, deployment and other repositories.',
                'Preserve user files, LICENSE, docs/RULES.md, maps, todo, design directories and their placeholder files.',
                'After standard initialization, do not retain',
                'never let AI rewrite, summarize, reorder or renumber rules',
                'by default generate only the selected working language README.md',
                'A derived project generates only the selected-language README.md by default',
                'readme defaults to disabled',
                'During initialization do not write business code, business design documents or business task records',
                'ensure no business artifacts are included',
                'only after the applicable initialization closure',
                'when the user expressly requests local-only or no-push setup',
                'AI must not expand initialization authorization on its own',
                'In default single-language mode (readme=disabled), keep only the selected working language README.md in the root except verified user-customized READMEs',
                'Before committing, inspect the actual file tree',
                'After staging, recheck the actual Git index',
                'Installing modules does not complete a feature: first and later development must implement applicable default specialized capabilities under installed RULES section 1.4',
            ],
            'zh-TW': [
                '工作語言優先採用使用者明確指定的語言',
                '缺失的範本原件從可信基準恢復，不編造規則或覆蓋使用者修改。',
                '禁止強推、覆蓋遠端、繞過保護、改寫歷史、改遠端位址或發布。',
                '推送失敗或結果未知時保留本機提交及真實進度，回報未完成',
                '授權不包括既有專案遷移、後續開發提交推送、發布、部署或其他儲存庫。',
                '保留使用者檔案、LICENSE、docs/RULES.md、地圖、todo、設計目錄及其佔位檔案。',
                '標準初始化完成後不保留',
                '禁止AI改寫、摘要、重排、重編號規則',
                '預設只產生所選工作語言的 README.md',
                '派生專案預設只產生所選語言的 README.md',
                'readme 預設停用',
                '初始化階段不得編寫業務程式碼、業務設計文件或業務任務記錄',
                '確認未混入業務成果',
                '必須在適用的初始化閉環完成後才能開始首次業務開發',
                '使用者明確要求僅本機或不推送時',
                '初始化授權不得由AI自行擴大',
                '預設單語（readme=disabled）時，根目錄除經核實的使用者自訂 README 外只保留',
                '提交前必須檢查實際檔案樹',
                '暫存後再次核對實際 Git 暫存區',
                '安裝模組不等於功能完成：首次及後續開發必須依已安裝 RULES 第1.4節',
            ],
            'es': [
                'Prefiere el idioma de trabajo indicado explícitamente',
                'Recupera los originales de plantilla faltantes desde la base confiable; nunca inventes reglas ni sobrescribas cambios del usuario.',
                'Nunca hagas force-push, sobrescribas trabajo remoto, eludas la protección de rama, reescribas historial, cambies remotos ni crees un release.',
                'Si el push falla o su resultado es desconocido, conserva el commit local y el progreso real e informa inicialización incompleta',
                'Esta autorización excluye la migración de proyectos existentes, commits/pushes de desarrollo posteriores, releases, despliegue y otros repositorios.',
                'Conserva archivos del usuario, LICENSE, docs/RULES.md, mapas, todo, directorios de diseño y sus archivos de marcador.',
                'Tras la inicialización estándar no conserves',
                'nunca permitas que la IA reescriba, resuma, reordene o renumere reglas',
                'por defecto genera solo README.md en el idioma de trabajo seleccionado',
                'Un proyecto derivado genera por defecto solo README.md en el idioma seleccionado',
                'readme está desactivado por defecto',
                'Durante la inicialización no escribas código de negocio, documentos de diseño de negocio ni registros de tareas de negocio',
                'confirma que no se incluyan productos de negocio',
                'solo tras el cierre de inicialización aplicable',
                'cuando el usuario pida expresamente solo local o sin push',
                'La IA no debe ampliar por sí sola la autorización de inicialización',
                'En modo predeterminado de un solo idioma (readme=disabled), conserva en la raíz solo README.md del idioma de trabajo seleccionado salvo README verificados personalizados por el usuario',
                'Antes del commit, inspecciona el árbol real de archivos',
                'Después de preparar cambios, revisa de nuevo el índice real de Git',
                'Instalar módulos no completa una función: el desarrollo inicial y posterior debe implementar',
            ],
            'ja': [
                '作業言語は利用者が明示した言語を優先',
                '欠落したテンプレート原本は信頼基準から復旧し、ルールを捏造したり利用者変更を上書きしたりしません。',
                'force-push、リモートの上書き、保護回避、履歴改変、リモートアドレス変更、リリース作成を禁止します。',
                'push失敗または結果不明ならローカルcommitと実際の進捗を保持し、未完了初期化を報告します。',
                'この承認は既存プロジェクトの移行、後続の開発commit/push、リリース、デプロイ、他のリポジトリを含みません。',
                'マップ、todo、設計ディレクトリとそのプレースホルダーファイルを保持します。',
                '標準初期化完了後は',
                'AIによるルールの書換え、要約、並べ替え、再採番を禁止し',
                '既定では選択した作業言語の README.md のみを生成',
                '派生プロジェクトは既定で選択言語の README.md だけを生成',
                'readme の既定は無効',
                '初期化段階では業務コード、業務設計文書、業務タスク記録を書かず',
                '実際にstageされたファイルと内容',
                '業務開発は、該当する初期化クローズを完了してから開始します',
                '利用者がローカルのみまたはpushなしを明示した場合は',
                'AIは初期化承認を独自に拡大してはならず',
                '既定の単一言語（readme=disabled）では、確認済みの利用者カスタム README を除き',
                'コミット前に実際のファイルツリーを検査する',
                'stage 後に実際の Git インデックスを',
                'モジュール導入は機能完成ではない。初回および後続の開発では',
            ],
        }
        for locale in README_ORDER:
            guide = GUIDE_FILES[locale]
            text = (ROOT / guide).read_text(encoding='utf-8')
            check_language(text, locale, guide)
            self.assertEqual(len(re.findall(r'^# ', text, re.M)), 1)
            self.assertEqual(len(re.findall(r'^## ', text, re.M)), 1)
            self.assertEqual(len(re.findall(r'^\d+\. \*\*', text, re.M)), 8)
            for token in guide_tokens:
                self.assertIn(token, text, guide + ' lacks ' + token)
            readme = 'bootstrap/README' + ('' if locale == 'zh-CN' else '.' + locale) + '.md'
            self.assertIn(readme, text)
            for anchor in anchors[locale]:
                self.assertIn(anchor, text, guide + ' lacks anchor: ' + anchor)

    def test_initialization_scenarios(self):
        self.assertEqual({scenario['locale'] for scenario in SCENARIOS}, set(README_ORDER))
        self.assertEqual(
            {scenario['locale'] for scenario in SCENARIOS
             if scenario['readme_locales'] == [scenario['locale']]},
            set(README_ORDER))
        self.assertTrue(any(len(scenario['readme_locales']) == 2 for scenario in SCENARIOS))
        self.assertTrue(any(len(scenario['readme_locales']) == 3 for scenario in SCENARIOS))
        for scenario in SCENARIOS:
            if len(scenario['readme_locales']) == 1:
                self.assertEqual(scenario['properties'].get('readme', 'disabled'),
                                 'disabled')
            else:
                self.assertEqual(scenario['properties'].get('readme'), 'partial')
                self.assertIn('readme', scenario['properties'].get('areas', {}))
        for scenario in SCENARIOS:
            with self.subTest(scenario=scenario['name']):
                record = run_initialization_scenario(self.root, scenario)
                if scenario.get('trigger'):
                    archived = (record['project'] / 'docs/todo/completed/001-initialization.md')
                    self.assertIn(scenario['trigger'], archived.read_text(encoding='utf-8'))
                if scenario['mode'] == 'recovery_push_fail':
                    self.assertTrue(record['restored_from_baseline'])
                    self.assertTrue({'bootstrap/assemble.py', 'bootstrap/manifest.json'}
                                    <= set(record['restored_from_baseline']))
                self.assertTrue((record['project'] / 'docs/todo/completed/001-initialization.md').exists())

    def test_single_language_readmes_clean_after_omitting_updater(self):
        scenario = next(item for item in SCENARIOS
                        if item['name'] == 'desktop-exclude-updater-zh')
        record = run_initialization_scenario(self.root, scenario)
        project = record['project']
        expected = {'README.md'}
        self.assertEqual(worktree_root_readme_names(project), expected)
        self.assertEqual(index_root_readme_names(project), expected)
        self.assertEqual(
            tree_root_readme_names(git_out(project, 'ls-tree', '-r', '--name-only', 'HEAD').splitlines()),
            expected)
        remote_names = run([
            'git', '--git-dir', record['remote'], 'ls-tree', '-r', '--name-only',
            record['remote_head']]).stdout.splitlines()
        self.assertEqual(tree_root_readme_names(remote_names), expected)
        self.assertTrue({'README.en.md', 'README.es.md', 'README.ja.md', 'README.zh-TW.md'}
                        <= set(record['staged']))
        metadata = provenance((project / 'docs/RULES.md').read_text(encoding='utf-8'))
        self.assertEqual(metadata['omitted'], ['features/updater'])
        self.assertIn('features/installer', metadata['modules'])
        self.assertNotIn('features/updater', metadata['modules'])
        self.assertEqual(metadata['properties']['readme'], 'disabled')
        text = (project / 'README.md').read_text(encoding='utf-8')
        title, nav, _body = parse_generated_readme(text)
        self.assertEqual(title, scenario['project_name'])
        self.assertIsNone(nav)
        self.assertNotIn('AI Coding Rules</h1>', text)
        self.assertNotIn('Keep AI on track', text)
        self.assertNotIn('README.en.md', text)
        # A leftover unrequested template README must fail acceptance.
        for rel in ('README.en.md', 'README.es.md', 'README.ja.md', 'README.zh-TW.md'):
            write_bytes(project / rel, git_show(SOURCE, rel))
        with self.assertRaises(AssertionError) as caught:
            verify_readme_delivery(project, scenario, committed=True)
        self.assertIn('root README', str(caught.exception))
        for rel in ('README.en.md', 'README.es.md', 'README.ja.md', 'README.zh-TW.md'):
            (project / rel).unlink()

    def test_business_artifacts_cannot_enter_initialization_commit(self):
        base = next(scenario for scenario in SCENARIOS
                    if scenario['name'] == 'mobile-android-zh-tw')
        scenario = dict(base)
        scenario['name'] = 'reject-business-artifacts'
        injected = {
            'index.html': '<!doctype html><title>Business artifact</title>\n',
            'docs/design/README.md': '# Business design entry\n\nMust not enter initialization.\n',
            'docs/design/product/README.md': '# Business product design\n\nMust not enter initialization.\n',
            'docs/design/technical/README.md': '# Business technical design\n\nMust not enter initialization.\n',
            'docs/todo/completed/002-homepage.md': '# 002 Homepage implementation\n\nBusiness task record.\n',
            'docs/flow-map/home/INDEX.md': '# Homepage flow\n\nBusiness flow index.\n',
        }
        scenario['_injected_business_artifacts'] = injected
        with self.assertRaises(AssertionError) as caught:
            run_initialization_scenario(self.root, scenario)
        message = str(caught.exception)
        self.assertIn('staged path outside initialization scope', message)
        for rel in injected:
            self.assertIn(rel, message,
                          'business artifact was not identified in rejected staged paths: ' + rel)

    def test_local_only_initialization_can_proceed_after_local_acceptance(self):
        scenario = {
            'name': 'local-only-acceptance',
            'locale': 'zh-CN',
            'project_name': 'Local Only Workflow Project',
            'select': ['products/mcp'],
            'omit': [],
            'properties': {},
            'mode': 'local_only_no_remote',
            'readme_locales': ['zh-CN'],
        }
        record = run_initialization_scenario(self.root, scenario)
        self.assertIsNone(record['remote'])
        self.assertEqual(record['remote_status'], 'skipped: local-only (no remote)')
        project = record['project']
        head = git_out(project, 'rev-parse', 'HEAD')
        self.assertEqual(git_out(project, 'status', '--porcelain'), '')
        write_text(project / 'index.html', '<!doctype html><title>Local business work</title>\n')
        write_text(project / 'docs/design/product/homepage.md',
                   '# Local business design\n\nCreated after local initialization acceptance.\n')
        self.assertEqual(
            sorted(line for line in git_out(project, 'status', '--porcelain').splitlines() if line),
            ['?? docs/design/product/homepage.md', '?? index.html'])
        self.assertEqual(git_out(project, 'rev-parse', 'HEAD'), head)

    def test_validation_record_language_and_evidence(self):
        rel = 'bootstrap/VALIDATION.md'
        text = (ROOT / rel).read_text(encoding='utf-8')
        check_language(text, 'zh-CN', rel, min_han=100)
        self.assertNotRegex(text, r'(?i)(?<![A-Za-z])[A-Za-z]:[\\/]')
        for forbidden in ('C:\\Users\\', 'C:/Users/', '/Users/', '\\Users\\', 'file://'):
            self.assertNotIn(forbidden, text)
        self.assertNotRegex(text, r'\\\\[A-Za-z0-9_.-]+\\')
        required = [
            '# AI Coding Rules 验证与发布记录',
            '951860c2ae7d0e971ac2cf3c004ed3ef8abb4bc9',
            'https://github.com/TaoJinGe/AI-Coding-Rules/releases/tag/v2.6',
            '2026-12-18', '2026-12-20', '有条件通过',
            'TaoJinGe/AI-Coding-Rules-v2.6-ai-init-test-20261223',
            '74a0204365a09bbf2d4405222f7f7dd3785d1e01',
            'ac5b5ed118835fc4d5bb58ead3a603431d0565bf',
            'd594a178480490f05dbdef7c1d008a80ce1622cf82c3959b708834b11552baee',
            '真实 AI 验证（v2.6 与 v2.6.1，已执行）',
            'release: v2.6.1',
            '正式发布提交', 'v2.6.1 正式发布',
            'fix/v2.6.2-readme-default',
            'v2.6.2 候选',
            '**29 项通过**', '**8 项通过**', '**12 项通过**', '8/8', '2/2',
            'v2.6.2 独立复审', '中文会话越界',
            'TaoJinGe/acr-v262-ai-zh-20261224', 'TaoJinGe/acr-v262-ai-en-20261224',
            '1782da2353b2ecd0fc736da139f77e1ade109d38',
            '4db89962eb26ef4c2e96332ddf9421e99eed7477',
            'test_root_readme_initialization_directory_examples',
            'test_business_artifacts_cannot_enter_initialization_commit',
            'test_multilingual_readme_for_all_primary_languages',
            'test_v261_five_language_readme_upgrade_keeps_legacy_names',
            'STANDARD_INIT_FILES',
            'v2.6.2 最终独立复审', 'v2.6.2 GitHub Release',
            'test_local_only_initialization_can_proceed_after_local_acceptance',
            'TaoJinGe/acr-v262-final-ai-zh-20261224',
            '0456224cebfe239a2c842e956c6b36d3cb41d8c9',
            '6eab6815eda1df9647459311cfad92deef837e4c',
            '091e8fa4d12c9b10930c5a8496d6db0d0cc1f27f',
            '**13 项通过**', 'release: v2.6.2',
            '最终真实 AI 初始化目录树', '单语 README', '本地模式例外修正',
            'v2.6.1 真实 AI 隔离验证', '真实断网注入未完成',
            '自定义规则 fixture', '测试操作者',
            'acr-v261-ai-20261224-a',
            '7742d5915dee6f2ab16485278361e3fb8b552d33',
            '09c408f52c9450e613e5f8299c44129549c42257227e97577fb1703ce8fc00fa',
            '模板分发范围与模板文件必要性评估', '.gitkeep', '.gitattributes',
            '独立发布前审查意见修复（本轮）', '保留设计目录及其占位文件',
            'P1-1', 'P2-1', 'P3-1',
            'v2.6.3', 'release: v2.6.3', 'fix/v2.6.3-audit-fixes',
            'bfd7ec71f7e5101723a5c355cfeb81772cd59db5',
            'ACR-v2.6.2-独立测试审计报告-20261225.md',
            '**31 项通过**', '**14 项通过**',
            'test_omission_evidence_gate_and_default_desktop_modules',
            'test_audit_regression_rule_anchors',
            'test_sequential_generic_init_then_desktop_mcp_cli_modules',
            '--omit-evidence', 'ui_base_language', 'release_notes_base_language',
            'Windows 安装与软件内更新规范',
            'ACR-v2.6.3-candidate-独立复审报告-20261225.md',
            'P2-2', 'confirmed=true', 'test_bcp47_language_tag_validation',
            '**32 项通过**', 'en-12345678', 'BCP 47',
            'ACR-v2.6.3-final-audit-2659-20261225.md', 'B-1', 'B-2', 'B-3',
            'N-1', '**15 项通过**',
            'test_single_language_readmes_clean_after_omitting_updater',
            'de-DE-1901-1901', '第1.4节',
            '本地隔离真实 AI 场景复测', 'ai01-mvp-desktop', 'ai02-hesitant-updater',
            'ai03-exclude-updater-init', '78/78', '64/64',
            '74e29bdb8a9b0f58eba90ff269444faca4edc4d96352247174a213f783d80d77',
            '51255e4ebc762876f4a7b8d7c8684b45e2a580c17399b9b56b7e805d26fc2de3',
            '167757714faee0843d68b28de168af0b7d8afb16',
            '最终独立发布验收', '正式发布提交', '**47 项通过**', 'v2.6.3 GitHub Release',
            'v2.6.4 独立验收', 'test_version_automation_contract',
            's13-default-release', 's14-explicit-one-time-release',
            '14/14', '**49 项通过**',
        ]
        for token in required:
            self.assertIn(token, text, rel + ' lacks evidence: ' + token)
        self.assertNotIn('not executed', text.lower())
        self.assertNotIn('真实 AI 首次初始化验证计划', text)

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
        self.assertIn('release: ' + RELEASE_MARKER, new_rules)
        self.assertIn('release: ' + RELEASE_MARKER, merged_agents)
        self.assertIn('保留 v2.5 项目已有的发布前人工检查清单', new_rules)
        self.assertIn(custom_agents_line, merged_agents)
        self.assertTrue(all('| %s | %s |' % (label, value) in new_rules
                            for label, value in changed.items()))
        self.assertIn('| Git提交授权 | 长期授权（本项目 main；2026-01-01 起） |', new_rules)
        self.assertEqual(provenance(new_rules)['source'], SOURCE)
        self.assertEqual(git_out(project, 'rev-parse', 'HEAD'), head_before)

    def test_v261_five_language_readme_upgrade_keeps_legacy_names(self):
        fixture = create_v261_fixture(self.root)
        project = self.root / 'projects' / 'upgrade-v261-readmes'
        selected = ['products/desktop', 'platforms/windows']
        properties = {}
        old_candidate, _ = prepare_candidate(
            fixture, self.root, 'upgrade-v261-base', 'en', selected, [], properties,
            V261_BASELINE)
        old_rules = old_candidate.read_text(encoding='utf-8')
        self.assertIn('AI Coding Rules v2.6.1', old_rules)
        self.assertIn('release: v2.6.1', old_rules)
        write_text(project / 'docs/RULES.md', old_rules)
        write_text(project / 'AGENTS.md',
                   (fixture / 'languages/en/AGENTS.md').read_text(encoding='utf-8'))
        write_bytes(project / 'LICENSE', (fixture / 'LICENSE').read_bytes())
        project_name = 'Legacy v2.6.1 Five README Project'
        legacy_names = {locale: README_FILES[locale] for locale in README_ORDER}
        for locale, rel in legacy_names.items():
            write_text(project / rel, legacy_v261_readme(project_name, locale))
        write_text(project / 'docs/code-map/INDEX.md', '# Legacy code map\n\nUnchanged.\n')
        write_text(project / 'docs/flow-map/INDEX.md', '# Legacy flow map\n\nUnchanged.\n')
        write_text(project / 'docs/todo/completed/001-v261-project.md',
                   '# 001 v2.6.1 project\n\nUnchanged task record.\n')
        write_text(project / 'docs/design/README.md', '# Legacy design\n\nExisting design.\n')
        initialize_git(project, 'v2.6.1 initialized project with five legacy READMEs')
        before = {rel: (project / rel).read_bytes() for rel in legacy_names.values()}
        before_head = git_out(project, 'rev-parse', 'HEAD')
        new_candidate, _ = prepare_candidate(
            ROOT, self.root, 'upgrade-v262-new', 'en', selected, [], properties, SOURCE)
        new_rules = new_candidate.read_text(encoding='utf-8')
        self.assertIn(VERSION, new_rules)
        new_agents = git_show(SOURCE, 'languages/en/AGENTS.md').decode('utf-8')
        write_text(project / 'docs/RULES.md', new_rules)
        write_text(project / 'AGENTS.md', new_agents)
        changed = sorted(line[3:] for line in
                         git(project, 'status', '--porcelain').stdout.splitlines() if line.strip())
        self.assertEqual(changed, ['AGENTS.md', 'docs/RULES.md'])
        for locale, rel in legacy_names.items():
            self.assertTrue((project / rel).exists(),
                            'legacy README was removed during upgrade: ' + rel)
            self.assertEqual((project / rel).read_bytes(), before[rel],
                             'legacy README was rewritten during upgrade: ' + rel)
        self.assertEqual(
            sorted(path.name for path in project.glob('README*.md')),
            sorted(legacy_names.values()),
            'rule upgrade renamed or reordered legacy README files')
        self.assertIn('<a href="README.en.md">English</a>', before['README.md'].decode('utf-8'))
        self.assertIn('<a href="README.md">简体中文</a>', before['README.en.md'].decode('utf-8'))
        self.assertEqual(git_out(project, 'rev-parse', 'HEAD'), before_head)

    def test_module_to_synthetic_v27_upgrade(self):
        project = self.root / 'projects' / 'upgrade-module-zh'
        candidate, report = prepare_candidate(
            ROOT, self.root, 'upgrade-module-base', 'zh-CN',
            ['products/desktop', 'platforms/windows'], [],
            {'auto_local_ci': 'disabled', 'auto_version_push': 'disabled'}, SOURCE)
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
        self.assertEqual(provenance(merged_rules)['properties']['auto_local_ci'], 'disabled')
        self.assertEqual(provenance(merged_rules)['properties']['auto_version_push'], 'disabled')
        self.assertIn('| 版本自动本地 CI | 禁用 |', merged_rules)
        self.assertIn('| 版本自动推送与发布 | 禁用 |', merged_rules)
        self.assertIn(custom_agents_line, merged_agents)
        self.assertEqual(provenance(merged_rules)['source'], new_source)
        self.assertEqual(git_out(project, 'rev-parse', 'HEAD'), custom_head)


if __name__ == '__main__':
    unittest.main(verbosity=2)
