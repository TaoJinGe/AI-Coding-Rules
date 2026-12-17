# v2.6 candidate validation status

Baseline: 4b056849be900cc173a9557720b3114931385bfb (v2.5 main).

- The candidate is not a formal release. Main must remain unchanged until verification and review pass.
- A connector-based check confirmed 36 module IDs per locale, five locales, and 190 source rule/entry hashes. Comparing old sections 0–8 found the same eight replaced nonempty lines per locale (old lines 3, 4, 39, 73, 75, 78, 219, 267); remaining original nonempty lines were present. This is a textual check, not full semantic equivalence.
- The candidate intentionally changes initialization, optional-module retention, README/release localization defaults and local-first CI. Stable sections 9–13 are extracted; updater clauses are moved to the updater module, and release authorization 13.2 remains a required policy.
- Run `python -B bootstrap/test_assemble.py` on a real checkout. Verify old rules and translations clause by clause, including references to omitted sections and project-property defaults.
- Separately test first-task initialization, local-only/no-push, unknown/mixed project types, safe cleanup and restart/recovery in disposable projects; verify GitHub About, remote commit/tree and user-file preservation only in explicitly authorized test repositories.
- Validate upgrades from v2.5 and from a module-based baseline, preserving custom rules and project properties. Confirm five-language README and three release sections (🔧, 💡, ⚡), correct assets, and local-first CI.
- No real checkout test, full semantic review, remote setup test or formal release is claimed by this candidate.
