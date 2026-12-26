# 规则组装

<p align="center">
  <strong>简体中文</strong> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.es.md">Español</a> · <a href="README.ja.md">日本語</a>
</p>

本目录随模板分发，只在初始化验证通过后删除；它不是业务运行依赖。仅使用 Python 3.8+ 标准库。Agent 必须先对照可信上游提交核实组装程序和清单。清单记录确切的 Git 对象哈希；组装程序只读取选定语言和模块的文件。组装程序记录调用者传入的 `--source`，但不会获取该提交，也不能证明文件来自该提交。

- `--locale`：zh-CN、en、zh-TW、es、ja。
- `--source`：经核实的确切上游提交，不是派生仓库的 HEAD。组装程序只记录该值；调用者必须核实该提交、组装程序和清单。
- `--select`：来自 manifest.json 的确切产品/平台/能力 ID，以空格分隔，可多选产品和平台。产品类型必须与已知实际开发需求相符，并完整采用 manifest 默认模块及依赖；简单版、首版、MVP、小型软件等范围描述不是省略授权。能力或平台模块不能脱离产品选择（依赖自动引入产品除外）；只有用户仅要求初始化且尚未确定产品时，可传空模块集完成通用初始化，后续再按第1.3节恢复专项。 安装所选项不等于功能完成；后续开发须按已安装 RULES 第1.4节把适用默认功能落实到设计、代码、构建配置、测试和验收。
- `--omit`：只可排除所选产品可选默认闭包中的模块；必选、显式选择或被未排除方依赖的模块不能排除。只有用户明确排除并直接确认后才可排除；适用性或平台限制的 AI 判断本身不构成授权；每个排除项必须提供 --omit-evidence。
- `--omit-evidence`：排除确认声明 JSON。每个 --omit 模块的值为 {kind, basis, quote, confirmed}：kind 只接受 user_explicit；basis 为 12-300 字符的排除说明；quote 为 4-1000 字符的用户原文摘录；confirmed 必须为 true。程序只校验结构、所选产品可选默认闭包与字段存在，不能证明用户原文真实性或语义授权，也不是不可绕过的证明；AI 必须依据真实用户消息，歧义、反问、未决定或条件式回答先要求用户明确确认，严禁伪造；人工复审核对记录。
- `--properties`：可选的状态覆盖 JSON 对象（UTF-8，可带或不带 BOM）。键：auto_local_ci、auto_version_push、seo、new_tab、readme、installer、updater、ui_i18n、release_notes、ci、product、areas、git_commit_auth、git_push_auth、release_auth、release_policy。状态为 enabled、disabled、pending、not_applicable、partial；`ci` 为 local_first 或 pending；`product` 仅接受 `other`，用于在已知产品之外补充未知项目类型。`partial` 必须在 `areas` 中有匹配条目；`areas` 是把属性键映射到简短非敏感区域说明的对象（例如 `{"readme":"partial","areas":{"readme":"Simplified Chinese and English only"}}`）。仅选中 `features/frontend` 时，`new_tab` 才可为 enabled 或 partial。这些属性不授予 Git 提交、推送或发布授权。 语言基准属性 ui_base_language、ui_fallback_language、release_notes_base_language 接受 pending 或 BCP 47 结构校验通过的语言标签（良构 ABNF，并拒绝重复 variant 与重复扩展 singleton；不查 IANA 注册表或实际适用性，不设整体长度上限）；非 pending 的界面语言需选中 features/i18n，发布说明基准需启用 release_notes；由开发者和产品实际情况决定，不默认简体中文或开发者工作语言。 readme=disabled 的默认单语初始化必须删除未请求且未修改的模板 README，并以实际工作树、暂存区、提交树及远程树核对，不因排除 features/updater 等模块而跳过。
- 正式版本任务开始前读取 docs/RULES.md 的项目属性表，当前表值是执行依据；用户直接改表后，下一次任务必须重新读取执行。两个开关 `auto_local_ci`、`auto_version_push` 均默认 `enabled`，可分别设为 `disabled`；重新组装或升级时把当前表值带回属性 JSON，保留已有明确限制。`auto_local_ci=disabled` 时不得自动运行 CI，只接受同一最终提交的合格证据；`auto_version_push=disabled` 时不得自动推送版本、创建或推送标签或发布，并优先阻断 `release_policy=linked`。CI 失败时不得推送、打标签或发布；普通开发不触发发版；开关只控制已获授权正式版本任务的执行步骤，不授予长期权限。
- 授权与发布策略属性：`git_commit_auth`、`git_push_auth`、`release_auth` 默认 `unauthorized`，接受 `unauthorized`、`one_time` 或 `{"mode":"standing","details":"..."}`。`release_policy` 默认 `manual`，接受 `manual` 或 `linked`；`linked` 必须同时具备长期正式发布授权，且本身不授予推送授权。长期授权的 details 必须非空、不超过 300 个字符，且不得包含 `|`、换行或控制字符。调用者必须记录授权日期、仓库、远程、分支、允许的操作、条件和例外；不得写入凭据、密钥或含凭据 URL。组装程序只校验格式，无法核实授权是否存在。不得从工具权限、Git 历史、文档默认值或本次初始化授权推断长期授权。一次性初始化授权记录在接入 todo；这些属性表值只能来自用户明确输入。
- 禁用默认能力模块时，排除该模块（必要时连同依赖它的模块），并设置对应状态；README/发布本地化关闭时，保留策略模块并将对应属性设为 disabled。项目实际需要的额外要求应写入经核实的项目规则/设计，而不是由组装程序自行编造。
- 不指定输出参数：显示计划和哈希，不写入文件。`--output`：创建新的候选文件（永不覆盖）。`--verify`：逐字节比较现有候选文件，不写入。程序不修改项目文件，也不删除或推送任何内容。只有验证通过并完成根 AGENTS.md 安全检查后才安装和清理。

示例（将 `VERIFIED_COMMIT` 设为经核实的确切上游 40 位提交）：

```sh
python bootstrap/assemble.py --locale zh-CN --source "$VERIFIED_COMMIT" --select products/desktop platforms/windows --output /path/to/new-candidate.md
python bootstrap/assemble.py --locale zh-CN --source "$VERIFIED_COMMIT" --select products/desktop platforms/windows --verify /path/to/new-candidate.md
```

其他语言使用相同的模块 ID 与固定顺序。首次组装只复制原文，允许确定性填充属性表和来源标记；不由 AI 归纳、重排或重新编号。正式发布前维护者运行 `python bootstrap/test_assemble.py` 和 `python bootstrap/test_workflow.py`；老版本条款追踪由维护者核验并记录。程序只负责候选组装与校验，初始化提交、README 生成及安全清理由 Agent 依据根入口完成。候选版需明确授权测试；未经完整验证不可作为正式版本。 派生项目默认只生成所选语言的 README.md，不生成其他语言文件或语言导航；`readme` 属性默认禁用，只有用户明确要求多语言 README 时才按指定语言生成。 运行永久测试需要包含 v2.5 基线提交和 v2.6.1 tag 的完整 Git 历史，浅克隆无法满足。
