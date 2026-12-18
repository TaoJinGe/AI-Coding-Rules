# v2.6 candidate validation status

Baseline: 4b056849be900cc173a9557720b3114931385bfb (v2.5 main).
Validated code commit: f8b0577209bed8190121bcf4932a543a195e1ebf (this file is the validation record committed after that code commit).

- The candidate is not a formal release. Main remains unchanged; no merge, tag, release or publication is part of this validation.
- Distribution check: 36 module IDs per locale, five locales, 190 Git blob hashes. `bootstrap/test_assemble.py` verifies every hash and the 36-module file set.
- `python -B bootstrap/test_assemble.py`: 14 tests pass on this checkout.
- Real-checkout tests were run in disposable projects outside this repository. The candidate rules and bootstrap files are unchanged by those tests.

## Old-rule trace

- RULES: 19 old non-empty v2.5 lines are absent per locale: old lines 3, 4, 39, 73, 75, 78, 91, 92, 219, 267, 336, 338, 340, 348, 349, 351, 358, 359, 368. zh-TW additionally has old line 333. Every other old non-empty RULES line is present in that locale's core/modules.
- The old-line differences are the documented intentional changes:
  - 3, 4: version marker/header and the change from fixed sections 9–13 to installed modules.
  - 39: optional-module retention is replaced by "install only applicable modules".
  - 73, 75, 78: one-time initialization authorization, cleanup scope and continuation after setup.
  - 219: README conversion and five-language default.
  - 267: checks apply to installed modules rather than "sections 9–13".
  - 91, 92: section 1.3 no longer points at section 13 for software updates (updater clauses moved to the updater module), and a verified upstream assembler/verifier may run for modular upgrades.
  - 336, 338, 340, 348, 349, 351, 358, 359, 368: section 12/13 README and release-note defaults, local-first CI and the linked-release verification wording.
  - zh-TW 333: corrected a pre-existing v2.5 build mistranslation ("not only" → "do not migrate") to match the other four locales.
- Installed language AGENTS: only old lines 3 and 4 (version marker and the old section-reference bullet) are replaced per locale; all other old lines are present.
- Root AGENTS is the bootstrap entry, not an installed rule file. It was intentionally revised for the modular flow and now includes a full English guide; 11 old bootstrap lines were rewritten (3, 4, 14, 19, 20, 21, 22, 23, 25, 27, 29). Their obligations were reviewed and retained in the revised Chinese and expanded English guides.
- The two v2.5 updater clauses are present in the updater module; release authorization 13.2 remains in the required release module. Stable sections 9–11 are preserved in their modules.

## Additional review fixes

- Assembly: dependency-added products now receive their default modules; property "Scope" is descriptive rather than a copy of the status; `partial` requires a short non-sensitive area in `areas`; unknown/mixed project types can record `product: other`; `new_tab` is not applicable without `features/frontend` and cannot be enabled without it.
- The contradictory `ci=cloud_first` value was removed; CI is `local_first` or `pending`. Game and extension defaults now include product UI localization, matching the installable-software rule.
- `--source` must not be the all-zero placeholder; the assembler records the supplied commit but does not fetch or verify it. Tests derive the source from the checkout HEAD and verify that commit contains candidate modules. The README now states the trust boundary explicitly.
- English now calls the table "Assembled modules"; the stale "Optional modules" label was only in English. The English bootstrap guide was expanded to mirror the Chinese eight steps.
- Cross-locale review fixed the Spanish destructive-command default, missing exclusivity ("only") in README/Android/documentation clauses, the Japanese security heading, Spanish switching wording, and the zh-TW build prohibition. Release local-first wording now applies to formal releases in all five locales. Tests and manifest hashes were updated after each change.

## Assembly and CLI checks

- 14 passing tests cover: 190 hashes, 36-module file sets, profiles, reversed-selection determinism, required/omitted/dependency errors, default cascade from a selected feature to its product defaults, explicit omission of a default, property defaults/scopes, partial areas, product Other with known products, game/extension localization defaults, provenance, source placeholder rejection, path containment, CRLF canonicalization, missing-final-newline rejection, modified-file rejection, CLI output/verify/no-overwrite, and CLI `--omit`/`--properties`.
- Independent checks confirmed: all five locales have the three release-note icons 🔧/💡/⚡; release asset classification (Windows/macOS/Linux, SHA256SUMS.txt) is present; local-first CI text is present; all five root READMEs link to all five language files; all 190 blobs match Git; all 36-module file sets match.
- The root READMEs now state that the template itself needs no installation but the assembler needs Python 3.8+; the README project tree lists all five README files.

## Initialization simulations (disposable projects)

Eight projects were initialized from the candidate commit; all passed local checks and allowed-path/secret/user-file checks. The two local-only projects were verified not to push. Results:

- desktop-windows-zh (zh-CN): 13 modules; desktop/windows defaults; push to a local bare remote verified; `PROJECT-NOTES.md` preserved.
- website-seo-en (en): selecting only `features/seo` pulled the website product and its defaults; 9 modules; local-only with remote configured; remote stayed at the baseline; custom `README.en.md` and `languages/user-notes.txt` preserved.
- mobile-android-zh-tw (zh-TW): 10 modules; omitted `features/i18n` and recorded `ui_i18n=disabled`; push verified.
- mcp-ja (ja): 6 modules; no frontend, so `new_tab` is not applicable; push verified.
- unknown-es (es): no product module; project type recorded Other; README languages explicitly limited to zh-CN/en with `readme=partial` and an area; unused README copies removed; push verified.
- mixed-en (en): website+desktop and two platforms; 16 modules; `product=other` preserved alongside known products; a user-modified template module was preserved and reported; push verified.
- recovery-library-en (en): interrupted after partial cleanup; missing template originals restored from the trusted baseline; candidate re-verified byte-for-byte; push rejected by a pre-receive hook, local commit retained and remote unchanged, then recovered and verified.
- first-task-cli-en (en): first actionable development task scenario, local-only; setup closure completed before any business code; no push. The trigger itself is policy text; this scenario records the first-task context rather than a runtime event.

All non-exception cases ended with a clean worktree, archived setup todo, real maps, the expected README set, only allowed paths staged, no secret-like content and no unmodified `languages/`/`bootstrap/` copies. User files and modified template files were preserved. The local bare remotes verified commit/tree equality, installed rules, READMEs, maps, archive and cleanup. GitHub-specific About was not exercised because no explicitly authorized GitHub test repository was available; non-GitHub remotes do not require it.

## Upgrade simulations

- v2.5 → v2.6 (zh-CN): constructed a v2.5 initialized project with custom property values (Git commit/push authorization, desktop/README/new-tab/installer/updater/SEO settings) and a custom rule section. The v2.6 official files were assembled for the same established scope; the section-by-section merge preserved the custom section, custom root-entry line and changed property values, and applied the new v2.6 rules. Only `AGENTS.md` and `docs/RULES.md` changed; README, maps, todo and design were untouched; no upgrade commit was created.
- Module-based v2.6 → synthetic v2.7 (zh-CN): reconstructed the old official baseline from the recorded source/selection/properties and matched it byte-for-byte. The synthetic future version is a test fixture only, not a proposed release. A three-way merge of the custom baseline and the new official files produced one conflict at the custom-section/provenance boundary; no other official change conflicted. The test resolved that conflict under explicit test authorization by preserving the custom section and adopting the new official provenance. The result contains the new version marker, new module rule, custom rule/property and new provenance; only `AGENTS.md` and `docs/RULES.md` changed; no upgrade commit or push occurred. A real project must report this conflict and obtain confirmation before applying it, per section 1.3.

The synthetic fixture itself passes the same 14 assembly tests.

## Remaining limitations

- No formal release, merge to main, tag or publication was performed.
- GitHub About/remote setup was not exercised; only local non-GitHub bare remotes were used for remote commit/tree verification.
- The module-based upgrade used a synthetic future version solely to exercise merge mechanics. The observed provenance-boundary conflict is a real merge behavior; the documented policy is to report conflicts and apply only after confirmation.
- The v2.5 upgrade used an equivalent section-by-section semantic merge rather than a clean Git line merge, because the v2.6 structure moves sections 9–13 into modules.
- The template's `docs/` `.gitkeep` placeholders remain after initialization. Current cleanup rules remove unused `languages/`, `bootstrap/` and template README copies, not documentation placeholders; the empty design directories still need placeholders. No unmodified language, bootstrap or template README copies remained in the tested projects.
