<h1 align="center">AI Coding Rules</h1>

<p align="center">
  <a href="README.md">简体中文</a> · <strong>English</strong> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.es.md">Español</a> · <a href="README.ja.md">日本語</a>
</p>

<p align="center"><strong>Keep AI on track. Keep development under control</strong></p>

<p align="center">
  <a href="LICENSE"><code>MIT License</code></a> &nbsp;
  <code>AI Coding</code> &nbsp;
  <code>Vibe Coding</code> &nbsp;
  <code>GitHub Template</code>
</p>

---

## Get started

A free GitHub template for AI coding agents. Start your own project with a ready-made workflow for precise edits, persistent project knowledge and verified changes. No software installation required.

1. On this repository's GitHub page, click **Use this template → Create a new repository**.
2. Enter your own project name, choose public or private, and create it. You now own an independent repository, not a fork.
3. Clone your new repository to your computer (GitHub's **Code** button gives the clone URL), then open the project in your AI coding tool.
4. Send the following instruction to an agent with file read/write access:

```text
Read AGENTS.md and initialize this project in English.
```

The agent installs the selected rules, removes unchanged template copies and empty language directories, builds real maps, converts README, sets the applicable GitHub description, archives setup, commits and pushes to your own repository, verifies remote/local consistency, reports and stops. The initialization instruction authorizes only these steps; no second approval is needed, and it does not authorize later development pushes or releases. Permission blockers or user limits are reported honestly. GitHub itself does not run initialization; the instruction above also works with tools that do not automatically read AGENTS.md.

During initialization, the agent replaces an unchanged template README.md with your own project introduction, using confirmed facts only; it preserves a customized README.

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
└── design/
    ├── product/
    └── technical/
```

Both maps start at `INDEX.md`. The agent creates child indexes by actual directories and functional domains, each at most 300 lines, recursively without a fixed limit. Read only relevant indexes.

The template stores five localized rule packs in languages/ and five README versions. Only the chosen working language is installed into AGENTS.md and docs/RULES.md; other unchanged template copies are cleaned up once. The template ships only placeholders in map, todo and design directories; initialization creates map entries; business modules are created from actual needs. Your project's public README/UI may independently be multilingual.

## Compatibility and limits

Stack-agnostic: web, desktop, mobile, backend, libraries, CLI and other maintained projects. Works with agents that can read and edit project files (such as Codex, Cursor and Claude Code with explicit AGENTS.md instructions as needed). No forced runtime or checker script; reuse existing tooling and create recurring checks only when useful. Rules guide agents; they do not guarantee compliance, lower token use or bug-free code. Small demos may not need the full workflow.

[Read the complete English rules](languages/en/RULES.md)

## License

[MIT](LICENSE)
