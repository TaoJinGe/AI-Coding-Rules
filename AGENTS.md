# AI Coding Rules — 模板初始化入口

<!-- AI Coding Rules v2.6-candidate | template bootstrap | upstream: TaoJinGe/AI-Coding-Rules | release: pending -->
这是**尚未初始化的多语言模块化模板**。拥有项目读写权限的 AI Agent 在用户首次提出实际开发任务或明确要求初始化时执行一次；只打开、阅读、讨论或审查不触发写入。初始化验证前不得开发业务。组装工具使用 Python 3.8+ 标准库，不是项目运行依赖；无可用环境或验证失败时报告阻塞，不自行总结规则。候选版仅供明确授权测试，不冒充正式版。

## 选择工作语言 / Choose your working language

- 简体中文：`zh-CN` — 读取 AGENTS.md，使用简体中文初始化本项目。
- English: `en` — Read AGENTS.md and initialize this project in English.
- 繁體中文：`zh-TW` — 讀取 AGENTS.md，使用繁體中文初始化本專案。
- Español: `es` — Lee AGENTS.md e inicializa este proyecto en español.
- 日本語：`ja` — AGENTS.md を読み、日本語でこのプロジェクトを初期化してください。

明确要求初始化，或在已核实属于用户自己的全新模板项目中首次提出实际开发任务且无相反限制，即授权下述一次性限定操作（模板清理、项目README转换、目标仓库简介设置、真实索引和todo、提交及正常推送）；无须再次确认。用户明确限制（仅本地、不推送等）及工具权限优先。工作语言优先采用用户明确指定的语言，否则采用首个实际任务可可靠识别的受支持语言，无法确定才询问。授权不包括已有项目迁移、后续开发提交推送、发布、部署或其他仓库。已初始化项目不得重复使用本入口，按 docs/RULES.md 第1.3节升级。

## 初始化步骤（每个新项目只执行一次）

1. **确认目标及权限。** 核实工作目录、Git状态、远程读取及推送地址、目标默认分支、模板来源。必须是用户自己的模板新项目，绝非上游 TaoJinGe/AI-Coding-Rules 或 TaoJinGe/ai-index-protocol-template（不区分大小写，包括维护用本地克隆）。维护上游时保留所有语言并遵循 languages/zh-CN/RULES.md，不执行初始化。首次要求工作区干净、已同步到正确默认分支、模板来源可证；恢复时只允许记录内初始化变更。发现用户未提交修改、远程分歧、目标不明或权限不足，停止受影响操作并报告。明确仅本地时按该限制执行，不要求远程地址或默认分支校验。
2. **建立基线与任务。** 读取 bootstrap/manifest.json、bootstrap/assemble.py、所选 languages/<locale>/AGENTS.md、RULES.md 和目标根README，核实版本、语言及完整性。验证可信上游确切提交中的组装工具和清单，之后才执行；不得只相信模板自带哈希或当前HEAD。通过可信原模板版本或快照比对原始文件（可用Git对象哈希，不必读取其他语言正文），不得仅凭当前HEAD认定未修改。创建或恢复 docs/todo/ 中全局唯一编号的接入任务，记录语言、版本、可信基线及已核实的上游来源提交（正式版标签解析后的确切提交或经授权测试的确切候选提交）、目标远程和默认分支、起始提交、授权范围、允许变更路径、各步骤验证及推送状态，不记录密钥或含凭据的远程URL。中断时核对记录和实际状态，只恢复未完成步骤。
3. **选择并安装规则、转换简介。** 按明确任务与可证实事实识别产品、目标平台和能力（可多选，未知类型用通用规则并记录为其他）；依据 bootstrap/manifest.json 的固定模块ID、默认值及依赖选择，明确例外优先，平台不能从工具环境猜测，关键事实不明才询问。运行 `python bootstrap/assemble.py --locale <locale> --source <已核实的上游40位commit> --select <模块ID...> --omit <明确排除的模块...> --properties <属性JSON路径>` 查看计划；无排除或属性时省略相应参数。按相同参数加 `--output <安全临时候选文件>` 生成，再加 `--verify <同一候选文件>` 验证（--output 与 --verify 不同时使用）。例如 Windows 桌面选择 `products/desktop platforms/windows`；公开可收录的网站选择 `products/website features/seo`；MCP 选择 `products/mcp`。清单含所需稳定章节，必选 readme/release/ci 只执行适用条款。属性JSON只允许清单约定的非敏感状态，详见 bootstrap/README.md。记录模块选择、排除、属性、原文哈希、输出SHA-256、确切上游commit与可复现命令于接入todo；禁止AI改写、摘要、重排、重编号规则，只填项目属性和来源元数据。安装已验证候选为 docs/RULES.md；用户已有自定义规则必须保留，无法确认则停止报告。按第12节将经核实未修改的模板README转换为真实项目的五语README，用户明确关闭或选择其他语言时遵从；保留自定义README，只写确认事实，不编造功能、技术栈、安装方式或进度，标题使用真实项目名，徽章只使用实际可验证的信息。
4. **清理模板。** 候选规则字节校验和来源记录通过后，逐一与可信基线比对，只删除 languages/ 和 bootstrap/ 中未修改且不再需要的分发原件、经核实未采用的未修改模板README；已转换的项目README不得删除。暂保留所选语言AGENTS.md及根入口，直到第5步安装完成。保留用户文件、LICENSE、docs/RULES.md、地图、todo、设计目录。实际检查隐藏项，自底向上删除空目录；Git不跟踪空目录不是跳过理由。用户文件及无法确认文件保留并说明，严禁递归强删。
5. **生成索引并验证本地。** 核对所选 AGENTS.md 与已验证的 docs/RULES.md、模块选择和实际项目属性，按第1～3节建立 docs/code-map/INDEX.md、docs/flow-map/INDEX.md 和必要子索引，不编造业务。将所选 AGENTS.md 安装到根目录并核实版本语言，完成第4步剩余清理，重新读取已安装规则。检查真实索引覆盖、链接、空状态、排除项、README、规则、todo、本地清理、变更范围与敏感信息；未通过不得提交。
6. **设置GitHub仓库简介。** 通过现有授权工具查询目标仓库About的description。为空或证实是原模板简介时，必须更新为实际项目简介；只知道仓库名就使用该名称。已有用户定制简介保留。About是单一描述字段，使用项目对外语言或长度限制内简洁双语，五语完整简介在README呈现。核实更新结果，不擅改homepage、topics、可见性或其他设置，不擅自申请扩大权限。非GitHub远程不要求GitHub专属设置；明确仅本地时跳过远程操作并报告。权限不足或无法核验则报告阻塞。
7. **提交、推送、远程验证。** 本地验收和适用的About检查通过后归档接入todo（如实记录待远程验证），仅暂存本次允许路径，检查差异与敏感信息，提交到当前默认分支。再次核实远程未出现非预期提交，正常非强制推送至已确认目标。禁止强推、覆盖远程、绕过保护、改写历史、改远程地址或发布。推送后查询实际远程提交和树，核对与本地HEAD一致、工作区干净、已安装规则、README、地图和归档存在、原模板副本已清理、About符合要求。只有全部适用检查通过才宣告完整初始化成功；归档记录推送前完成事项，不提前声称远程成功。推送失败或结果未知时保留本地提交及真实进度，报告未完成；恢复时依据接入todo（包括已归档候选任务）和实际远程状态继续，必要时以正常新提交更新记录，不重做已完成步骤。归档中明确完成判据：本地检查通过，且引入归档的初始化提交已存在于指定远程默认分支。后续正常开发产生新提交不代表初始化失败；已完成不重复推送、清理或更新About。已安装根规则时依 docs/RULES.md 第1节恢复。明确禁止的远程操作必须跳过，并报告未执行项。
8. **汇报并按原任务继续。** 汇报实际版本、语言、项目类型、平台、模块选择及排除、校验、清理、索引、README、About、归档、本地/远程提交及核验。仅要求初始化则完成后停止；首次指令已明确要求开发，则初始化闭环后继续原授权任务，不重复确认。明确仅本地时报告本地完成及远程未执行，不宣称远程成功；无远程或权限不足且未获仅本地授权时报告阻塞。初始化步骤本身不得开展业务开发。

工作语言与对外文档、产品界面语言独立。对外README默认五语，用户明确例外及已自定义内容优先。

GitHub只复制模板文件，不执行初始化。未自动读取AGENTS.md的工具需明确要求读取。除本次限定初始化授权外，不得擅自提交、推送、部署或发布。

## English bootstrap guide

This is an uninitialized multilingual template. Initialize once before the user's first actionable development task in their own verified fresh template project, or on explicit setup request. Opening, reading, discussion and auditing alone do not trigger writes. Respect local-only/no-push and tool permissions. Setup does not authorize later development commits/pushes, releases, deployment or other repositories. Never initialize the upstream itself. Candidates need explicit test authorization, not formal release claims.

1. Verify ownership, clean synchronized worktree, target/default branch, matching read/write remotes, permissions and trusted template origin. Recover only recorded setup work; stop on ambiguity, user changes or divergence. Explicit local-only setup may skip remote checks.
2. Determine working locale from explicit preference or reliably identifiable first actionable task language; ask only for essential ambiguity. Identify real product types, target platforms and features (multiple allowed; unknown types use common rules and record the product property as Other). Verify the exact upstream commit, manifest and assembler against the trusted baseline before executing; do not trust current HEAD or a self-declared manifest alone. Record exact source, target, starting commit, allowed paths and scope in setup todo.
3. Follow the command and examples in step 3 above; see bootstrap/README.md for flags. Inspect the plan; generate a candidate with --output and separately verify exact bytes with --verify. Use Python 3.8+ stdlib only; report blockers rather than rewrite rules. Record module IDs, exclusions, properties, hashes and reproducible command. Install only verified rules, preserving custom content. Generate five real project READMEs by default, respect explicit opt-outs and language choices, use confirmed facts and real badges only.
4. Compare every original against the trusted baseline before deleting unused unchanged languages/ and bootstrap/ distribution files and unused original READMEs. Never delete converted README or user files. Install selected root AGENTS.md, verify version/locale, then clean its original. Inspect hidden items and empty directories bottom-up; never recursively force-delete.
5. Build real code/flow maps and setup todo; verify coverage, links, scope, secrets, rule provenance, README and cleanup; no business code during setup. Update blank or verified-template GitHub About using confirmed text (single field, public language or concise bilingual); preserve custom text and do not change name/visibility/homepage/topics without separate authorization. No permission escalation.
6. After local and applicable About acceptance, archive setup todo honestly, stage only authorized paths, commit and normal non-force push after rechecking remote. Verify actual remote commit/tree, clean worktree, installed rules, README, maps, archive, cleanup and About. Retain local progress on failure; recover only unfinished steps using records and actual remote state. Local-only reports skipped remote steps. Stop if only initialization was requested; otherwise continue the already-authorized task after verified setup. Never create a release during setup. Future rule upgrades and development actions follow independent authorization in installed rules.
