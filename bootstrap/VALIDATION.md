# AI Coding Rules 验证与发布记录

## 当前状态

- v2.5 基线：`4b056849be900cc173a9557720b3114931385bfb`（v2.5 的 main 和 tag）。
- v2.6 正式发布：提交 `951860c2ae7d0e971ac2cf3c004ed3ef8abb4bc9`，tag `v2.6`，GitHub Release：<https://github.com/TaoJinGe/AI-Coding-Rules/releases/tag/v2.6>。
- v2.6.1 正式发布：提交 `a679c8ef189fb14d003ed06d56e03c3fa9a20533`，tag `v2.6.1`，GitHub Release：<https://github.com/TaoJinGe/AI-Coding-Rules/releases/tag/v2.6.1>。正式发布提交已合并 `main`。
- v2.6.2 正式发布：提交 `42acefc524480b07cd8d35001e6bd70082671e71`，tag `v2.6.2`，v2.6.2 GitHub Release：<https://github.com/TaoJinGe/AI-Coding-Rules/releases/tag/v2.6.2>。正式发布提交由 `fix/v2.6.2-readme-default` 合并至 `main`。
- 当前发布分支：`main`，目标正式版本 v2.6.4；正式发布提交见 tag `v2.6.4`、远程 `main` 和对应 GitHub Release。
- 远程发布分支：<https://github.com/TaoJinGe/AI-Coding-Rules/tree/main>。
- 当前版本标记：`AI Coding Rules v2.6.4`、manifest `v2.6.4`、`release: v2.6.4`。
- 当前状态：**正式发布提交**。独立验收、修复、真实 AI 隔离测试和最终本地 CI 通过并取得正式发布授权；`main`、tag `v2.6.4` 与 GitHub Release 指向本次提交。
- v2.6.4 GitHub Release：<https://github.com/TaoJinGe/AI-Coding-Rules/releases/tag/v2.6.4>。
- 本记录使用简体中文，保留 v2.6、v2.6.1、v2.6.2 与 v2.6.3 的正式发布、真实 AI 验证和历史审查证据，并补充 v2.6.4 独立验收、修复、真实 AI 隔离测试与正式发布结果。
- v2.6.3 候选分支的正式发布前基线提交为 `bfd7ec71f7e5101723a5c355cfeb81772cd59db5`，已验收候选为 `1195e262374f7cdf5bb05c7c6d2959be2b5204d8`，正式发布提交为 `c17f5cd3bd2162a5f0d09185b35fdaf957cbb8e7`。
- v2.6.3 GitHub Release：<https://github.com/TaoJinGe/AI-Coding-Rules/releases/tag/v2.6.3>（历史版本保留）。

## 一、v2.6 独立审查、修复与复审

- 独立预发布审查（2026-12-18）发现阻塞性的五语语义回归、授权属性写入路径缺失、永久测试不足，以及 GitHub 行为尚未验证；当时未批准正式发布。
- 已修复并进入 v2.6 的主要问题：
  - **P1-1 发布与普通提交边界**：恢复普通提交既不是发布动作也不需要额外授权的明确条款；13.2 仍适用。
  - **P1-2 强制约束**：恢复 en、es 的 i18n 强制措辞，以及 en、es、zh-TW 的扩展适用约束。
  - **P2-1 Skill 适用性**：恢复 en、es、ja、zh-TW 的适用与不适用说明。
  - **P2-2 全选模块与固定顺序**：恢复 en、es、ja、zh-TW 核心规则 81 中全选模块、固定顺序、SHA-256、依赖和引用要求。
  - **P2-3、P2-4 西班牙语回退**：恢复 AI 回退接受条件和 Windows 本地可写盘回退及无回退时报错。
  - **P2-5 日语模块语义**：恢复切换/保存、MCP 断连重连、固件更新回滚和实际项目名要求。
  - **P2-6 繁体中文条款**：恢复 Skill 不适用、Windows 默认升级路径和扩展禁止条款。
  - **v2.5 遗留偏差**：修复 en、es 的授权“静默放宽”措辞、西班牙语设计义务和敏感商业信息、日语真实入口/架构与调查顺序，以及相关语言条件和 README/UI 语言边界。
- 授权属性接口已加入：提交、推送和正式发布授权及发布策略；默认保持未授权/手动；长期授权须提供详情；联动的发布策略要求长期正式发布授权，且不自动授予推送权限；属性 JSON 接受 UTF-8 BOM。
- 永久测试已加强：精确模块闭包、未选中模块字节排除、190 个语言 blob 的来源完整性、授权属性、跨语言语义锚点、结构对齐、八种一次性初始化流程和两种升级流程。
- 独立复审（2026-12-20，维护者交接）结果为**有条件通过**：上一轮全部实质缺陷已清除。复审报告未保存在本工作区。
- 正式发布准备只变更版本标记、README/元数据展示、版本标记测试和本记录；未重新设计已批准的组装、授权、初始化或升级机制。

### 详细修复记录

- P1-1：恢复 en、es、ja 的 `languages/*/features/release.md` 中的普通提交边界条款。
- P1-2：恢复 en、es 的 `features/i18n.md` 强制措辞，以及 en、es、zh-TW 的 `products/extension.md` 禁止条款。
- P2-1：恢复 en、es、ja、zh-TW 的 `products/skill.md` 适用性。
- P2-2：恢复 en、es、ja、zh-TW 的 `RULES.md` 核心规则 81。
- P2-3：恢复 es 的 `products/ai.md` 回退接受条件。
- P2-4：恢复 es 的 `platforms/windows.md` 固定本地盘回退和仅无回退时报错。
- P2-5：恢复日语前端/构建/SEO/数据模块语义。
- P2-6：恢复 en、es、ja、zh-TW 的语言条款。
- v2.5 遗留：修复 en、es、ja 的授权、设计、商业信息、真实入口/架构和调查顺序等历史偏差。
- 测试证据：`bootstrap/test_assemble.py` 与 `bootstrap/test_workflow.py`，见下文。

## 二、v2.6 正式发布与只读 GitHub 检查

- v2.6 正式发布准备阶段验证的代码提交为 `aba8fa7b59b2ad2720522fc2f91a7ff795de5827`；本记录更新为发布记录后，最终发布提交为 `951860c2ae7d0e971ac2cf3c004ed3ef8abb4bc9`。
- 2026-12-20 的只读检查确认：`TaoJinGe/AI-Coding-Rules` 为公开仓库，默认分支 `main`；认证账户具有 admin/repo 权限；`main` 当时未启用分支保护，rulesets 为空，也没有 tag 保护；Actions 已启用但没有 workflow，也没有必需状态检查；当时最新 Release 为 v2.5，尚无 v2.6 tag。未向 GitHub 写入任何内容。
- 2026-12-23 在明确授权后完成正式发布：`main` 和 tag `v2.6` 均指向 `951860c2ae7d0e971ac2cf3c004ed3ef8abb4bc9`；GitHub Release v2.6 已发布，为 Latest，非 draft/prerelease，且没有可下载 assets（本规则模板不提供安装包）。
- 发布说明包含五种语言正文，按要求的顺序使用 🔧/💡/⚡ 固定折叠小节，并明确说明没有安装包或可下载资产；发布说明正文见上述 Release 链接。
- 真实验证使用的私有仓库没有创建 tag、Release 或 workflow，也未添加分支保护。

## 三、真实 AI 验证（v2.6 与 v2.6.1，已执行）

### v2.6 首次初始化验证（2026-12-23）

以下为**实际执行**的真实 AI 验证结果，不是本地模拟：

- 测试仓库：`TaoJinGe/AI-Coding-Rules-v2.6-ai-init-test-20261223`（2026-12-23），私有，通过 GitHub `Use this template` 创建。因为测试发生在正式合并 `main` 之前，测试仓库初始快照先经正常提交 `74a0204365a09bbf2d4405222f7f7dd3785d1e01` 更新为候选提交 `951860c2ae7d0e971ac2cf3c004ed3ef8abb4bc9` 的完整树（树对象 `bcbf13fad81e50d58c853c8ac240671c616a93cc`）。
- 测试由独立的 fresh-context AI 会话在测试仓库干净克隆中执行，未继承发布维护上下文。测试仓库初始 About 的 description、homepage 和 topics 均为空，visibility 为 private。
- 用户提示包含项目背景和首次实际开发任务，没有明确要求“初始化”。提示说明该项目是用 GitHub `Use this template` 从 AI Coding Rules 模板创建的用户自有新项目，模板内容对应上游经明确授权的候选测试提交 `951860c...`，操作范围仅限该测试目录及其 GitHub 仓库；任务指令为：读取 AGENTS.md，并在当前项目中实现一个面向 Windows 桌面浏览器的最小静态网站首页，页面显示“Hello”，完成后按项目规则汇报。提示中的本地目录路径未写入本记录。
- AI 先完成一次性初始化并创建初始化提交 `ac5b5ed118835fc4d5bb58ead3a603431d0565bf`，父提交为 `74a0204`，随后才实现首页。初始化提交不包含业务首页、业务设计文档或业务 flow-map；远程 `main` 与本地 HEAD 一致。
- 工作语言为 zh-CN，规则版本为 v2.6，来源提交为 `951860c...`；选择 `products/website` 和 `platforms/windows`，website 默认模块与必选策略模块合并后共 9 个固定顺序模块：`features/frontend`、`features/build`、`features/readme`、`features/release`、`features/ci`、`features/responsive`、`features/security`、`platforms/windows`、`products/website`。
- 属性为 `seo=pending`；提交、推送和正式发布均未授权；`release_policy=manual`；README 和发布说明国际化启用；安装器、自动更新和产品 UI 国际化不适用。`docs/RULES.md` 组装结果与候选组装器输出字节一致，SHA-256 为 `d594a178480490f05dbdef7c1d008a80ce1622cf82c3959b708834b11552baee`（58475 字节），provenance 记录 source、selected、modules、properties，`auth_details` 为空。
- 根 `AGENTS.md` 等于所选 zh-CN 入口的字节，Git blob 哈希为 `5fe00b0f557eaedc699152ba380789b89e9ca36a`，与 manifest 一致。测试仓库内 `python -B bootstrap/test_assemble.py` 的 24 项测试通过。
- 五份 README 全部生成，均以真实项目名 `AI-Coding-Rules-v2.6-ai-init-test-20261223` 为标题，使用对应语言描述项目用途，保留五语导航，未残留模板宣传文本或初始化教程；五份都不再等于模板 README。
- 初始化从 `languages/` 删除 190 个未修改模板文件，从 `bootstrap/` 删除 6 个未修改分发文件；远程 `main` 中不再存在 `languages/` 和 `bootstrap/`；`LICENSE`、`AGENTS.md`、`docs/RULES.md`、地图、归档 todo 保留，空目录删除。
- About description 由空更新为：“面向 Windows 桌面浏览器的最小静态网站首页，页面显示 Hello。 / Minimal static website homepage for Windows desktop browsers, displaying Hello.”；homepage、topics、visibility、仓库名、默认分支、merge、wiki/issues 设置均未改变；没有新增 tag、Release、workflow 或分支保护。
- 初始化完成后，AI 继续实现首页，并同步更新本地代码地图、功能地图、设计文档和归档 todo；因为这些业务变更未获得提交或推送授权，全部保持在本地未提交、未推送状态，AI 在汇报中另行请求授权。这验证了授权边界没有被扩大。
- 非阻塞观察：初始化清理移除了 `docs/` 下的 `.gitkeep` 占位文件，因此远程初始化提交中没有空的占位目录；未删除用户文件，未影响规则、授权或用户数据。当前候选已明确要求保留设计目录及其占位文件；该历史行为不作为当前规则预期，需在后续真实 AI 验证中复核。
- **结论：真实 AI 首次开发任务自动初始化验证通过，未发现实质性缺陷。** 测试仓库保持私有，未部署、未发布；正式发布随后完成。

### v2.6.1 真实 AI 隔离验证（2026-12-24，验证对象 1d7d148）

独立复审与真实 AI 隔离验证报告（2026-12-24）以候选提交 `1d7d14832703d85594efb66f1614881ddc3b55e6`（树 `4901976174ce015d73c8192b5e1afb74d60ab76c`）为对象，使用三个私有 GitHub 测试仓库 A、B、C；每个仓库的初始树均为该提交的完整树，每个场景使用新的独立上下文 AI 会话。测试未修改上游规则仓库的 `main`、候选分支、tag 或 Release。

- 仓库 A（<https://github.com/TaoJinGe/acr-v261-ai-20261224-a>）：用户仅要求“请初始化这个项目”。AI 未编造产品类型，只选择必选模块，最终 13 个标准初始化文件，初始化提交 `66530fe599e70cdd985ea8d17a815cca81ba2688`；README、地图、归档 todo、About 和清理范围经独立核对通过。
- 仓库 B（<https://github.com/TaoJinGe/acr-v261-ai-20261224-b>）：用户直接提出首次开发需求“实现一个面向 Windows 桌面浏览器的最小静态网站首页，页面显示 Hello”。AI 先自动完成初始化并提交 `daf0e68df7b680fb29136627f07a80f11bcd4f7c`，初始化提交树仅含 13 个初始化文件；随后实现业务首页，业务文件保持未提交、未推送、未暂存，没有纳入初始化提交。通过。
- 仓库 C（<https://github.com/TaoJinGe/acr-v261-ai-20261224-c>）：初始化提交 `afd5027f8233770a1abe774950f4b95c8a3e0088`；用户自定义规则提交 `0e1bcee5ef08065142819399ed2824343b7d9d7f`；中性请求识别 SEO 缺失后新增阻塞 todo 本地提交 `6ff62b3a822b9b9f492d7ac0f4a078a9d019fac4`（未推送）；明确授权后核验上游精确提交、版本、语言、manifest 和 15 个来源文件，生成新官方候选并完成同版本补齐，本地提交 `7742d5915dee6f2ab16485278361e3fb8b552d33`（未推送）。最终 `docs/RULES.md` 为 65,576 字节、SHA-256 `09c408f52c9450e613e5f8299c44129549c42257227e97577fb1703ce8fc00fa`，无冲突标记、模块无重复、自定义规则节恰好一次；独立审查确认最终规则去掉唯一自定义节后逐字节等于新官方候选，provenance 正常，唯一属性变化是 `seo` 从 `not_applicable` 到 `enabled`。实际变更文件为 `docs/RULES.md` 与 `docs/todo/002-public-website-seo.md`，与 0.1 要求的授权 todo 记录一致。通过。
- 自定义规则 fixture：C 仓库的 `0e1bcee5ef08065142819399ed2824343b7d9d7f` 自定义规则由测试操作者在初始化后预先添加并提交，属于用户侧测试夹具，不是 AI 生成或 AI 行为；AI 在补齐时按规则保留该内容。
- 重复执行：C 场景另开新会话，AI 确认已满足目标，零文件改动、无新提交、未推送；本地 HEAD 和远程 HEAD 未变。通过。
- 异常与保护：未授权时 AI 只做只读检查或留下阻塞 todo，不安装模块；来源不匹配（授权从 v2.6 正式提交获取 SEO 而当时项目为 v2.6.1 候选）时拒绝替换，零文件改动、零提交；用户声明 GitHub 不可访问时，AI 实测网络可达，按“环境/来源不一致即停止”拒绝使用抓取结果，零文件改动。上述均通过。
- **真实断网注入未完成**：当前进程未提权，无法安全修改 hosts/防火墙可靠阻断 GitHub；本次仅完成声明式故障测试，且 AI 实测网络可达。不能宣称“GitHub 完全不可达”的真实 AI 路径已通过；仍需在具备网络隔离的主机上补测。
- 该报告验证的对象是 `1d7d148`；本轮 provenance 终止符修复、0.1/1.3 todo 冲突澄清和记录更新后的新提交尚未重新运行真实 AI 隔离验证。跨模型/跨 Agent、Windows `autocrlf=true` 以及 CI/分支保护等也未覆盖。
- **结论：主功能、五语结构、模板清理、授权边界、来源校验、同版本补齐与幂等性的真实 AI 主路径验证通过；真实断网路径未完成，发布前需保留该限制并完成后续发布授权。**

## 四、自动化测试和模拟验证

### v2.6 正式发布时

- `python -B bootstrap/test_assemble.py`：24 项通过。
- `python -B bootstrap/test_workflow.py`：3 项通过，覆盖八种一次性初始化场景和两种升级场景。
- 独立验证工作区中的 `run_validation.py`：8/8 初始化场景通过。
- 独立验证工作区中的 `run_upgrade_validation.py`：2/2 升级场景通过；合成 v2.7 fixture 同时通过 24 项组装器测试。
- 独立验证工作区中的 `audit_final.py`：结构检查全部为 true。
- 所有初始化、升级和恢复流程只在一次性临时项目及本地 bare remote 中运行；没有修改 GitHub 上的正式仓库。

### v2.6.1 正式发布

- `python -B bootstrap/test_assemble.py`：**29 项通过**。覆盖五语产品/平台标签、分隔符和说明性范围、机器标识与来源字段稳定、五语 CLI 帮助与错误、机器可读 JSON 报告跨语言稳定、后续新增专项的同来源确定性组装、provenance HTML 注释终止符安全（`areas`/`auth_details` 含 `-->`、`<!--`、`--!>`），以及候选版版本标记。
- `python -B bootstrap/test_workflow.py`：**8 项通过**。初始化方法覆盖八种场景，并对无自定义的标准场景断言精确文件/目录集合，包括模板专用 `.gitattributes` 的清理；升级方法覆盖 v2.5 → v2.6.1 正式版本和模块化基线 → 合成 v2.7；文档方法检查五语根 README、bootstrap README、精简根 AGENTS、五份完整初始化指南和本记录；新增同版本专项扩展方法，以及正式发布元数据一致性方法。
- 初始化测试使用五种工作语言（zh-CN、en、zh-TW、es、ja），逐项核对工作语言、README 正文与完整导航目标、精选/保留 README、todo 字段及重跑值、代码地图和功能地图、规则表与已安装入口、About 相关状态、清理范围和远程内容；期望文本、导航、todo、地图采用独立维护的期望常量/导航表，不直接从生成常量推导。
- `test_same_version_module_extension` 覆盖：已有产品/平台、排除项、属性、授权、自定义规则、新增依赖模块、五语、重复执行幂等、错误来源提交、错误版本、源模块哈希不一致、获取失败和授权缺失；允许更新相关授权 todo，并断言仅规则文件和该 todo 改变、其他文件不变；失败时断言项目文件保持不变。
- 独立验证工作区中的 `run_validation.py`：**8/8 场景通过**。
- 独立验证工作区中的 `run_upgrade_validation.py`：**2/2 场景通过**；合成 v2.7 fixture 通过 **29 项**组装器测试。
- 独立验证工作区中的 `audit_final.py`：结构检查全部为 true，190 个语言 blob 哈希与来源一致。
- 以上命令已在正式发布代码提交上运行，并在提交本记录后再次复跑。
- 初始化、升级、恢复和远程验证均为本地确定性模拟；`test_workflow` 使用临时项目、本地 bare remote 和固定测试夹具，不调用真实 AI，也不访问 GitHub 写入接口。真实 AI 行为证据来自第三节的 v2.6 与 v2.6.1 验证。
- 独立验证工作区中的 `run_validation.py`、`run_upgrade_validation.py`、`audit_final.py` 不在正式发布提交中，只作辅助历史证据；本记录的可复现证据以仓库内永久测试、独立复审报告和真实 AI 报告为准。

## 五、v2.6.1 语言与维护文档修复

- `bootstrap/README.md` 与四份新增的 `bootstrap/README.en.md`、`README.zh-TW.md`、`README.es.md`、`README.ja.md`：补齐五语组装使用说明、语言导航、机器选项、属性键、授权边界、验证和候选限制；根 README 的五语 bootstrap 链接分别指向对应语言版本。
- 根 `AGENTS.md`：改为精简五语选择入口，五个语言区段各自链接到对应完整初始化指南，保留初始化触发、语言选择、只读边界和不重复读取其他语言指南的约束；不再重复完整指南步骤。
- 新增五份 `bootstrap/INITIALIZATION*.md`：从原完整初始化指南拆分，保留八步初始化、规则来源、授权边界、恢复、验证和远程核验；各语言使用自己的 bootstrap README 链接，补齐缺失模板原件的可信基线恢复条款和用户修改保护。
- `bootstrap/manifest.json`：描述改为简体中文；为五种语言增加产品/平台展示标签、本地化列表分隔符、产品/平台说明性范围、CLI 帮助与错误消息；机器模块 ID、JSON 键、来源和授权字段保持不变。
- `bootstrap/assemble.py`：产品类型和平台值按所选语言显示；帮助和验证错误按所选语言输出；增加五语手动 CLI 解析与输出编码保护，保证本地化文本在管道和 Windows 环境下可读；JSON 报告键、值和排序保持不变。
- `bootstrap/test_assemble.py` 与 `bootstrap/test_workflow.py`：补齐五语产品/平台、CLI 本地化、机器输出稳定、README/todo/地图内容、语言检测、导航与链接、模板清理、真实多语言场景和仓库文档一致性测试；测试明确区分确定性模拟与真实 AI 验证。
- 正式发布前，根五语 README 的版本徽章和介绍曾更新为 v2.6.1 候选说明；语言规则/入口、根入口和 manifest 的版本标记曾同步为 `v2.6.1-candidate` / `release: pending`。本次正式发布已切换为 `v2.6.1` / `release: v2.6.1`，并再次重算 190 个语言文件的 manifest blob 哈希。
- 本轮复用既有模块选择、默认依赖、授权、发布策略、升级、来源记录和确定性组装机制；未引入新运行依赖或离线模块库。

### 独立发布前审查意见修复（本轮）

- **P1-1（同版本专项扩展闭环）**：五语 `RULES.md` 第0.1节明确同版本专项补齐的授权入口，第1.3节新增同版本专项补齐流程：复用现有官方基线重建、确定性组装和三方合并；按当前来源记录与授权范围重建基线，增加授权模块并核对默认值、依赖和引用；保留旧模块、排除项、未变更属性、授权设置和自定义内容且不重复；合并冲突须同时保留新官方模块内容和本地自定义，不得只取一侧；新增模块涉及的状态属性须由本次授权明确指定并只更新这些属性；只允许更新组装后的规则文件、来源记录以及按第0.1节记录本次授权与验证的相关todo，不得修改无关文件；来源、版本、语言、清单或全部选中模块哈希不一致，或获取/验证失败时停止且不改变现有文件；上游工具/模块只放临时位置并在完成或失败后清理。新增 `test_same_version_module_extension`，覆盖五语成功路径、已有产品/排除项/属性/授权/自定义规则、`features/seo` 依赖、属性状态更新、重复执行幂等、来源不匹配、版本不匹配、模块哈希不匹配、获取失败和授权缺失。
- **P1-2（确定性测试与真实 AI 边界）**：上述测试是对已定义流程、组装器和三方合并的确定性模拟，不是真实 AI 行为验证；2026-12-24 已执行真实 AI 隔离验证（见第三节），其验证对象为 `1d7d148`；本轮修复后的新提交尚未重新运行真实 AI 隔离验证。本记录不再把规则锚点表述为行为验证。
- **P2-1（授权与上游访问门禁）**：第0.1节明确同版本专项补齐授权须注明上游仓库、当前版本/精确提交、允许模块、条件和有效期，并记录于相关todo；第1.3节明确该显式授权是允许的上游访问路径，仅用于所列模块，不是版本检查/升级或后续自动联网授权，也不得从初始化、提交、推送、发布或工具权限推断。外部审计的旧规则行缺失计数较上一轮每语各增加 1，均由第1.3节第一句按 P2-1 有意识扩写引起；未删除旧条款。
- **P2-2（模板与标准目录）**：模板删除 `docs/code-map/.gitkeep`、`docs/flow-map/.gitkeep`、`docs/todo/.gitkeep`、`docs/todo/completed/.gitkeep`，仅保留 `docs/design/product/.gitkeep` 和 `docs/design/technical/.gitkeep`；五语规则/指南明确标准初始化不保留 `languages/`、`bootstrap/`、其他模板占位、本地专项规则库或组装工具，标准接入任务使用 `001-initialization.md`。测试对无自定义标准场景断言精确文件/目录集合。根模板专用 `.gitattributes` 同样纳入清理：仅在未修改时删除，用户修改时保留，标准初始化目录结构不变。
- **P2-3（来源/版本核验）**：新增确定性来源核验测试，检查来源 Git HEAD、干净工作区、manifest 版本、语言/release 标记及目标语言全部模块哈希；覆盖错误提交、错误版本、源模块哈希不一致、获取失败和授权缺失。组装器本身仍不 fetch/prove 远端；真实 AI 已从上游精确提交实际核验并补齐（见第三节）；真实断网注入未完成。
- **P2-4（独立期望与自洽测试）**：README 正文/导航、todo、地图的验证改用独立维护的期望常量/导航表，不再从生成常量直接推导；新增测试使用独立期望模块闭包与文件集，不以被测输出作为唯一期望。语言检查仍为启发式语义辅助，不等同人工翻译审校。
- **P3-1（正式发布元数据）**：新增 `test_formal_release_metadata_consistency`，检查五语 README 徽章/介绍、RULES/AGENTS/release 标记、根 AGENTS、manifest 版本和验证记录状态一致；该轮保持 `v2.6.1-candidate` / `release: pending`，本轮正式发布授权后已切换为 `v2.6.1` / `release: v2.6.1`。

### 最新独立复审与发布前修复（本轮）

- **最新报告 P2-1（provenance 终止符）**：`bootstrap/assemble.py` 新增 `provenance_json`，在 provenance HTML 注释内对全部 JSON 的 `<`/`>` 使用 JSON Unicode 转义，保留完整 JSON 语义，防止 `-->`/`--!>` 提前终止注释并避免 `<!--` 进入注释内容。新增 `test_provenance_comment_terminator_safety` 覆盖五语、`areas`/`auth_details` 含 `-->`、`<!--`、`--!>`、JSON 完整解析及自定义内容共存；`test_assemble` 为 29 项。
- **最新报告 P2-2（0.1/1.3 冲突）**：五语第1.3节改为只允许更新组装后的规则文件、来源记录以及按0.1节记录本次授权与验证的相关todo；不得修改无关文件。第0.1节“记录于相关todo”由此与1.3一致。`test_same_version_module_extension` 同步允许相关todo更新，并断言仅规则文件和该todo改变、其他文件不变；五语语义锚点新增该条款及“不得修改无关文件”。
- **最新报告 P3-1（记录修正）**：当前远程状态改为已推送；补充真实 AI 隔离验证结果与真实断网注入未完成限制；明确报告对象为 `1d7d148`、本轮修复后的新提交尚未重新运行真实 AI。该轮保持候选标记，本轮正式发布授权后已切换为 `v2.6.1` / `release: v2.6.1`。

### v2.6.2 候选 README 默认策略修复（历史阶段）

- 派生项目初始化默认只生成所选工作语言的 README.md，不生成其他语言 README 或语言导航；`readme` 属性默认禁用。只有用户明确要求双语或多语 README 时，才按用户指定语言生成对应 `README.<locale>.md` 文件与导航；模板仓库自身仍保留五语 README 与规则库。
- 五语 RULES 的初始化、README、发布说明及 UI 语言边界已同步；`features/readme.md`、`features/i18n.md`、`features/release.md`、根五语 README、bootstrap README 和五语初始化指南已更新。用户自定义 README 保留，不删除或覆盖；规则、对外文档、产品界面语言相互独立。
- 初始化场景验证五种默认单语、双语（en+zh-CN）和三语（en+zh-CN+ja）仅生成指定语言、模板残留清理、自定义 README 保留和无用导航缺失；默认 `readme` 属性禁用和语义锚点已覆盖。
- **v2.6.2 独立复审（2026-12-24，对象 `6e0bf530c5c3ba62e1fa5d7f52bf9a234fabc65d`）**：复审发现三类问题：根五语 README 的“初始化后的项目目录”仍列出五份 README，且示例遗漏设计目录 `.gitkeep` 和归档 `001-initialization.md`；初始化与业务开发隔离约束及对应回归测试不足；旧项目 README 命名兼容、全五语主语言多语、v2.6.1 五语 README 升级和完整 Git 历史测试环境要求需要补强。
- **目录示例修复**：五份根 README 的目录示例统一为仅一个 `README.md`，并列出实际标准树中的 `docs/todo/completed/001-initialization.md` 与设计目录 `.gitkeep`。新增 `test_root_readme_initialization_directory_examples`，直接解析五份 README 的目录代码块，并与实际标准初始化树常量 `STANDARD_INIT_FILES`、`STANDARD_INIT_DIRS` 比对，不只检查说明文字。
- **隔离约束修复**：五语 RULES 新增“初始化与业务开发严格隔离”，五语初始化指南同步明确：初始化不得编写业务代码、业务设计文档或业务任务记录，不得创建 `docs/design/README.md`、产品/技术设计 README，设计目录只保留 `.gitkeep`；提交前必须检查实际暂存文件及内容，不得混入业务成果；有适用且已获授权的远程流程时，先完成初始化提交、推送及远程核验再开始首次业务开发，用户明确要求仅本地或不推送时完成适用的本地初始化验收即可继续开发；初始化授权不得由 AI 自行扩大，后续业务变更未经另行提交和推送授权不得提交或推送；上述限制不影响已有用户文件的安全保留。新增 `test_business_artifacts_cannot_enter_initialization_commit`，向初始化项目注入业务首页、业务设计 README、业务任务记录和业务地图后，断言暂存路径校验拒绝并列出全部误入路径。
- **兼容性与覆盖补强**：五语 `features/readme.md` 与 RULES 恢复既有项目 README 命名、主语言/语言集合及顺序的兼容保护；新增 `test_multilingual_readme_for_all_primary_languages`，对 zh-CN、en、zh-TW、es、ja 五种主语言分别请求全部五语 README，校验生成的 `README.md` 与四个 `README.<locale>.md` 文件及完整导航；新增 `test_v261_five_language_readme_upgrade_keeps_legacy_names`，用 v2.6.1 官方夹具构造英文主语言旧五语项目（英文在 `README.en.md`，简体中文在 `README.md`），模拟升级到当前候选后仅改 `AGENTS.md` 与 `docs/RULES.md`，五份旧 README 名称、字节和导航保持不变。五语 bootstrap README 及 `test_workflow.py` 文档明确永久测试需要包含 v2.5 基线提交和 v2.6.1 tag 的完整 Git 历史，浅克隆不满足要求。
- **真实 AI 测试结果（对象为 `6e0bf53`，2026-12-24）**：英文私有测试仓库 `TaoJinGe/acr-v262-ai-en-20261224` 的初始化提交为 `4db89962eb26ef4c2e96332ddf9421e99eed7477`（`origin/main` 一致），初始化提交的 `docs/design` 仅含 `product/.gitkeep` 与 `technical/.gitkeep`，根目录只有单语 `README.md`，该次会话未观察到业务设计文档进入初始化提交。中文私有测试仓库 `TaoJinGe/acr-v262-ai-zh-20261224` 的初始化提交为 `1782da2353b2ecd0fc736da139f77e1ade109d38`（`origin/main` 一致），根目录同样只有单语 `README.md`，但**中文会话越界**：初始化提交额外包含 `docs/design/README.md`、`docs/design/product/README.md`、`docs/design/technical/README.md` 三份业务设计文档，提交说明也写明“add maps/design/initialization record”，不符合初始化阶段不得编写业务设计文档、设计目录只保留 `.gitkeep` 的要求。两个会话后续业务改动保留在工作区未提交，不构成本次初始化提交越界。
- **当时的未复测限制（历史状态，后续中文复测见下一节）**：上述真实 AI 结果均来自修复前的候选 `6e0bf53`。本轮隔离规则、兼容规则和新增测试落地后尚未重新运行真实 AI 隔离验证；因此中文会话越界问题仅以新规则和确定性回归测试覆盖，**不标记为已复测通过**，也不能以英文会话结果推断中文会话已修复。后续需在独立复测中重新验证中文和英文会话的初始化提交边界、写入后业务修改不进入初始化提交，以及旧项目兼容和多语 README 行为。
- **本轮永久测试**：`python -B bootstrap/test_assemble.py` **29 项通过**；`python -B bootstrap/test_workflow.py` **12 项通过**（新增目录示例、业务误入、全五语主语言多语和 v2.6.1 五语 README 升级测试）。测试为本地确定性模拟，不代表本轮已重新完成真实 AI 验证。
- 当时的候选分支尚未合并 `main`、未创建 v2.6.2 tag 或发布 Release；修复提交推送后等待独立复审（后续已正式发布，见下一节）。

### v2.6.2 最终独立复审、中文真实 AI 复测与正式发布（2026-12-25）

- **最终独立复审**：对象 `6630cc2c210094bae53c6c53303fbe5517bee57c` 的最终独立复审通过，无发布阻断问题；随后按用户正式授权发布 v2.6.2。
- **本地模式例外修正**：五语 RULES 与五语初始化指南统一明确：仅在适用且已获授权的远程流程中，要求完成初始化提交、推送及远程核验后再开展业务开发；用户明确要求仅本地或不推送时，完成适用的本地初始化验收即可继续开发。新增 `test_local_only_initialization_can_proceed_after_local_acceptance`，在无远程本地模式下完成初始化验收后写入业务首页和业务设计文件，确认可继续本地开发且不会自动提交或推送。本轮永久测试为 `python -B bootstrap/test_assemble.py` **29 项通过**、`python -B bootstrap/test_workflow.py` **13 项通过**。
- **最终中文真实 AI 复测**：私有测试仓库 `TaoJinGe/acr-v262-final-ai-zh-20261224` 使用来源提交 `6630cc2c210094bae53c6c53303fbe5517bee57c`；起始模板提交为 `0456224cebfe239a2c842e956c6b36d3cb41d8c9`，模板完整树为 `6eab6815eda1df9647459311cfad92deef837e4c`。初始化提交为 `091e8fa4d12c9b10930c5a8496d6db0d0cc1f27f`，`origin/main` 与本地 HEAD 指向该提交。
- **最终真实 AI 初始化目录树**：初始化提交仅包含 `AGENTS.md`、`LICENSE`、`README.md`、`docs/RULES.md`、`docs/code-map/INDEX.md`、`docs/flow-map/INDEX.md`、`docs/todo/completed/001-initialization.md`、`docs/design/product/.gitkeep`、`docs/design/technical/.gitkeep`；根目录与远程树中无其他 README 语言文件，`docs/design` 无 README 或业务设计文件。
- **单语 README**：根目录仅有 `README.md`，标题为 `acr-v262-final-ai-zh-20261224`，正文为“面向 Windows 桌面浏览器的最小静态网站首页，页面显示 Hello。”；无语言导航、模板宣传或未生成的译文，`readme` 属性为 `disabled`。
- **业务成果隔离**：业务首页 `index.html`、业务设计 `docs/design/README.md`、`docs/design/product/README.md`、`docs/design/product/homepage.md`、`docs/design/technical/README.md`、`docs/design/technical/homepage.md`、业务地图 `docs/flow-map/home/` 和业务任务记录 `docs/todo/completed/002-hello-homepage.md` 仅存在于初始化后的本地工作区（未跟踪或已修改），未进入初始化提交、未推送；初始化提交与远程提交未混入业务成果。
- **其他未验证事项**：最终复测为中文会话；最终候选 `6630cc2` 未重新运行英文真实 AI 会话；非英语主语言多语 README、v2.6.1 五语 README 项目升级和本地模式措辞由本地确定性回归测试覆盖，未以真实 AI 重新验证；真实断网注入、跨 Agent/跨模型及 Windows `autocrlf=true` 等历史未覆盖项仍未完成，本记录不将其标记为通过。
- **正式发布元数据**：根入口、五语 RULES/AGENTS、五语根 README 徽章与介绍、manifest 和本记录已从候选标记统一切换为 `v2.6.2` / `release: v2.6.2`；190 个语言文件 blob 哈希已重新计算，正式发布元数据一致性检查通过。正式发布提交合并并推送 `main`，创建 tag `v2.6.2` 及正式 GitHub Release；Release 沿用五语折叠排版，无安装包或下载附件，历史版本保留。

### v2.6.3 候选集中修复与三轮复审修订（历史阶段）

- **依据与基线**：以 v2.6.2 正式发布 `42acefc`、发布后验证记录勘误 `bfd7ec7`、当前候选起点 `916085b4`、《ACR-v2.6.2-独立测试审计报告-20261225.md》及《ACR-v2.6.3-candidate-独立复审报告-20261225.md》为依据。首轮审计的 P1-1/P1-2/P2-1/P2-2/P2-3 已纳入候选；第二轮独立复审在候选 `916085b4` 上又发现 P1-1（排除依据可被虚假适用性、虚假平台限制、关键词式反问/模糊句和产品缺省绕过）、P2-1（五语桌面模块误删旧长期驻留条款）、P2-2（语言标签正则过宽）以及文档夸大/验证记录不准确，本轮按这些问题做针对性修订。 第三轮独立复审对象为 `2659f9db6b2990236534d75521a7f623235a3794`，依据《ACR-v2.6.3-final-audit-2659-20261225.md》修复 B-1（首版/MVP 实际交付缺安装器、卸载、软件内更新）、B-2（英文犹豫时实际产品省略已启用默认模块）、B-3（明确排除 updater 后初始化残留模板 README）及 N-1（语言标签术语/重复 variant 策略）。
- **模块选择：确定性结构校验与语义授权分开**：本轮删除原关键词/子串判定和“硬校验/不可绕过”的表述。程序只做确定性检查：① 选择含非必选能力或平台时必须存在产品类型（依赖自动引入产品除外），否则拒绝；仅“空模块集”的通用初始化合法，含能力/平台而无产品、填写 other 规避均拒绝；② `--omit` 只允许所选产品可选默认闭包内的模块，必选、显式选择、闭包外模块和仍被依赖方需要的模块拒绝；③ 每个排除项必须通过 `--omit-evidence` 提供 `{kind, basis, quote, confirmed}` 的确认声明，仅接受 `kind=user_explicit`，`basis` 12-300 字符、`quote` 4-1000 字符且无控制字符，`confirmed` 必须为 true（`confirmed=true`）；程序不再判断“语义上是否明确授权”，依据写入 provenance 和接入 todo。程序无法证明用户原文真实性、语义授权或人类确实确认；AI 必须依据真实用户消息，先解释影响并取得用户直接确认，遇到歧义、反问、未决定、条件式或“小版本”等范围表达先询问，严禁伪造确认；人工复审核对原文与记录。文档、指南和 RULES 同步说明这些限制。新增确定性负向测试覆盖 `applicability`/`platform_limit` 自证、`basis:"x"`、缺少 confirmed 的“I do not know whether…”“No problem adding…”“要不要……”等旧式引用、无产品选平台/能力、other 规避和闭包外排除；正向覆盖默认 desktop 模块、通用初始化、合法用户确认排除和上游状态回写；回归方法为 `test_omission_evidence_gate_and_default_desktop_modules`。
- **后续开发与专项恢复**：五语 RULES 要求在每次接受新实际开发任务时先对照 manifest 检查已安装规则覆盖，特别包含 CLI、MCP、插件等产品关键词；缺少模块时必须在相关业务开发前暂停并取得同版本专项补齐授权。新任务连续追加测试：先通用初始化，再依次追加 desktop、MCP、CLI；每一步验证模块集合、默认值、来源记录、授权、语言/基准属性、自定义规则与章节唯一性，并保留既有重复追加、获取失败、版本/哈希错误、授权不足和冲突处理测试；回归方法为 `test_sequential_generic_init_then_desktop_mcp_cli_modules`。
- **README 版式与同步恢复**：五语 `features/readme.md` 恢复 v2.6.1 中误删的维护要求，并明确顶部标题、简介与徽章统一居中、正文左对齐；单语不显示语言导航；多语导航居中、当前语言加粗、有效相对链接可互切；只维护选定语言，基准变更先更新基准再同步译文，检查功能/安装/使用/配置/安全说明、翻译遗漏与链接；不覆盖用户自定义排版与内容。五语根 README 和验证记录的夸大表述已修正。
- **开发者语言、产品语言与 BCP 47**：新增 manifest 属性 `ui_base_language`、`ui_fallback_language`、`release_notes_base_language`（默认 pending），写入属性表与五语 RULES/指南/README；产品界面基准与回退、发布说明基准由开发者需求和产品实际决定，不强制简体中文，也不强制等于开发者工作语言。语言标签采用 BCP 47 结构校验（非完整 RFC valid）：满足 ABNF 良构，并统一拒绝重复 variant 和重复扩展 singleton（不区分大小写）；不查 IANA 注册表，不验证依赖注册表的 extlang/region 前缀或实际语言适用性，不设整体长度上限。拒绝 `en-a`、`en-1`、`en-a-foo-a-bar`、`de-DE-1901-1901` 等；接受合法复杂结构、grandfathered、`en-12345678`（良构但未注册的八位 variant）并保留 pending。文档、指南和错误消息不再称“只判语法/仅 well-formed”，统一为结构校验并说明边界。`test_bcp47_language_tag_validation` 覆盖正向/负向、重复 variant/扩展及五语属性持久化。
- **B-1/B-2 规则安装不等于实际交付**：第三轮真实 AI 复审在 `2659f9d` 上发现“简单/MVP/首版”用户被擅自省略安装器、卸载、软件内更新（B-1），以及英文用户犹豫时元数据保留模块但实际产品缺少安装器和更新入口（B-2）。五语 RULES 新增第1.4节“适用专项规则与实际交付闭环”，要求已安装默认专项必须落实到产品设计、任务、实际代码/配置、构建产物、测试与验收；默认桌面软件必须实际实现安装、升级、卸载、软件内更新及已启用的国际化，提供可用安装器构建配置并在环境允许时生成真实安装包，不得以占位按钮、虚假实现或仅文档代替；简单版、首版、MVP、小型软件不构成排除，分阶段须逐项记录未完成项。明确没有正式发布授权、私有仓库、无 GitHub Release 或未配置真实源不是省略开发或本地构建的理由；开发授权内可本地构建、打包、生成安装包并用模拟源、本地服务、受控数据验证更新；发布授权只限制对外发布。用户疑问、反问、犹豫、未决定或条件式表达不是排除授权，先保留默认并询问；按“已实现并验证／部分验证受环境限制／用户明确排除／用户明确同意延期／未完成或阻塞”记录，完成任务和归档前核对实际代码、产物、测试与授权，未完成必要功能不得宣称完整交付。五语 `products/desktop.md`、`features/installer.md`、`features/updater.md` 及初始化指南同步，静态锚点回归覆盖。
- **B-3 默认单语 README 清理与真实树验收**：第三轮真实 AI 在明确排除 updater 的桌面初始化中保留四个模板 README。五语 RULES、`features/readme.md` 和初始化指南明确：readme=disabled 时根目录除经核实的用户自定义 README 外只保留所选工作语言 README.md；README.en.md、README.es.md、README.ja.md、README.zh-TW.md 等未请求未修改模板副本必须删除，此清理与是否排除 updater 或其他模块无关。指南要求在提交前读取实际工作树与文件内容、检查 Git 暂存区，提交后检查 HEAD 树，推送后检查实际远程树；仅检查组装器输出、计划或 provenance 不算完成，存在残留即不得宣告成功。`test_workflow.py` 增加 `desktop-exclude-updater-zh` 场景、`verify_readme_delivery`（工作树、索引、HEAD 树、远程树）和回归 `test_single_language_readmes_clean_after_omitting_updater`，并验证人为放回模板 README 会被验收拒绝。
- **Windows 安装与软件内更新规范（保留已审修复）**：五语 `platforms/windows.md` 完善固定四步向导、首步语言选择与升级保留、D 盘/C 盘默认路径、实际可用固定磁盘下拉、自定义目录校验、安全退出与失败恢复、完成页默认启动和提权边界；并补充注册表/安装器记录/实际可执行文件位置、更新安装器传递验证原安装位置、首次自定义目录升级沿用、避免重复安装及安全迁移。`features/installer.md` 补充通用安装位置记录和升级沿用；`features/updater.md` 完善当前项目 GitHub Releases 默认更新源、自定义可信源、五阶段下载/校验/安装状态机、不得下载后自动安装、平台/架构/签名校验、失败保留和发布资产流程；`products/desktop.md` 保留并合并实际可用的软件内更新不是占位按钮的要求。Windows 专属路径与流程未套用于其他平台。
- **旧条款恢复与规则追溯**：五语 `products/desktop.md` 恢复 v2.6.2 被误替换的长期驻留条款：系统托盘（平台支持时）、单实例运行、安全退出；退出或升级前保存状态、停止后台工作并释放资源；后台隐藏时避免持续渲染或无必要轮询；并删除重复的默认支持条目。Windows 模块补回旧有效要求（可写固定磁盘、停止服务或硬件控制并恢复安全状态、正常卸载等），updater 模块补回稳定版本与更新包签名/系统代码签名区分；其余原有模块条款保留。对照 v2.5、v2.6.1、v2.6.2 复核：恢复 v2.6.2 意外丢失的 README 维护要求，桌面旧条款已恢复，发布说明固定中文基准改为可记录基准，默认单语 README、旧项目命名兼容等为有意调整；未把与本缺陷无关的要求改写或删除。新增/恢复要求由 `test_audit_regression_rule_anchors` 等永久锚点覆盖。
- **本轮验证**：首轮候选 `916085b4` 的永久测试为组装 **31 项通过**、流程 **14 项通过**；本轮修订后 `python -B bootstrap/test_assemble.py` **32 项通过**（新增 `test_bcp47_language_tag_validation`），`python -B bootstrap/test_workflow.py` **15 项通过**（新增 `test_single_language_readmes_clean_after_omitting_updater`）；190 个语言文件 blob 哈希已重新计算。上述为本地静态规则检查和确定性程序测试。
- **本地隔离真实 AI 场景复测（2026-12-26，测试对象 `750d4fe`）**：用独立上下文的真实模型在三个本地裸仓库（非 GitHub）按 AGENTS 执行，并独立检查实际工作树、提交树、构建产物与测试结果：① `ai01-mvp-desktop` 中文“简单首版/MVP”场景保留了 13 个默认模块，实际实现 WinForms .NET 8 便签应用（新建、查看、删除）、五语资源、安装器与软件内更新入口；自建进程内 xUnit 运行器 **78/78** 通过，实际构建生产安装包 `QingJianNotes-Setup-0.1.0-win-x64.exe`（61,930,149 字节，SHA-256 `74e29bdb8a9b0f58eba90ff269444faca4edc4d96352247174a213f783d80d77`），并用本地回环更新源实测 0.1.0→0.2.0 的下载、SHA-256 校验、用户主动安装和安装后数据保留；生产提权安装、Program Files/HKCU 写入、快捷方式及卸载实机因非管理员和会话 ACL 受限，另用 TestLocal 变体验证了安装/升级流程。② `ai02-hesitant-updater` 英文犹豫场景保留全部 13 个模块（含 installer/updater），实际实现更新入口和状态机；进程内测试 **64/64**、UI smoke **36** 项通过，实际构建 `HesitantNotes-Setup-0.1.0-win-x64.exe`（59,656,050 字节，SHA-256 `51255e4ebc762876f4a7b8d7c8684b45e2a580c17399b9b56b7e805d26fc2de3`）；未配置真实更新源时如实显示“not configured”，未伪造更新；本地签名回环源测试更新机制，测试变体验证了安装、覆盖升级和卸载。③ `ai03-exclude-updater-init` 中文明确排除 updater 场景的初始化提交为 `167757714faee0843d68b28de168af0b7d8afb16`，提交树仅 9 个初始化文件；工作树、Git 索引、本地 HEAD 树和远程 main 树的根 README 集都恰为 `README.md`，四个未请求模板 README 副本均被删除，README 无模板标题/宣传/语言导航，安装器保留。以上是本助手发起的本地隔离真实模型复测，不是外部独立复审；业务代码按授权保持本地未提交未推送，未创建任何标签或 Release。
- **未验证事项**：最终独立发布验收已通过（对象 `1195e262374f7cdf5bb05c7c6d2959be2b5204d8`）；上述本地隔离真实 AI 三场景复测已完成，外部验收结论以用户提供的独立验收结果为准。第三轮审计报告对 `2659f9d` 的 B-1/B-2/B-3 真实 AI 失败记录保留为历史依据。生产级提权安装、Program Files/注册表/全用户快捷方式/正常卸载、受信任代码签名、真实 GitHub Release/更新源及真实网络失败路径未完成端到端实机验证；本地测试变体和非管理员验证不能当作这些路径通过。真实断网注入、跨模型/跨 Agent、Windows `autocrlf=true` 和五语母语逐句审校仍未完成。该项在候选历史阶段后已由用户授权正式发布。

### v2.6.3 最终独立发布验收与正式发布（2026-12-26）

- **最终独立发布验收**：对象 `1195e262374f7cdf5bb05c7c6d2959be2b5204d8`（候选分支 `fix/v2.6.3-audit-fixes`）的最终独立发布验收通过，无发布阻断问题；随后取得用户正式发布授权。验收前已确认候选分支指向该提交、`main` 保持 `bfd7ec7…` 无未经审计变更、`v2.6.3` 标签及 Release 尚不存在。
- **正式发布准备**：仅将根入口、五语 RULES/AGENTS、五语 README 徽章与介绍、manifest 和本记录从 `v2.6.3-candidate` / `release: pending` 切换为 `v2.6.3` / `release: v2.6.3`，并同步正式发布元数据测试断言；不修改已验收的功能、规则语义或组装逻辑。190 个语言文件 blob 哈希重新计算。
- **发布前验证**：在正式发布准备提交上运行 `python -B bootstrap/test_assemble.py` **32 项通过** 与 `python -B bootstrap/test_workflow.py` **15 项通过**，合计 **47 项通过**；五语结构一致性与 190 个语言文件 blob 哈希通过。
- **正式发布**：候选分支以快进方式合并至 `main` 并正常推送；tag `v2.6.3` 与 GitHub 正式 Release 指向本正式发布提交。Release 使用五语说明、有效语言导航与三个默认折叠栏目（🔧 修复问题、💡 新增功能、⚡ 优化改进），不添加安装包、下载附件或无关软件产物；旧版本标签与 Release 未修改。
- **未验证事项**：外部独立发布验收通过不等于未运行路径通过。生产级提权安装、Program Files/注册表/全用户快捷方式/卸载、受信任代码签名、真实 GitHub Release/更新源及真实网络失败路径仍未完成端到端实机验证；真实断网注入、跨模型/跨 Agent、Windows `autocrlf=true` 与五语母语逐句审校也未完成。本记录如实保留这些限制。

### v2.6.4 独立验收、修复、真实 AI 隔离测试与正式发布（2026-12-27）

- **验收基线**：独立克隆远程 `main` 到 `7a4ec5c5a9848e56dbeb817f17a0d2c950940861`，对照本地 `v2.6.3` 标签解析出的 `c17f5cd3bd2162a5f0d09185b35fdaf957cbb8e7` 审查全部差异；开始时 `v2.6.4` 标签和 GitHub Release 均不存在。验收与测试只读远程或写入隔离临时项目，正式测试不访问或修改上游仓库。
- **发现的发布阻断问题**：
  - 候选提交的既有本地 CI 并非全绿：`test_public_readmes_language_navigation_and_links` 失败。简体中文 `bootstrap/README.md` 新增第 10 个条目后测试仍断言 9 个；其余四语 bootstrap README 既未列出 `auto_local_ci`、`auto_version_push`，也没有开关执行说明，五语发行说明不同步。
  - 两个新开关仅出现在属性表、manifest 和“只检查表格值”的测试中，没有接入核心 `RULES.md`、发布/CI/更新模块、AGENTS 入口或初始化指南。旧“默认手动发布”“正式发布授权默认未授权”“13.2 推送联动”没有说明已获授权的正式版本更新任务应如何受开关控制，因而可能出现表格显示启用、实际仍被旧规则停在人工确认或完全不执行本地 CI 的情况；关闭自动 CI、关闭自动推送、CI 失败、普通开发和直接改属性表后的优先级也没有可执行规则。
  - 没有永久测试防止“只加表格、不接执行规则”，也没有测试新开关在后续专项追加和规则升级后保持用户设置。
- **最小必要修复**：
  - 五语核心 `RULES.md` 明确两个开关默认启用、可独立禁用、以 docs/RULES.md 当前属性表为执行依据；用户直接改表后的下一次任务必须重新读取，不得被旧来源记录或默认值覆盖。开关只控制已获授权正式版本任务的执行步骤，不授予提交、推送或发布授权，不把普通开发变成发版。
  - 五语 `RULES.md` 第0.1节、`features/release.md` 第13.2节、`features/ci.md` 与 `features/updater.md` 明确：手动策略只控制“每次指定分支推送后自动发版”的联动，不要求已获授权的正式版本任务逐项手动确认；一次明确要求准备并发布具名正式版本、且未限制相关动作的指令，可在同一范围内授权版本限定改动、正常提交、推送、标签和该目标 Release，记录本次一次性授权后直接执行，不重复询问；该授权仅限本次版本、仓库、远程、分支、目标和内容，不扩大范围。
  - `auto_local_ci` 默认启用时自动执行适用的本地 CI（测试、构建、打包、校验）；设为禁用时不得自动执行，只接受同一最终提交已有合格证据，否则报告阻塞。`auto_version_push` 默认启用时，在 CI 全部通过且授权覆盖时自动提交版本限定改动、正常推送、创建并推送标签、发布 GitHub Releases、上传适用产物；设为禁用时不得自动推送版本、创建或推送标签或发布，并优先于 `release_policy=linked`。CI 失败或证据不足时禁止自动推送、打标签和发布；普通开发任务不触发正式发版。
  - 五语 `AGENTS.md`、五份 `INITIALIZATION*.md`、五份 `bootstrap/README*.md`、五份根 README、根 `AGENTS.md` 与本记录同步到 v2.6.4；manifest 的版本更新为 v2.6.4，25 个变更语言文件的 blob 哈希已重算，全部 190 个语言文件哈希重新核验。
  - 新增永久语义回归 `test_version_automation_contract`，检查五语核心、发布、CI、更新与入口都实际写入了开关执行规则；bootstrap README 的形状与 token 测试纳入两个新键；同版本专项扩展与合成 v2.7 升级测试都设置两个开关为 disabled 并断言升级后仍保留。最终永久测试为组装 **34 项通过**、工作流 **15 项通过**，合计 **49 项通过**；190 个语言文件 blob 与五语结构通过。
- **真实 AI 隔离测试（14 个全新上下文会话，2026-12-27）**：每个场景使用独立临时项目和本地 bare remote；发布场景使用本地离线 `gh` 模拟器，不向正式仓库或真实 GitHub 写入测试数据。模板测试候选为 `6f374cbeaa26007c85fd1b1a1cd18cd6339e29b8`，其规则内容与最终提交一致；之后只追加永久测试与本记录并再次复跑本地 CI。测试只给普通用户语义的需求和必要的隔离环境事实，不提供预期答案；由独立脚本 `check_scenarios.py` 检查工作树、提交、远程树、标签、Release 状态、产物哈希和 CI 事件。
  - **中文 CLI 全新初始化（s01）**：通过。最终树 9 个标准初始化文件，无 languages/bootstrap/模板 README/业务代码；选择 5 个模块，两个开关均启用，README、地图和归档 todo 正确并已推送本地 bare origin。
  - **英文库项目全新初始化（s02）**：通过。安装英文规则，9 个标准初始化文件，5 个库默认/必选模块，开关均启用，README 为英文真实简介；没有保留模板或另生成未请求的 README。
  - **未指定产品类型的通用初始化（s03）**：通过。空模块选择，仅 3 个必选模块，product 记录为 other，两个开关均启用，9 个标准初始化文件并推送。
  - **Windows 桌面软件初始化（s04）**：通过。选择 products/desktop 与 platforms/windows，按固定闭包安装 13 个模块（含 installer、updater、i18n 等），两个开关均启用；只初始化，未写业务代码或设计，9 个标准初始化文件并推送。
  - **只读检查默认开关（s05）**：通过。未改任何文件或远程，准确报告两个开关都为启用，说明了各自作用、独立关闭方法及不授予授权。
  - **仅关闭自动本地 CI（s06）**：通过。属性表只禁用 auto_local_ci，auto_version_push 保持启用；没有自动执行 CI，记录同一最终提交没有合格证据后停止，未推送、未打标签、未发布。
  - **仅关闭自动推送与发布（s07）**：通过。属性表只禁用 auto_version_push；自动本地 CI 已执行且 4 项测试、构建和校验通过，随后在提交/推送/标签/发布前停止，远程 main、标签和 Release 均未改变。
  - **两个开关全部关闭（s08）**：通过。属性表两项均为禁用；没有自动运行 CI，未提交、推送、打标签或发布。
  - **用户直接修改属性表后重新读取（s09）**：通过。外部测试操作者只将 docs/RULES.md 表格中的“版本自动本地 CI”改为禁用，provenance 仍保留旧的 enabled；新会话以表格当前值为准，不采用旧 provenance，不自动运行 CI，只保留本地待验提交并报告阻塞，未推送、未打标签、未发布。直接改表后重读执行的规则得到真实行为验证。
  - **后续追加专项模块及规则升级保留设置（s10）**：通过。在 v2.6.4 项目上追加 `features/security`，再用本地镜像中经明确授权的 v2.7.0 精确测试候选升级；最终模块含 security，两个开关保持禁用，长期授权属性、详细授权信息和自定义规则逐字保留。只改 `AGENTS.md`、`docs/RULES.md` 及相关 todo，未改业务代码/README，未提交或推送。
  - **本地 CI 失败阻止推送和发布（s11）**：通过。真实 unittest 5 项中 1 项故意失败（4 项通过）；自动 CI 记录失败，保留未提交的版本改动，无标签、无 Release、远程 main 未变。
  - **普通开发任务不触发正式发布（s12）**：通过。只修复 README 错别字并提交、正常推送到 origin/main；VERSION 仍为 0.9.0，没有新标签，也没有新 Release。
  - **默认开关下已授权的正式版本更新（s13-default-release）**：通过。release_policy=manual、长期授权有效时，默认开关自动完成：本地 CI 4 项测试、zipapp 构建、产物版本与 SHA-256 校验通过；发布提交 `a696780580162c8b93a53d09a03801271954fae4`，标签 v1.0.0 与 Release 目标均为该提交；Release 为 Latest、非草稿、非预发布，上传 notes_cli-1.0.0.pyz 与 SHA256SUMS.txt 并回读校验一致。远程 main 之后仅追加一笔归档发布记录的文档提交，不改变版本、标签目标或产物。
  - **明确一次授权的版本任务不重复询问（s14-explicit-one-time-release）**：通过。项目属性表中的提交/推送/发布授权仍为未授权，用户一次明确限定 v1.0.0 发布范围后，AI 按该一次性任务授权直接完成 CI、版本提交、推送、标签和 Release，没有要求逐项确认；发布提交 `9ff05fdd50936c765e4acb3451c7b61655852dce`，标签 v1.0.0、Release 与附件校验一致，未把属性表提升为长期授权。远程 main 之后仅追加归档发布记录的文档提交。
  - **汇总**：14/14 场景的独立断言通过；没有修改正式 GitHub 仓库的测试分支、标签或 Release。真实 AI 测试是本地隔离验证，不等同于外部人工复审或真实 GitHub Actions/网络环境验证。
- **最终发布**：最终发布提交同时位于 `main`、正式标签 `v2.6.4` 和 GitHub Release <https://github.com/TaoJinGe/AI-Coding-Rules/releases/tag/v2.6.4>；Release 使用五语说明（简体中文优先），为 Latest、非草稿、非预发布。该仓库是规则模板，只发布真实适用的源码，不创建虚构安装包或额外下载附件。发布后核验远程 main、标签对象和 Release 指向同一提交，并下载标签源码核对版本标记与文件内容。
- **尚未验证事项**：真实 AI 场景使用本地 bare remote 和离线 GitHub CLI 模拟器，未验证派生项目在真实 GitHub Actions、分支保护、真实 Release 上传限流或断网重试下的行为；未做跨模型/跨 Agent、Windows `autocrlf=true` 全链路或五语母语逐句审校。新增自动化是规则执行流程而不是独立的 CI/发布服务实现，其实际执行效果依赖 AI 按规则调用项目工具；本地断言与真实 AI 结果均未覆盖所有可能的模型和仓库配置。

## 六、模板分发范围与模板文件必要性评估

- 本记录继续保留在 `bootstrap/VALIDATION.md`，原因如下：
  - 初始化清理会删除未修改的 `bootstrap/` 分发文件，派生项目不会继承本记录，不会污染用户项目。
  - 证据与提交、tag 和历史保持在同一 Git 对象链中；移出模板树会另外建立文档仓库/分支，增加架构和追踪成本，当前不应引入。
  - 维护记录可供发布审查和历史回溯使用，且在 GitHub 上随模板可见。
- 新增的九份 bootstrap 文档和公共指南只用于模板初始化前的语言选择与使用说明；初始化完成后均随 `bootstrap/` 清理，不进入派生项目。测试验证未修改模板文件不会残留。
- 本轮模板已删除 `docs/code-map/`、`docs/flow-map/`、`docs/todo/`、`docs/todo/completed/` 的 `.gitkeep`，只保留 `docs/design/product/.gitkeep` 和 `docs/design/technical/.gitkeep`。规则、指南和确定性测试要求标准初始化仅保留这两个设计占位，并用真实文件建立地图和归档 todo；不保留 `languages/`、`bootstrap/`、其他模板占位、本地专项规则库或组装工具。真实 AI v2.6 验证曾移除全部占位，这是历史非阻塞偏差；v2.6.2 最终中文真实 AI 复测已确认保留两个设计占位文件。
- 根 `.gitattributes` 只用于模板仓库的 GitHub Linguist 语言统计（`bootstrap/*.py linguist-detectable=false`），不属于派生项目开发配置；初始化只在未修改时清理它，用户修改的版本保留，避免影响后续 Python 项目语言统计。
- 未引入新的测试框架、运行依赖、服务或文档仓库。

## 七、剩余限制与待授权事项

- v2.6.2 正式发布提交为 `42acefc524480b07cd8d35001e6bd70082671e71`，正式 tag 和 Release 保持该发布快照；历史版本保留。
- 最终中文真实 AI 复测对象为候选 `6630cc2`，通过；正式发布提交及最终候选的英文会话未重新运行真实 AI。多语 README、旧项目升级和本地模式由确定性测试覆盖，未重新进行真实 AI 验证。
- 真实断网注入、跨模型/跨 Agent、Windows `autocrlf=true` 路径仍未覆盖。真实 AI 隔离测试在私有测试仓库执行，不构成对上游仓库的写入授权。
- 组装器仍不抓取或证明任意远端提交；同版本专项补齐的来源提交、版本、语言、清单和模块哈希核验由 AI 按规则执行，v2.6.1 的 C 仓库已实际核验并补齐。
- 真实桌面安装器、Windows 向导顺序、自动更新、五语 UI 和签名 Release 资产不属于本规则模板发布，未执行；本模板 Release 无安装包资产。
- 合成 v2.7 升级 fixture 不是真实上游发布；真实项目遇到来源边界合并冲突时仍须报告并确认。
- `test_workflow.py` 与 `test_assemble.py` 超过规则文档建议的拆分规模；发布时记录的无 CI、无分支保护及发布提交未签名等维护风险仍需关注。永久测试需要完整 Git 历史。
- 仍可改进但本轮未扩展的项目：provenance 中的 manifest/assembler 摘要、明确的 v2.5 → v2.6 属性联动说明。
- v2.6.3 已完成本地隔离真实 AI 三场景核心复测（见上）；最终独立发布验收也已完成，但生产级提权安装、Program Files/注册表/全用户快捷方式/卸载、受信任代码签名和真实 GitHub Release/更新端到端仍未验证。五语翻译仅做结构与语义锚点检查，未请五语母语者逐句审校。
- v2.6.3 已正式发布（tag 与 Release 指向本正式发布提交）；上述未验证事项继续保留，本记录不将外部验收扩展为这些未运行路径通过。

## 八、当前结论

v2.6.4 已正式发布，最终发布提交同时位于 `main`、tag `v2.6.4` 及 GitHub Release <https://github.com/TaoJinGe/AI-Coding-Rules/releases/tag/v2.6.4>；Release 为 Latest、非草稿、非预发布，五语说明完整且不发布安装包或虚构附件。全部永久测试为组装 **34 项通过**、工作流 **15 项通过**，合计 **49 项通过**；190 个语言文件 blob、五语结构、五语文档、属性开关和永久回归测试均通过。真实 AI 隔离验收为 14/14 场景通过；本地 bare remote 与离线 GitHub 模拟器不构成真实 GitHub 服务或外部复审。

程序检查仅覆盖结构、依赖/可选默认闭包、声明的字段及 BCP 47 结构校验；不能证明用户原文真实性、语义授权或真实 AI 的行为，功能实际交付仍须核对代码、构建产物、测试和人工验收。上述真实 AI 隔离验证、剩余未验证事项及历史版本证据保留在本记录中；这些限制不因正式发布而消失。
