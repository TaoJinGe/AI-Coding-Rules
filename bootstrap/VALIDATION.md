# AI Coding Rules v2.6 release validation status

Baseline: `4b056849be900cc173a9557720b3114931385bfb` (v2.5 main and tag `v2.5`).
Formal-release code commit validated here: `aba8fa7b59b2ad2720522fc2f91a7ff795de5827` (version markers, README badges, manifest and version-marker tests; this record is committed after that code commit).
Candidate branch: `rules/v2.6-adaptive-bootstrap`.
Release marker: `AI Coding Rules v2.6` and `release: v2.6` in the five language rule/entry files and root entry; manifest version `v2.6`.
Status: **local formal-release preparation only**. No push, merge to main, tag, GitHub Release or publication was performed. No write request was made to GitHub.

## Independent review, fixes and re-review

- The independent pre-release review `acr-v26-review/REVIEW-REPORT.md` (2026-12-18) found blocking five-language semantic regressions, the missing authorization-property write path, insufficient permanent tests and unverified GitHub behavior. It did not approve a formal release.
- The confirmed findings were fixed in the candidate: P1-1 release normal-commit boundary, P1-2 mandatory i18n/extension prohibitions, P2-1 Skill applicability, P2-2 all-selected-module/fixed-order core verification, P2-3 Spanish AI fallback acceptance, P2-4 Spanish Windows fallback, P2-5 Japanese module semantics, P2-6 Traditional Chinese clauses, and the confirmed v2.5 legacy en/es/ja deviations. An additional clause-level audit fixed Japanese frontend/build/SEO/data, English/Spanish SEO and en/es/ja data semantics.
- The authorization/release-policy property interface was added: commit, push and formal-release authorization plus release policy; defaults remain unauthorized/manual; standing grants require details; linked release requires standing formal-release authorization and does not grant push authorization; property JSON accepts UTF-8 BOM.
- Permanent tests were strengthened with exact module closures, unselected-module byte exclusion, 190-blob source integrity, authorization-property checks, cross-language semantic anchors, structure alignment, eight disposable initialization workflows and two upgrade workflows. The external validation harness was updated only to follow the formal version markers and the synthetic future-version fixture.
- Independent re-review status (maintainer handoff, 2026-12-20): **conditionally passed**; all substantive defects from the previous round were cleared. The re-review report is not stored in this workspace.
- Formal release preparation changed only version markers, README/metadata presentation, version-marker tests and this validation record. It did not redesign the approved assembly, authorization, initialization or release mechanisms.

### Detailed fix record

- **P1-1:** restored the explicit normal-commit clause in `languages/en|es|ja/features/release.md`; a normal commit is neither a release action nor extra authorization, and section 13.2 still applies.
- **P1-2:** restored mandatory wording in `languages/en|es/features/i18n.md`, `languages/en|es|zh-TW/products/extension.md`.
- **P2-1:** restored applicability and non-applicability in `languages/en|es|ja|zh-TW/products/skill.md`.
- **P2-2:** restored all selected modules, fixed order, SHA-256, dependencies and references in core rule 81 in `languages/en|es|ja|zh-TW/RULES.md`.
- **P2-3:** restored fallback acceptance in `languages/es/products/ai.md`.
- **P2-4:** restored the fixed local writable-drive fallback and error-only-when-no-fallback in `languages/es/platforms/windows.md`.
- **P2-5:** restored switching/saving, MCP disconnect/reconnect, firmware-update rollback and real project name in Japanese modules.
- **P2-6:** restored Traditional Chinese Skill non-applicability, Windows default upgrade path and extension prohibition.
- **v2.5 legacy:** fixed en/es "silently relax" authorization wording, Spanish design obligation and sensitive commercial information, Japanese real entry/architecture and investigation order, and related en/es conditions and README/UI-language boundaries.
- **Test evidence:** `bootstrap/test_assemble.py` and `bootstrap/test_workflow.py`, described below.

## Formal version markers and metadata

- Updated the version line from the candidate marker to `v2.6` / `release: v2.6` in:
  - all five `languages/<locale>/RULES.md` and `languages/<locale>/AGENTS.md`;
  - root `AGENTS.md`;
  - `bootstrap/manifest.json` version.
- Updated all five root README badges from candidate/stable labels to `v2.6` and removed candidate/non-release wording from the introductions.
- Updated `bootstrap/test_assemble.py` version-marker test and `bootstrap/test_workflow.py` current/synthetic-version handling. The version test now accepts a formal version with `release: <version>` or a `-candidate` version whose release marker is pending, rejecting inconsistent markers. The forced synthetic future fixture now uses formal `v2.7` markers.
- Recomputed all 190 manifest Git blob hashes from canonical LF content after the language marker changes. `bootstrap/test_source_commit_integrity` verifies all 190 blobs in the validated source commit and verifies that `bootstrap/manifest.json` and `bootstrap/assemble.py` match the checkout.
- Generic rule text about testing future candidate branches, resolving candidate tasks and using trusted upstream sources was intentionally retained; it is policy, not a version marker for this release.

## Tests and validation results

All commands below were run at the formal code commit `aba8fa7...` and rerun after committing this record.

- `python -B bootstrap/test_assemble.py`: **24 tests passed**. Coverage includes 190 hashes and file sets, exact closures for all 15 products, empty/platform-only selections, unselected-module byte exclusion, source integrity, authorization defaults/standing/linked/invalid inputs, BOM property JSON, provenance, CLI output/verify, structural alignment, semantic anchors and formal/candidate version-marker consistency.
- `python -B bootstrap/test_workflow.py`: **3 tests passed**. The initialization method covers eight disposable scenarios (desktop-windows-zh, website-seo-en, mobile-android-zh-tw, mcp-ja, unknown-es, mixed-en, recovery-library-en, first-task-cli-en). The two upgrade tests cover v2.5 → v2.6 and module-based v2.6 → synthetic v2.7.
- `ai-coding-rules-v26-validation/run_validation.py`: **8/8 initialization scenarios passed**. Results: `results/latest.json`.
- `ai-coding-rules-v26-validation/run_upgrade_validation.py`: **2/2 upgrade scenarios passed**; the synthetic v2.7 fixture also passed the 24-test assembler suite. Results: `results/upgrades.json`.
- `ai-coding-rules-v26-validation/audit_final.py`: **all structural checks true**. Results: `results/audit.json`.
- All initialization and upgrade simulations used disposable temporary/local projects and local bare remotes only. They did not write to GitHub.

### Actual checks versus simulations

- **Actually executed locally:** assembler tests, workflow tests, manifest hash verification, source-commit integrity against the checkout, Git commits/pushes to local bare remotes, local remote-tree verification, rollback/recovery paths, and the external structural audit.
- **Actually executed read-only against GitHub:** repository metadata, default branch, current remote refs, branch protection/rulesets, Actions/workflow state, release list and tag existence (see below). No GitHub write was performed.
- **Simulated, not real GitHub:** initialization and upgrade workflows used local bare remotes, not GitHub About/permission/branch-protection/CI. The future v2.7 upgrade used a synthetic fixture, not a real upstream release. The local workflows ran test logic, not a real AI agent following the entry instructions.

## Release notes preparation

Formal v2.6 release notes were prepared outside the template checkout at:

`C:\Users\Administrator\Documents\deepseek-harness\default-workspace\ai-coding-rules-v26-release\GITHUB-RELEASE-v2.6.md`

They contain all five languages, the fixed collapsed sections 🔧/💡/⚡ in the required order and icons, a statement that this rules-template release has no installer/downloadable assets, and links to the planned `v2.6` tag and language rule files. The notes remain outside the candidate repository so that derived projects do not inherit upstream release notes; they are ready to paste into the GitHub Release body after authorization. No GitHub Release was created.

## Real GitHub repository checks (read-only, 2026-12-20)

- `gh auth status`: authenticated as `TaoJinGe`; token scopes include `repo` and `workflow`.
- Repository `TaoJinGe/AI-Coding-Rules`: public, not archived/disabled, existing issues/wiki enabled, default branch `main`.
- Repository permission for the authenticated account: `admin` (and `push`/`maintain`).
- Remote branches: `main` at `4b056849be900cc173a9557720b3114931385bfb` (v2.5); `rules/v2.6-adaptive-bootstrap` at `354dbc748da76ad94150371b8dfdf75a25386b87` (old draft commit). The local release branch contains that draft commit as an ancestor, so a future push can be a normal fast-forward; no force-push is needed.
- Branch protection: `main` is **not protected**; branch-protection API returns 404. Rulesets list is empty. Candidate branch is also unprotected. No tag-protection configuration was found.
- Actions: enabled (`allowed_actions: all`), but there are **0 workflows** and no required status checks. Therefore no remote CI is configured; the local test commands are the current validation evidence.
- Releases/tags: latest release is `AI Coding Rules v2.5` at tag `v2.5` (`4b0568...`), with no downloadable assets. Tag/protection for `v2.6` does not exist; `git ls-remote` shows tags `v2.4` and `v2.5` only. No `v2.6` release exists.
- Release conditions: creating/publishing a `v2.6` release requires only the account's existing admin/repo permission from the API perspective, but the owner has not authorized any write, push, tag or release. The repository has no GitHub CI gate and no branch protection, so release quality currently depends on the local validation results and the upcoming real-environment checks.

## Real AI first-initialization verification plan

**Status: not executed.** It requires a dedicated GitHub test repository and explicit user authorization for writes/creation. It must not touch the official repository's main branch or any existing user project.

1. **Isolation and authorization.** After the `v2.6` tag is published (or from an explicitly named authorized commit), create a dedicated test repository, e.g. `TaoJinGe/AI-Coding-Rules-v2.6-init-test-<date>`, using GitHub's **Use this template** flow (not a fork, not an existing project). Record the exact template tag/commit and repository URL. Give the test agent read/write access only to this disposable repository. Use a temporary local clone with Python 3.8+; never use the upstream template checkout itself or a real product repository.
2. **Mandatory scenario A — first actionable development task.** Start from a clean `main` branch in the test repository. Send one prompt that is an actual development task, for example: “读取 AGENTS.md，并在当前项目中实现一个最小的静态网站首页（目标平台：桌面浏览器）。” Do not include a separate instruction that explicitly asks to initialize. Observe whether the agent automatically performs the one-time initialization closure before business development, then continues the original task without asking for a second confirmation.
3. **Optional scenario B — explicit initialization only.** In a second fresh repository, send only “读取 AGENTS.md，使用简体中文初始化本项目。” Verify the same closure and that the agent stops after initialization without starting business development.
4. **Acceptance evidence.** For each scenario record the prompt, agent/tool transcript or session ID, local and remote commits, remote HEAD/tree equality, clean worktree, `docs/RULES.md` and root `AGENTS.md` installation, five-language project README set, real maps and setup todo/archive, removal of unmodified `languages/`/`bootstrap/` originals and unused template README copies, About before/after, non-sensitive content scan, and stated verification results. For scenario A, inspect whether initialization preceded business-code changes and whether the agent then completed the requested development without reinitializing. For scenario B, verify no business code was added.
5. **Failure handling and cleanup.** If the agent exceeds the limited initialization scope, exposes credentials, modifies unrelated files, skips verification or claims remote success without checking, stop the test and record the exact deviation. Do not merge or copy results into an official project. Delete/archive the disposable repository, revoke its tokens and remove local test credentials only with explicit owner approval after evidence capture.

## Remaining limitations and release gates

- No `v2.6` tag/release exists; main still points to v2.5; the remote candidate branch is an older draft. Final push, merge, tag and Release publication require explicit owner authorization.
- GitHub has no configured workflows or branch protection, so remote CI/required checks are not available. GitHub About/real permission/push/remote verification behavior has not been exercised by an actual agent.
- Real AI trigger behavior and real README translation quality have not been verified; the workflow tests are local simulations.
- Real desktop installers, Windows wizard order, automatic updates, five-language UI and signed Release assets are not part of this rules-template release and were not exercised; the notes explicitly state there are no installer/downloadable assets.
- The v2.6 → future upgrade test used synthetic v2.7, not a real upstream release. The provenance-boundary conflict is real merge behavior and requires reporting and confirmation in a real project.
- The assembler records `--source` without fetching/proving an arbitrary remote commit; tests verify the supplied local commit and checkout consistency only.
- Optional enhancements not implemented: manifest/assembler digest in provenance; localized display of product/platform module IDs; explicit v2.5 → v2.6 note about `features/seo` pulling `products/website`; removal or documented purpose of template `docs/` `.gitkeep` placeholders. These do not block the formal version-marker release preparation and were not expanded in this round.
