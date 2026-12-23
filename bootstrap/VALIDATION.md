# AI Coding Rules 验证与发布记录

## 当前状态

- v2.5 基线：`4b056849be900cc173a9557720b3114931385bfb`（v2.5 的 main 和 tag）。
- v2.6 正式发布：提交 `951860c2ae7d0e971ac2cf3c004ed3ef8abb4bc9`，tag `v2.6`，GitHub Release：<https://github.com/TaoJinGe/AI-Coding-Rules/releases/tag/v2.6>。
- 当前修复分支：`fix/v2.6.1-language-audit`，起点为 `951860c2ae7d0e971ac2cf3c004ed3ef8abb4bc9`。
- 当前版本标记：`AI Coding Rules v2.6.1-candidate`、manifest `v2.6.1-candidate`、`release: pending`。
- 当前状态：**候选修复分支**。已完成本轮本地修复，并获准推送至 GitHub 供外部独立审查；未合并 `main`，未创建 `v2.6.1` tag 或 Release，也未正式发布。
- 本记录使用简体中文，保留 v2.6 的正式发布、真实 AI 初始化验证和历史审查证据，并补充 v2.6.1 修复与当前测试证据。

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

## 三、真实 AI 首次初始化验证（v2.6，已执行）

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
- **v2.6.1 阶段没有重新执行真实 AI 初始化验证。** 下节 v2.6.1 的语言测试是确定性模拟测试，不能被当作真实 AI 行为验证；如需新的真实 AI 验证，需要另行授权并创建新的隔离测试仓库。

## 四、自动化测试和模拟验证

### v2.6 正式发布时

- `python -B bootstrap/test_assemble.py`：24 项通过。
- `python -B bootstrap/test_workflow.py`：3 项通过，覆盖八种一次性初始化场景和两种升级场景。
- 独立验证工作区中的 `run_validation.py`：8/8 初始化场景通过。
- 独立验证工作区中的 `run_upgrade_validation.py`：2/2 升级场景通过；合成 v2.7 fixture 同时通过 24 项组装器测试。
- 独立验证工作区中的 `audit_final.py`：结构检查全部为 true。
- 所有初始化、升级和恢复流程只在一次性临时项目及本地 bare remote 中运行；没有修改 GitHub 上的正式仓库。

### v2.6.1 当前候选

- `python -B bootstrap/test_assemble.py`：**28 项通过**。覆盖五语产品/平台标签、分隔符和说明性范围、机器标识与来源字段稳定、五语 CLI 帮助与错误、机器可读 JSON 报告跨语言稳定、后续新增专项的同来源确定性组装，以及候选版版本标记。
- `python -B bootstrap/test_workflow.py`：**8 项通过**。初始化方法覆盖八种场景，并对无自定义的标准场景断言精确文件/目录集合，包括模板专用 `.gitattributes` 的清理；升级方法覆盖 v2.5 → v2.6.1 候选和模块化基线 → 合成 v2.7；文档方法检查五语根 README、bootstrap README、精简根 AGENTS、五份完整初始化指南和本记录；新增同版本专项扩展方法，以及正式发布元数据一致性方法。
- 初始化测试使用五种工作语言（zh-CN、en、zh-TW、es、ja），逐项核对工作语言、README 正文与完整导航目标、精选/保留 README、todo 字段及重跑值、代码地图和功能地图、规则表与已安装入口、About 相关状态、清理范围和远程内容；期望文本、导航、todo、地图采用独立维护的期望常量/导航表，不直接从生成常量推导。
- `test_same_version_module_extension` 覆盖：已有产品/平台、排除项、属性、授权、自定义规则、新增依赖模块、五语、重复执行幂等、错误来源提交、错误版本、源模块哈希不一致、获取失败和授权缺失；失败时断言项目文件保持不变。
- 独立验证工作区中的 `run_validation.py`：**8/8 场景通过**。
- 独立验证工作区中的 `run_upgrade_validation.py`：**2/2 场景通过**；合成 v2.7 fixture 通过 **28 项**组装器测试。
- 独立验证工作区中的 `audit_final.py`：结构检查全部为 true，190 个语言 blob 哈希与来源一致。
- 以上命令已在候选修复代码提交上运行，并在提交本记录后再次复跑。
- 初始化、升级、恢复和远程验证均为本地确定性模拟；`test_workflow` 使用临时项目、本地 bare remote 和固定测试夹具，不调用真实 AI，也不访问 GitHub 写入接口。真实 AI 行为证据仅来自第三节的 v2.6 验证。

## 五、v2.6.1 语言与维护文档修复

- `bootstrap/README.md` 与四份新增的 `bootstrap/README.en.md`、`README.zh-TW.md`、`README.es.md`、`README.ja.md`：补齐五语组装使用说明、语言导航、机器选项、属性键、授权边界、验证和候选限制；根 README 的五语 bootstrap 链接分别指向对应语言版本。
- 根 `AGENTS.md`：改为精简五语选择入口，五个语言区段各自链接到对应完整初始化指南，保留初始化触发、语言选择、只读边界和不重复读取其他语言指南的约束；不再重复完整指南步骤。
- 新增五份 `bootstrap/INITIALIZATION*.md`：从原完整初始化指南拆分，保留八步初始化、规则来源、授权边界、恢复、验证和远程核验；各语言使用自己的 bootstrap README 链接，补齐缺失模板原件的可信基线恢复条款和用户修改保护。
- `bootstrap/manifest.json`：描述改为简体中文；为五种语言增加产品/平台展示标签、本地化列表分隔符、产品/平台说明性范围、CLI 帮助与错误消息；机器模块 ID、JSON 键、来源和授权字段保持不变。
- `bootstrap/assemble.py`：产品类型和平台值按所选语言显示；帮助和验证错误按所选语言输出；增加五语手动 CLI 解析与输出编码保护，保证本地化文本在管道和 Windows 环境下可读；JSON 报告键、值和排序保持不变。
- `bootstrap/test_assemble.py` 与 `bootstrap/test_workflow.py`：补齐五语产品/平台、CLI 本地化、机器输出稳定、README/todo/地图内容、语言检测、导航与链接、模板清理、真实多语言场景和仓库文档一致性测试；测试明确区分确定性模拟与真实 AI 验证。
- 根五语 README 的版本徽章和介绍更新为 v2.6.1 候选说明；语言规则/入口、根入口和 manifest 的版本标记同步为 `v2.6.1-candidate` / `release: pending`；190 个语言文件的 manifest blob 哈希已重算。
- 本轮复用既有模块选择、默认依赖、授权、发布策略、升级、来源记录和确定性组装机制；未引入新运行依赖或离线模块库。

### 独立发布前审查意见修复（本轮）

- **P1-1（同版本专项扩展闭环）**：五语 `RULES.md` 第0.1节明确同版本专项补齐的授权入口，第1.3节新增同版本专项补齐流程：复用现有官方基线重建、确定性组装和三方合并；按当前来源记录与授权范围重建基线，增加授权模块并核对默认值、依赖和引用；保留旧模块、排除项、未变更属性、授权设置和自定义内容且不重复；合并冲突须同时保留新官方模块内容和本地自定义，不得只取一侧；新增模块涉及的状态属性须由本次授权明确指定并只更新这些属性；只更新组装后的规则文件及来源记录；来源、版本、语言、清单或全部选中模块哈希不一致，或获取/验证失败时停止且不改变现有文件；上游工具/模块只放临时位置并在完成或失败后清理。新增 `test_same_version_module_extension`，覆盖五语成功路径、已有产品/排除项/属性/授权/自定义规则、`features/seo` 依赖、属性状态更新、重复执行幂等、来源不匹配、版本不匹配、模块哈希不匹配、获取失败和授权缺失。
- **P1-2（确定性测试与真实 AI 边界）**：上述测试是对已定义流程、组装器和三方合并的确定性模拟，不是真实 AI 行为验证；v2.6.1 仍未执行真实 AI 验证，留待下一阶段单独授权。本记录不再把规则锚点表述为行为验证。
- **P2-1（授权与上游访问门禁）**：第0.1节明确同版本专项补齐授权须注明上游仓库、当前版本/精确提交、允许模块、条件和有效期，并记录于相关todo；第1.3节明确该显式授权是允许的上游访问路径，仅用于所列模块，不是版本检查/升级或后续自动联网授权，也不得从初始化、提交、推送、发布或工具权限推断。外部审计的旧规则行缺失计数较上一轮每语各增加 1，均由第1.3节第一句按 P2-1 有意识扩写引起；未删除旧条款。
- **P2-2（模板与标准目录）**：模板删除 `docs/code-map/.gitkeep`、`docs/flow-map/.gitkeep`、`docs/todo/.gitkeep`、`docs/todo/completed/.gitkeep`，仅保留 `docs/design/product/.gitkeep` 和 `docs/design/technical/.gitkeep`；五语规则/指南明确标准初始化不保留 `languages/`、`bootstrap/`、其他模板占位、本地专项规则库或组装工具，标准接入任务使用 `001-initialization.md`。测试对无自定义标准场景断言精确文件/目录集合。根模板专用 `.gitattributes` 同样纳入清理：仅在未修改时删除，用户修改时保留，标准初始化目录结构不变。
- **P2-3（来源/版本核验）**：新增确定性来源核验测试，检查来源 Git HEAD、干净工作区、manifest 版本、语言/release 标记及目标语言全部模块哈希；覆盖错误提交、错误版本、源模块哈希不一致、获取失败和授权缺失。组装器本身仍不 fetch/prove 远端；真实网络获取和真实 AI 行为留待下一阶段授权验证。
- **P2-4（独立期望与自洽测试）**：README 正文/导航、todo、地图的验证改用独立维护的期望常量/导航表，不再从生成常量直接推导；新增测试使用独立期望模块闭包与文件集，不以被测输出作为唯一期望。语言检查仍为启发式语义辅助，不等同人工翻译审校。
- **P3-1（正式发布元数据）**：新增 `test_formal_release_metadata_consistency`，检查五语 README 徽章/介绍、RULES/AGENTS/release 标记、根 AGENTS、manifest 版本和验证记录状态一致；当前仍保留 `v2.6.1-candidate` / `release: pending`，未执行正式标记切换。

## 六、模板分发范围与模板文件必要性评估

- 本记录继续保留在 `bootstrap/VALIDATION.md`，原因如下：
  - 初始化清理会删除未修改的 `bootstrap/` 分发文件，派生项目不会继承本记录，不会污染用户项目。
  - 证据与提交、tag 和历史保持在同一 Git 对象链中；移出模板树会另外建立文档仓库/分支，增加架构和追踪成本，当前不应引入。
  - 维护记录可供发布审查和历史回溯使用，且在 GitHub 上随模板可见。
- 新增的九份 bootstrap 文档和公共指南只用于模板初始化前的语言选择与使用说明；初始化完成后均随 `bootstrap/` 清理，不进入派生项目。测试验证未修改模板文件不会残留。
- 本轮模板已删除 `docs/code-map/`、`docs/flow-map/`、`docs/todo/`、`docs/todo/completed/` 的 `.gitkeep`，只保留 `docs/design/product/.gitkeep` 和 `docs/design/technical/.gitkeep`。规则、指南和确定性测试要求标准初始化仅保留这两个设计占位，并用真实文件建立地图和归档 todo；不保留 `languages/`、`bootstrap/`、其他模板占位、本地专项规则库或组装工具。真实 AI v2.6 验证曾移除全部占位，这是历史非阻塞偏差，不代表当前模板要求，需在后续真实 AI 验证中复核。
- 根 `.gitattributes` 只用于模板仓库的 GitHub Linguist 语言统计（`bootstrap/*.py linguist-detectable=false`），不属于派生项目开发配置；初始化只在未修改时清理它，用户修改的版本保留，避免影响后续 Python 项目语言统计。
- 未引入新的测试框架、运行依赖、服务或文档仓库。

## 七、剩余限制与待授权事项

- v2.6.1 候选已完成本轮本地修复并获准推送至远程供外部独立审查；未合并 `main`，未创建 tag 或 Release；已根据独立发布前审查意见完成最小修复，等待外部独立审查和 owner 发布授权。
- v2.6.1 没有重新运行真实 AI 首次初始化；当前语言、目录和机制测试是确定性模拟。真实 AI 验证结果仅针对 v2.6；本轮新增的同版本专项获取、来源核验、获取失败保护、设计目录保留和精确目录结构尚未由真实 AI 复核，留待下一阶段单独授权。
- v2.6.1 未在 GitHub 远程执行写入、分支保护、Actions、About 或权限行为验证；v2.6 发布前只读检查和真实 AI 验证不能替代新分支的远程验证。
- 组装器记录 `--source` 时不抓取或证明任意远端提交；同版本专项补齐的来源提交、版本、语言、清单和模块哈希核验由 AI 按规则执行，测试用本地 Git checkout 进行确定性模拟，真实网络获取与真实 AI 行为留待下一阶段。
- 真实桌面安装器、Windows 向导顺序、自动更新、五语 UI 和签名 Release 资产不属于本规则模板发布，未执行；本模板 Release 无安装包资产。
- 合成 v2.7 升级 fixture 不是真实上游发布；真实项目遇到来源边界合并冲突时仍须报告并确认。
- 仍可改进但本轮未扩展的项目：provenance 中的 manifest/assembler 摘要、明确的 v2.5 → v2.6 属性联动说明。它们不阻塞当前候选修复。

## 八、当前结论

v2.6 已正式发布，真实 AI 首次初始化验证已执行并通过；v2.6.1 已根据独立发布前审查意见完成最小修复，五语规则/指南、精确标准目录、同版本专项补齐流程和确定性回归测试已更新。真实 AI 隔离验证仍待下一阶段单独授权；当前分支保持为本地候选，等待再次独立审查和发布授权。
