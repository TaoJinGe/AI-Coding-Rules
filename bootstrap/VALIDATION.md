# v2.6 candidate validation status

Baseline: 4b056849be900cc173a9557720b3114931385bfb (v2.5 main).
Validated code commit: 0ef9174a7a64d2b48212a3c9fc44774c93edc5d1 (this record is committed after that code commit).
Candidate marker: `v2.6-candidate` / `release: pending`. This is not a formal release. Main remains unchanged; no merge, tag, release or publication is part of this validation.

## Result

The independent review report `acr-v26-review/REVIEW-REPORT.md` found blocking bilingual semantic regressions, an authorization-property interface gap, insufficient permanent tests and unverified GitHub-specific behavior. The candidate now includes fixes for the confirmed P1/P2 issues and the confirmed v2.5 legacy deviations, an explicit authorization/release-policy property interface, and permanent initialization/upgrade workflow tests. The candidate still has the external-environment limits listed at the end.

## Review issue resolution

- **P1-1 release normal-commit boundary:** restored the explicit clause in `languages/en/features/release.md`, `languages/es/features/release.md` and `languages/ja/features/release.md`: a normal commit is neither a release action nor extra authorization, and section 13.2 still applies. Evidence: `bootstrap/test_assemble.py::test_semantic_regression_anchors`.
- **P1-2 mandatory prohibition weakened to advice:** `languages/en/features/i18n.md` and `languages/es/features/i18n.md` now prohibit hardcoded visible text; `languages/en/products/extension.md` and `languages/es/products/extension.md` now prohibit unrelated collection; `languages/zh-TW/products/extension.md` uses an explicit prohibition. Evidence: the same cross-language anchor test.
- **P2-1 Skill non-applicability scope:** `languages/en/products/skill.md`, `languages/es/products/skill.md`, `languages/ja/products/skill.md` and `languages/zh-TW/products/skill.md` require applicability and non-applicability. Evidence: anchor test.
- **P2-2 all selected modules and fixed order:** core rule 81 in `languages/en/RULES.md`, `languages/es/RULES.md`, `languages/ja/RULES.md` and `languages/zh-TW/RULES.md` now states all selected modules, SHA-256, fixed order, dependencies and references. Evidence: anchor test.
- **P2-3 Spanish AI fallback acceptance:** `languages/es/products/ai.md` now requires `aceptación del respaldo`, not alternatives. Evidence: anchor test.
- **P2-4 Spanish Windows fallback:** `languages/es/platforms/windows.md` now uses the fixed local writable-drive fallback and reports an error only when neither fallback is available. Evidence: anchor test.
- **P2-5 Japanese module semantics:** `languages/ja/features/i18n.md` now allows switching and saving; `languages/ja/products/mcp.md` verifies disconnection and reconnection; `languages/ja/products/embedded.md` verifies firmware-update rollback; `languages/ja/features/readme.md` uses the actual project name. Evidence: anchor test.
- **P2-6 zh-TW gaps:** `languages/zh-TW/platforms/windows.md` restores the default old-path update case; `languages/zh-TW/products/skill.md` and `products/extension.md` restore non-applicability/prohibition wording. Evidence: anchor test.
- **v2.5 legacy en/es authorization wording:** `languages/en/RULES.md` and `languages/es/RULES.md` no longer use "silently relax"; the authorization condition is explicit. Related en/es authorization and condition wording (rules 35, 111, 219, 223, etc.) was aligned, and en/es README localization no longer silently changes UI language. Evidence: anchor test.
- **v2.5 legacy Spanish design obligation and sensitive information:** `languages/es/AGENTS.md` restores the requirement for proportionate product and technical design for new or materially changed functionality; `languages/es/RULES.md` restores product/technical design and `información comercial sensible`. Evidence: anchor test.
- **v2.5 legacy Japanese clauses:** `languages/ja/RULES.md` restores the real entry for projects without UI and changes `調査前に` to `判断せずに`; `languages/ja/features/build.md` restores following the real architecture. Evidence: anchor test.
- **Additional cross-locale audit:** `languages/ja/features/frontend.md` restores the mandatory detailed-index note; `languages/ja/features/build.md`, `en/es/ja features/seo.md` and `en/es/ja products/data.md` restore mandatory/default/pinned semantics. Evidence: anchor test.
- **Authorization and release-policy property interface:** `bootstrap/assemble.py` now accepts `git_commit_auth`, `git_push_auth`, `release_auth` and `release_policy`. The first three default to `unauthorized`, `release_policy` defaults to `manual`, and `linked` requires standing release authorization. Standing entries require a detail string, are recorded separately as `auth_details`, and are rejected for empty/overlong content, `|`, line breaks or control characters. Linked policy does not grant push authorization. `bootstrap/manifest.json` has the localized row labels and values, and UTF-8 BOM property files are accepted. `bootstrap/README.md`, Chinese/English root `AGENTS.md` and the manifest document the protocol. Evidence: `test_authorization_defaults`, `test_authorization_standing_and_linked_policy`, `test_linked_policy_does_not_grant_push`, `test_authorization_invalid_inputs` and `test_cli_properties_accepts_utf8_bom`.
- **Product metadata:** an unknown project type now records `properties.product = "other"` as well as the localized table value. Evidence: `test_unknown_project_type_records_other`.

## Permanent test coverage

`python -B bootstrap/test_assemble.py` now has 24 tests:

- exact closure for all 15 products, empty and platform-only selections, default omission, dependency-added products and reversed-selection determinism;
- selected module bytes present and unselected module bytes absent;
- all 190 locale blobs in the `--source` commit verified against the manifest, plus `bootstrap/manifest.json` and `bootstrap/assemble.py` compared with the working tree;
- authorization defaults, explicit standing details, linked policy, independent push authorization, invalid inputs and BOM property files;
- cross-language semantic anchors for the review findings and v2.5 legacy fixes, five-locale structure alignment and candidate-version markers;
- existing integrity, path, newline, provenance, CLI and property tests.

`python -B bootstrap/test_workflow.py` adds 3 tests:

- eight disposable initialization scenarios using temporary projects and local bare remotes only: desktop-windows-zh, website-seo-en, mobile-android-zh-tw, mcp-ja, unknown-es, mixed-en, recovery-library-en and first-task-cli-en;
- v2.5 → v2.6 upgrade preserving custom sections, custom entry lines, custom property values and other project files, with only `AGENTS.md` and `docs/RULES.md` changed and no automatic commit;
- module-based v2.6 → synthetic v2.7 upgrade: reconstruct the old official baseline, perform a three-way merge, require and resolve the provenance-boundary conflict, preserve custom content, adopt the new provenance and version marker, and change only the two rule files. The synthetic v2.7 fixture is for merge testing only, not a proposed release.

The workflow tests cover template cleanup, preservation of user files and user-modified template files, removal of unmodified template and unused README copies, recovery after deleting key template/tooling originals, first-push rejection by a pre-receive hook followed by recovery, local-only non-push behavior, allowed staged paths, clean final worktrees, archived setup todo, maps, READMEs, no secret-like content and remote commit/tree consistency.

## Validation runs

- `python -B bootstrap/test_assemble.py`: 24 tests passed.
- `python -B bootstrap/test_workflow.py`: 3 tests passed; the initialization test includes the eight scenario subtests.
- `ai-coding-rules-v26-validation/run_validation.py`: 8/8 initialization scenarios passed at the validated source; results in `results/latest.json`.
- `ai-coding-rules-v26-validation/run_upgrade_validation.py`: 2/2 upgrade scenarios passed; the synthetic fixture also passed the 24-test assembler suite; results in `results/upgrades.json`.
- `ai-coding-rules-v26-validation/audit_final.py`: all structural checks passed; results in `results/audit.json`.
- The validation harness was adjusted only to match the new permanent tests: the synthetic fixture now updates the root entry version and adds its synthetic clause to all five locales, and the structural audit expects the intentional Spanish AGENTS line 12 restoration.

## Initialization simulations (disposable projects)

Results from the external validation run:

- desktop-windows-zh (zh-CN): 13 modules; desktop/windows defaults; push to a local bare remote verified; `PROJECT-NOTES.md` preserved.
- website-seo-en (en): selecting only `features/seo` pulled the website product and its defaults; 9 modules; local-only with remote configured; remote stayed at the baseline; custom `README.en.md` and `languages/user-notes.txt` preserved.
- mobile-android-zh-tw (zh-TW): 10 modules; omitted `features/i18n` and recorded `ui_i18n=disabled`; push verified.
- mcp-ja (ja): 6 modules; no frontend, so `new_tab` is not applicable; push verified.
- unknown-es (es): no product module; project type recorded Other; README languages explicitly limited to zh-CN/en with `readme=partial` and an area; unused README copies removed; push verified.
- mixed-en (en): website+desktop and two platforms; 16 modules; `product=other` preserved alongside known products; a user-modified template module was preserved and reported; push verified.
- recovery-library-en (en): interrupted after partial cleanup; missing template/tooling originals restored from the trusted baseline; candidate re-verified byte-for-byte; push rejected by a pre-receive hook, local commit retained and remote unchanged, then recovered and verified.
- first-task-cli-en (en): first actionable development task scenario, local-only; setup closure completed before any business code; no push. The trigger itself is policy text; this scenario records the first-task context rather than a runtime event.

All non-exception cases ended with a clean worktree, archived setup todo, real maps, the expected README set, only allowed paths staged, no secret-like content and no unmodified `languages/` or `bootstrap/` copies. User files and modified template files were preserved. Local bare remotes verified commit/tree equality, installed rules, READMEs, maps, archive and cleanup. GitHub-specific About was not exercised because no explicitly authorized GitHub test repository was available; non-GitHub remotes do not require it.

## Upgrade simulations

- **v2.5 → v2.6 (zh-CN):** a v2.5 initialized project with custom property values (Git commit/push authorization, desktop/README/new-tab/installer/updater/SEO settings) and a custom rule section was upgraded using v2.6 official files assembled for the same established scope. The custom section, custom root-entry line and changed property values were preserved; only `AGENTS.md` and `docs/RULES.md` changed; README, maps, todo and design were untouched; no upgrade commit was created.
- **Module-based v2.6 → synthetic v2.7 (zh-CN):** the old official baseline was reconstructed from the recorded source/selection/properties and matched byte-for-byte. A three-way merge produced one conflict at the custom-section/provenance boundary and no other conflict. The test resolved that conflict under explicit test authorization by preserving the custom section and adopting the new official provenance. The result contains the new version marker, new module clause, custom rule/property and new provenance; only `AGENTS.md` and `docs/RULES.md` changed; no upgrade commit or push occurred. A real project must report this conflict and obtain confirmation before applying it, per section 1.3.

## Old-rule trace

The independent audit reports these counts of non-empty v2.5 rule lines not present verbatim in the current locale's core/modules: zh-CN 19, en 34, zh-TW 23, es 39, ja 33. The documented intentional changes (version markers/header, modular section selection, one-time initialization authorization, cleanup scope, README/release defaults, local-first CI, updater relocation and corrected pre-existing mistranslations) account for the differences. The installed language `AGENTS.md` files differ from v2.5 at old lines 3, 4 and, only for Spanish, line 12 (the restored design obligation). The root `AGENTS.md` was intentionally rewritten for the modular initialization flow and includes a full English guide. This trace is structural evidence only; the clause-level semantic fixes above are the authoritative review response.

## Remaining limitations and unverified items

- No formal release, merge to main, tag, push to the upstream repository or publication was performed. The candidate remains local and remote CI has not run it.
- GitHub About, real GitHub permissions, default branch, branch protection, GitHub CI and GitHub Release behavior were not exercised. Only local non-GitHub bare remotes were used.
- Real AI triggering on the first actionable development task and the quality of generated five-language README translations were not verified; the workflow tests validate the documented file process.
- Real desktop installers, Windows wizard order, automatic updates, five-language UI, GitHub Release assets, checksums, signing and verification were not exercised; this validation is rule-text and workflow-level.
- The v2.6 → future-version upgrade used a synthetic v2.7 fixture, not a real upstream release; the observed provenance-boundary conflict is real merge behavior and still requires reporting and confirmation in a real project.
- The assembler still records the supplied `--source` commit without fetching or proving it. The permanent test verifies that the local `--source` commit contains all manifest blobs and that the manifest/assembler match the checkout; it does not prove an arbitrary remote commit.
- The optional provenance improvement (recording manifest/assembler digests) was not added.
- The optional localized display for product/platform module IDs in the property table was not added; the table still uses English module IDs.
- The optional explicit v2.5 → v2.6 upgrade note that selecting `features/seo` pulls `products/website` and its defaults was not added as a separate clause; the general dependency-check and separate-project-authorization requirements remain in section 1.3.
- The template's `docs/` `.gitkeep` placeholders remain after initialization. Current cleanup rules remove unused `languages/`, `bootstrap/` and template README copies, not documentation placeholders; the empty design directories still need placeholders. No unmodified language, bootstrap or template README copies remained in the tested projects.
