<h1 align="center">AI Coding Rules</h1>

<p align="center">
  <strong>简体中文</strong> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.es.md">Español</a> · <a href="README.ja.md">日本語</a>
</p>

<p align="center"><strong>让AI少走弯路，让开发不再失控</strong></p>

<p align="center">
  <a href="https://github.com/TaoJinGe/AI-Coding-Rules/releases"><code>v2.6.3 candidate · v2.6.2 stable</code></a> &nbsp;
  <a href="LICENSE"><code>MIT License</code></a> &nbsp;
  <code>AI Coding</code> &nbsp;
  <code>Vibe Coding</code> &nbsp;
  <code>GitHub Template</code>
</p>

---

v2.6.3 候选版保留 v2.6.2 的规则、授权与组装机制，并按三轮独立审计修复模块选择、后续专项覆盖、README 清理与版式、语言标签和基准语言问题；明确规则安装不等于功能交付：默认安装器、卸载、软件内更新、国际化及其他适用模块必须落实到实际设计、代码、构建配置、测试与验收，分阶段未完成项如实记录。程序仅校验模块结构、可选默认闭包、排除依据字段及通过 BCP 47 结构校验的语言标签（良构 ABNF，并拒绝重复 variant 与重复扩展 singleton；不查 IANA 注册表或实际适用性），不能证明用户原文真实性或语义授权；歧义须由 AI 取得用户明确确认并保留人工审计记录。默认单语初始化必须删除未请求的模板 README，并核对实际工作树、暂存区、提交树及远程树。另完善 Windows 安装向导、安装位置识别及软件内更新规范。候选版不是正式发布。

## 立即开始

这是一个免费的通用AI开发模板，模板本身无需安装；初始化组装工具使用 Python 3.8+ 标准库，无法运行时报告阻塞。你可以直接用它创建自己的项目。

1. 在本仓库的 GitHub 页面点击 **Use this template → Create a new repository**（使用此模板创建新仓库）。
2. 填写你自己的项目名称，选择公开或私有，创建独立仓库，而不是 Fork。
3. 通过新仓库的 **Code** 按钮获取克隆地址，克隆到电脑，用 AI 编程工具打开项目。
4. 向拥有项目读写权限的 AI Agent 直接提出首次开发需求（注明目标和平台），或明确要求初始化：

```text
读取 AGENTS.md，使用简体中文初始化本项目。
```

AI 按固定清单选择模块并逐字组装、验证，清理未修改的无用模板原件，生成真实索引和所选语言的 README.md（额外语言仅在明确要求时生成），设置适用的GitHub简介，归档、提交、推送并核验。仅初始化则停止；已明确开发则闭环后继续原任务。首次实际开发或明确初始化只授权本次限定操作，用户和工具限制优先，不授权后续提交、推送、发布或部署。GitHub本身不会执行初始化，不自动读取AGENTS.md的工具需明确要求读取。

默认只生成所选语言的 README.md，不添加其他语言文件或无用语言导航；只有用户明确要求多语言 README 时才生成指定语言文件与导航。保留自定义内容，只写真实事实；About 单字段采用对外语言或简洁双语。

## 已初始化项目如何升级

规则升级与首次初始化完全独立，不会重建项目。默认不自动联网或升级。用户可在 [Releases](https://github.com/TaoJinGe/AI-Coding-Rules/releases) 查看正式版本、更新日志，或订阅发布通知。

```text
检查 AI Coding Rules 的最新正式版本（https://github.com/TaoJinGe/AI-Coding-Rules/releases），如有新版，读取新版对应语言规则的升级流程，安全合并至本项目 AGENTS.md 与 docs/RULES.md，保留全部项目属性和自定义要求，不重新初始化、不修改其他文件、不自动提交推送；冲突先报告。
```

已有旧版项目也可使用上述指令。仅检查时不修改文件；升级前核对旧版可信基线和新版正式标签对应提交，遇到冲突先报告。新用户仍按上方初始化方式使用，无需安装 Skill 或额外工具。

## 为什么使用它？

- 通过索引导航减少无意义源码读取和上下文消耗。
- 修改前追踪功能依赖，保护既有功能。
- 跨会话、跨 Agent 保存设计思想与开发进度。
- 确定性检查交给程序，异常交给 AI 判断。

## 核心工作原理

- **Rules** (`RULES.md`) — AI必须遵守什么？
- **code-map** — 代码在哪里，负责什么？
- **flow-map** — 修改会影响哪些功能及依赖？
- **design/product** — 做什么，为什么做？
- **design/technical** — 如何实现，为什么这样实现？
- **todo** — 还要做什么，哪些已验证？
- **自动化检查** — 机械规则及引用是否一致？

读规则 → 查相关索引与设计 → 分析影响 → 建立todo → 开发测试 → 同步索引设计 → 必要检查 → 归档。

## 初始化后的项目目录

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

两类地图都从 `INDEX.md` 开始，AI根据真实目录和功能逐级创建子索引；每份最多300行，可以不断拆分，无需一次读取全部索引。

languages/ 保存五语通用及产品、平台、能力模块；bootstrap/ 保存固定清单与组装验证工具。只读取选定语言和适用模块，原文拼接，校验后清理确认未修改的无用模板原件及空目录。最终只保留根AGENTS.md和docs/RULES.md两份规则。地图、todo、设计按真实需求生成。规则升级仍只修改两份规则，不重新初始化。

需要页面原型时按需创建 `docs/design/prototypes/`；一次性临时文件使用工具临时位置或 `.tmp/`，完成后安全清理。正式源码与设计参考分离，根目录仅保留必要文件。新任务、上下文压缩或任务恢复时复核规则，连续执行不机械重读全文。

## 兼容性与使用边界

不绑定项目技术栈，混合项目可多选，未知类型用通用规则。组装工具使用Python 3.8+标准库，非项目运行依赖；无法验证时报告阻塞。规则不能保证AI绝对遵守、Token必降或无Bug。

[简体中文核心规则](languages/zh-CN/RULES.md) · [专项清单及组装说明](bootstrap/README.md)

## 许可证

[MIT](LICENSE)
