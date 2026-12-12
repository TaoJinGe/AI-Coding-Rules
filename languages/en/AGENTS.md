# Project instructions — AI Coding Rules

<!-- AI Coding Rules v2.2 | locale: en | initialized rules -->
- Before any project edit, read docs/RULES.md sections 0–8 (mandatory), and only applicable sections 9–13. If missing or incomplete, stop edits and report; do not invent replacement rules.
- Check the setup `todo` and actual files; installed rules alone do not mean setup is complete. If unfinished, recover per docs/RULES.md, verifying README, maps, cleanup and user approval; do not develop business functionality before approval.
- Check relevant open `todo` tasks; start at `docs/code-map/INDEX.md` and follow relevant child indexes to locate files; start at `docs/flow-map/INDEX.md` for functional dependencies; read relevant design documents. Prefer the minimum necessary source and expand along dependencies only as needed.
- If indexes are empty or missing, the first task is real index setup and its todo only. Inspect actual structure; do not invent files/flows or modify business code. An empty project can have no flows. Report and get approval before business development. If only a part is missing, repair that part, not the entire project.
- Before editing: identify impact, relevant FLOW_IDs, project properties, risk and acceptance; prepare/update todo. New or materially changed functions need proportionate product and technical design. Ask before broad or unauthorized changes.
- After editing: verify changed behavior and affected dependencies, sync affected code-map and flow-map indexes at every relevant level and design docs, run applicable automated checks, tick verified todo items, archive completed tasks and report unresolved risks. Reuse valid checks; no false success.
- No needless repository-wide source reads, repeated scans, unrelated refactors, invented indexes, hardcoded secrets or unauthorized release/push. Follow file size and responsibility guidance in RULES.md, not a fixed file-count limit.
- Keep this project's working language (English) unless the user explicitly changes it. Project UI and public documentation localization are separate choices.
