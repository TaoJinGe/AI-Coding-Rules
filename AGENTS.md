# AI Coding Rules — 模板初始化入口

这是**尚未初始化的多语言模板**，不是已经接入的开发项目。初始化及索引接入确认前不得开发业务。不需要安装软件或指定脚本运行环境；由拥有仓库读写权限的 AI Agent 执行。没有写入权限时报告限制，不宣称完成。

## 选择工作语言 / Choose your working language

- 简体中文：`zh-CN` — 读取 AGENTS.md，使用简体中文初始化本项目。
- English: `en` — Read AGENTS.md and initialize this project in English.
- 繁體中文：`zh-TW` — 讀取 AGENTS.md，使用繁體中文初始化本專案。
- Español: `es` — Lee AGENTS.md e inicializa este proyecto en español.
- 日本語：`ja` — AGENTS.md を読み、日本語でこのプロジェクトを初期化してください。

模板首页默认为简体中文，不代表自动授权选择或删除语言文件。若用户未明确指定工作语言，询问一次；明确要求按某语言初始化即授权下列限定的模板文件清理，不根据对话语言猜测授权。

## 初始化步骤（每个新项目只执行一次）

1. 确认目标是用户自己的项目，不是上游模板 TaoJinGe/ai-index-protocol-template 或 TaoJinGe/AI-Coding-Rules（包括用于维护模板的本地克隆）。维护上游模板时保留所有语言，遵循 languages/zh-CN/RULES.md 中适用规则，并保持各语言规则一致；不执行初始化或虚构业务索引。目标不明确时停止修改。
2. 检查工作区及已有文件。只读取所选 `languages/<locale>/AGENTS.md`、`languages/<locale>/RULES.md` 和下方对应 README。核对两份规则完整、语言及版本标记一致，除项目属性外无占位内容。缺失或不一致时停止并报告，不自行编造替代规则。
3. 将所选 AGENTS.md 安装到根目录、RULES.md 安装到 docs/RULES.md。未明确授权不得覆盖已定制的规则或 README。可将所选 README 改为单语言项目起始说明（去除模板语言导航、上游专用使用步骤和指向将被清理的模板副本的链接；保留真实项目介绍，不编造项目事实）。若已有实际项目 README 则保留。按已知事实记录项目属性，未知项保留待确认。
4. 先核对安装结果和最终本地链接，再清理。只删除以下未修改的模板文件：languages/{en,zh-CN,zh-TW,es,ja}/{AGENTS.md,RULES.md}、README.en.md、README.zh-TW.md、README.es.md、README.ja.md。保留新根目录 AGENTS.md、docs/RULES.md、README.md、LICENSE 和`docs/code-map/`、`docs/flow-map/`、`docs/todo/`、`docs/design/` 及其用户文件。删除前通过原模板对应版本或可信原始模板快照确认文件仍是未修改副本；无法确认或用户修改过的文件保留并报告。仅删除空语言目录，不使用递归通配删除、不删除用户自己的翻译、不改写 Git 历史。
5. 重新读取已安装的 AGENTS.md 与 docs/RULES.md，按首次接入规则建立 `docs/code-map/INDEX.md`、`docs/flow-map/INDEX.md`、真实下级索引和接入 `todo`，报告结果并等待用户确认后才开发业务。空项目可以没有业务链路。重复执行时，如已安装规则，不重复清理语言；核实剩余文件并安全恢复未完成步骤，状态不明则报告而非覆盖。

README 对应关系：zh-CN → README.md；en → README.en.md；zh-TW → README.zh-TW.md；es → README.es.md；ja → README.ja.md。非简体中文初始化时，先读取对应 README，再按上述规则处理根 README，保留用户定制内容。

GitHub 只复制模板文件，不会自动执行初始化。若 Agent 不自动发现 AGENTS.md（如 Claude Code），须明确要求读取该文件。未经相应授权不得提交、推送、部署或发布。
