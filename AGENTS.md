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

1. 确认目标是用户自己的项目，不是上游模板 TaoJinGe/ai-index-protocol-template 或 TaoJinGe/AI-Coding-Rules（仓库名比较不区分大小写，包括用于维护模板的本地克隆）。维护上游模板时保留所有语言，遵循 languages/zh-CN/RULES.md 中适用规则，并保持各语言规则一致；不执行初始化或虚构业务索引。目标不明确时停止修改。
2. 检查工作区、目标根 README 及已有规则。读取所选 `languages/<locale>/AGENTS.md`、`languages/<locale>/RULES.md` 和对应 README，核对版本、语言、完整性。通过可信原模板版本或快照（可用 Git 对象哈希比对，不必读取其他语言正文）确认原始模板文件及其路径；不能仅凭当前工作区或 HEAD 认定未修改。建立或恢复 `docs/todo/` 中全局唯一编号的接入任务，记录所选语言、版本、可信基线、授权范围、待处理路径、各步骤验证状态和用户确认状态；不记录密钥。中断时据此核对实际文件，只继续未完成步骤，无法安全判定则停止并报告。
3. 将所选 RULES.md 安装到 docs/RULES.md；暂保留根 AGENTS.md 初始化入口，最后才替换。未授权不得覆盖用户定制规则。若根 README.md 是经可信基线核实的未修改模板副本，必须将其改为用户自己的项目简介，而不是保留模板宣传、语言导航和初始化教程；若不存在则创建简洁项目简介。只使用用户确认的项目名称或可明确核实的目标仓库名称及真实信息，信息不足时仅写标题；不编造功能、技术栈、安装方式或开发状态。已有自定义 README 保留；无法判定则保留并报告。默认使用所选工作语言（用户另有要求从其要求），不强制多语言、不擅改 GitHub About。按已知事实记录项目属性。
4. 核对已安装规则、项目 README 和最终本地链接后，仅清理未修改的模板副本：languages/{en,zh-CN,zh-TW,es,ja}/{AGENTS.md,RULES.md}、README.en.md、README.zh-TW.md、README.es.md、README.ja.md。保留根 AGENTS.md 初始化入口和所选语言 AGENTS.md 源文件，直到第5步安装入口；保留 docs/RULES.md、README.md、LICENSE、地图、todo、设计目录及所有用户文件。删除前比对可信基线；无法确认或用户修改过的文件保留并报告。仅删除空语言目录，不递归通配删除、不删除用户翻译、不改写 Git 历史。逐项记录完成状态；未解决的清理项不得宣称已完成。
5. 核对所选 AGENTS.md 与已安装 docs/RULES.md，按其首次接入规则建立 `docs/code-map/INDEX.md`、`docs/flow-map/INDEX.md` 及真实下级索引，验证覆盖、链接、空状态和排除范围，记录结果。确认此前步骤后，将所选 AGENTS.md 安装到根目录，核实版本语言与内容，再按第4步安全清理其未修改的源副本和空目录。重新读取已安装规则，汇报实际状态并等待用户确认；只有全部初始化步骤验证通过且用户确认后才归档接入任务并开发业务。若中断时根 AGENTS.md 已安装，依接入 todo 中的基线、授权范围和待处理清单恢复，不重复覆盖或清理；已完成步骤不得重做，状态不明则停止并报告。

README 对应关系：zh-CN → README.md；en → README.en.md；zh-TW → README.zh-TW.md；es → README.es.md；ja → README.ja.md。非简体中文初始化时同样处理根 README，使用所选语言或用户指定的对外语言；保留用户定制内容。

GitHub 只复制模板文件，不会自动执行初始化。若 Agent 不自动发现 AGENTS.md（如 Claude Code），须明确要求读取该文件。未经相应授权不得提交、推送、部署或发布。
