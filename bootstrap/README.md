# Rule assembly / 规则组装

This directory is distributed with the template and removed only after verified initialization. It is not a business runtime dependency. Python 3.8+ standard library only. The agent must first verify the assembler and manifest against a trusted upstream commit. The manifest records exact Git blob hashes; only selected language/module files are read by the assembler. The assembler records the supplied `--source` commit; it does not fetch it or prove that the files came from it.

- `--locale`: zh-CN, en, zh-TW, es, ja.
- `--source`: exact verified upstream commit, not the derived repository's HEAD. The assembler records this value only; the caller must verify the commit, assembler and manifest.
- `--select`: exact product/platform/feature IDs from manifest.json, space-separated. Multiple types/platforms allowed. Defaults apply to selected products and to products added as dependencies; omit an optional default explicitly to exclude it. Unknown project types: omit unknown IDs, use common policy plus applicable known features, and record the product property as Other.
- `--omit`: explicitly omit optional defaults; required policy modules and explicit selections cannot be omitted. Dependencies cannot be omitted while dependents remain selected.
- `--properties`: optional JSON object of status overrides. Keys: seo, new_tab, readme, installer, updater, ui_i18n, release_notes, ci, product, areas. Statuses enabled, disabled, pending, not_applicable, partial; for ci, local_first or pending; `product` accepts only `other` to add an unknown project type alongside known products. `partial` requires a matching entry in `areas`, an object mapping a property key to a short non-sensitive area description (for example `{"readme":"partial","areas":{"readme":"Simplified Chinese and English only"}}`). `new_tab` can be enabled or partial only when `features/frontend` is selected. These do not confer Git or publication authorization. To disable a default feature module, omit it (and its dependents if needed) and set the corresponding status; for README/release localization opt-out, keep the policy module and set the property disabled. Actual extra project requirements belong in verified project rules/design, not invented by the assembler.
- No output flag: show plan and hashes, write nothing. `--output`: create a new candidate file (never overwrite). `--verify`: compare an existing candidate byte-for-byte, no writes. The program never modifies project files or deletes/pushes anything. Install and clean only after verification and the root AGENTS.md safety checks.

Example (set `VERIFIED_COMMIT` to the exact 40-character verified upstream commit):

```sh
python bootstrap/assemble.py --locale zh-CN --source "$VERIFIED_COMMIT" --select products/desktop platforms/windows --output /path/to/new-candidate.md
python bootstrap/assemble.py --locale zh-CN --source "$VERIFIED_COMMIT" --select products/desktop platforms/windows --verify /path/to/new-candidate.md
```

其他语言使用相同的模块ID与固定顺序。首次组装只复制原文，允许确定性填充属性表和来源标记；不由AI归纳、重排、重新编号。正式发布前维护者运行 `python bootstrap/test_assemble.py`；老版本条款追踪由维护者核验并记录。程序只负责候选组装与校验，初始化提交、README生成及安全清理由Agent依据根入口完成。候选版需明确授权测试；未经完整验证不可作为正式版本。
