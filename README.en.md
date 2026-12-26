<h1 align="center">AI Coding Rules</h1>

<p align="center">
  <a href="README.md">简体中文</a> · <strong>English</strong> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.es.md">Español</a> · <a href="README.ja.md">日本語</a>
</p>

<p align="center"><strong>Keep AI on track. Keep development under control</strong></p>

<p align="center">
  <a href="https://github.com/TaoJinGe/AI-Coding-Rules/releases"><code>v2.6.3 candidate · v2.6.2 stable</code></a> &nbsp;
  <a href="LICENSE"><code>MIT License</code></a> &nbsp;
  <code>AI Coding</code> &nbsp;
  <code>Vibe Coding</code> &nbsp;
  <code>GitHub Template</code>
</p>

---

The v2.6.3 candidate retains the v2.6.2 rules, authorization and assembly mechanisms, and fixes module selection, later specialized-module coverage, README cleanup and layout, language tags and base-language issues from three independent audits; it makes clear that installed rules do not equal delivered features: default installer, uninstall, in-app updates, localization and other applicable modules must be implemented in design, code, build configuration, tests and acceptance, with unfinished phased items recorded truthfully. The program checks only module structure, optional-default closure, omission-attestation fields and language tags passing BCP 47 structural validation (ABNF well-formedness plus rejection of repeated variants and extension singletons; no IANA registry or applicability check); it cannot prove quote authenticity or semantic authorization, and ambiguity requires explicit user confirmation by the AI with an auditable record for human review. Default single-language initialization must delete unrequested template READMEs and verify the actual worktree, index, commit tree and remote tree. It also completes the Windows installer wizard, install-location detection and in-app update rules. It is not a formal release.

## Get started

A free GitHub template for AI coding agents. Start your own project with a ready-made workflow for precise edits, persistent project knowledge and verified changes. The template itself needs no installation; the initialization assembler uses the Python 3.8+ standard library and reports a blocker if unavailable.

1. On this repository's GitHub page, click **Use this template → Create a new repository**.
2. Enter your own project name, choose public or private, and create it. You now own an independent repository, not a fork.
3. Clone your new repository to your computer (GitHub's **Code** button gives the clone URL), then open the project in your AI coding tool.
4. Send your first actionable development task (with target and platform), or explicitly request setup:

```text
Read AGENTS.md and initialize this project in English.
```

The agent selects modules using a fixed manifest, assembles exact text and verifies it, cleans unchanged unused originals, builds real maps and the selected-language README.md (additional languages only on explicit request), sets applicable GitHub About, archives, commits, pushes and verifies. Stop if setup alone was requested; otherwise continue the original authorized task. The first actionable task or explicit setup authorizes only these operations, subject to user/tool limits, not later commits/pushes/releases/deployments. GitHub does not execute setup; agents that do not automatically read AGENTS.md need an explicit instruction.

Generate only the selected-language README.md by default, with no other language files or unused language navigation; generate additional language files and navigation only when the user explicitly requests multilingual READMEs. Preserve custom content and use confirmed facts. About is one field in the public language or concise bilingual form.

## Upgrading an initialized project

Rules upgrades are independent of initialization; they never rebuild the project. No automatic network checks or upgrades by default. See [Releases](https://github.com/TaoJinGe/AI-Coding-Rules/releases) for formal versions and release notes, or subscribe to release notifications.

```text
Check the latest formal AI Coding Rules release (https://github.com/TaoJinGe/AI-Coding-Rules/releases). If a new version exists, read its upgrade procedure for my locale and safely merge into this project's AGENTS.md and docs/RULES.md, preserving all project properties and custom requirements. Do not reinitialize, edit other files or automatically commit/push; report conflicts first.
```

Existing older projects can also use this instruction. A check alone changes no files; verify the trusted old baseline and commit behind the new official tag before upgrading, and report conflicts. New users still initialize as above without installing a Skill or extra tools.

## Why use it?

- Reduce unnecessary source reads and context use by navigating indexes.
- Protect existing behavior by tracing dependencies before changes.
- Keep design decisions and tasks across sessions and agents.
- Use deterministic checks where useful; let the agent investigate exceptions.

## How it works

- **Rules** (`RULES.md`) — What rules must the AI follow?
- **code-map** — Where is the code and what does it do?
- **flow-map** — What behavior and dependencies may be affected?
- **design/product** — What should the product do, and why?
- **design/technical** — How and why is it implemented?
- **todo** — What remains, and what has been verified?
- **Automated checks** — Are mechanical rules and references consistent?

Read rules → navigate relevant maps/design → analyze impact → plan todo → implement and test → sync maps/design → run applicable checks → archive.

## Your project after initialization

```text
AGENTS.md
README.md
LICENSE
docs/
├── RULES.md
├── code-map/
│   └── INDEX.md
├── flow-map/
│   └── INDEX.md
├── todo/
│   └── completed/
│       └── 001-initialization.md
└── design/
    ├── product/
    │   └── .gitkeep
    └── technical/
        └── .gitkeep
```

Both maps start at `INDEX.md`. The agent creates child indexes by actual directories and functional domains, each at most 300 lines, recursively without a fixed limit. Read only relevant indexes.

languages/ holds five localized cores and product/platform/capability modules; bootstrap/ holds the manifest and assembler/verifier. Read only selected locale/applicable modules, copy exact text, then remove verified unchanged unused template originals and empty directories. Retain only root AGENTS.md and docs/RULES.md as rules. Maps, todo and design follow actual needs. Upgrades still edit only two rules without reinitializing.

Create `docs/design/prototypes/` on demand for page prototypes; use tool temporary storage or `.tmp/` for disposable files and safely clean afterward. Separate production source from design references and keep only necessary root files. Review rules at new tasks, context compaction and recovery rather than mechanically rereading throughout a continuous task.

## Compatibility and limits

Stack-agnostic; mixed projects select multiple and unknown types use common rules. The assembler uses Python 3.8+ stdlib, not a project runtime dependency. Report blockers if verification is unavailable. No guarantee of absolute compliance, token savings or bug-free code.

[English core rules](languages/en/RULES.md) · [Module selection and assembly](bootstrap/README.en.md)

## License

[MIT](LICENSE)
