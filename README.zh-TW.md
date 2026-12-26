<h1 align="center">AI Coding Rules</h1>

<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <strong>繁體中文</strong> · <a href="README.es.md">Español</a> · <a href="README.ja.md">日本語</a>
</p>

<p align="center"><strong>讓AI少走彎路，讓開發不再失控</strong></p>

<p align="center">
  <a href="https://github.com/TaoJinGe/AI-Coding-Rules/releases"><code>v2.6.3 candidate · v2.6.2 stable</code></a> &nbsp;
  <a href="LICENSE"><code>MIT License</code></a> &nbsp;
  <code>AI Coding</code> &nbsp;
  <code>Vibe Coding</code> &nbsp;
  <code>GitHub Template</code>
</p>

---

v2.6.3 候選版保留 v2.6.2 的規則、授權與組裝機制，並依三輪獨立審計修復模組選擇、後續專項涵蓋、README 清理與版式、語言標籤和基準語言問題；明確規則安裝不等於功能交付：預設安裝器、解除安裝、軟體內更新、國際化及其他適用模組必須落實到實際設計、程式碼、建置設定、測試與驗收，分階段未完成項如實記錄。程式僅校驗模組結構、可選預設閉包、排除依據欄位及通過 BCP 47 結構校驗的語言標籤（良構 ABNF，並拒絕重複 variant 與重複擴展 singleton；不查 IANA 註冊表或實際適用性），不能證明使用者原文真實性或語義授權；歧義須由 AI 取得使用者明確確認並保留人工審計記錄。預設單語初始化必須刪除未請求的範本 README，並核對實際工作樹、暫存區、提交樹及遠端樹。另完善 Windows 安裝精靈、安裝位置識別及軟體內更新規範。候選版不是正式發布。

## 立即開始

這是免費的 GitHub 範本儲存庫，範本本身無須安裝；初始化組裝工具使用 Python 3.8+ 標準庫，無法執行時回報阻礙。直接用它建立自己的專案，取得精準定位、設計知識管理與開發驗證流程。

1. 在本儲存庫 GitHub 頁面點選 **Use this template → Create a new repository**（使用範本建立新儲存庫）。
2. 填入自己的專案名稱，選擇公開或私有，建立獨立儲存庫，而非 Fork。
3. 從新儲存庫的 **Code** 按鈕取得複製網址，clone 至電腦，以 AI 程式開發工具開啟。
4. 向具有專案讀寫權限的AI Agent提出首次開發需求（含目標及平台），或明確要求初始化：

```text
讀取 AGENTS.md，使用繁體中文初始化本專案。
```

AI依固定清單選擇模組並逐字組裝、驗證，清理未修改的無用原件，建立真實索引、所選語言的 README.md（僅在明確要求時產生額外語言）、設定適用GitHub簡介、歸檔、提交推送及核驗。僅初始化則停止，已明確開發則繼續原授權任務。首次實際開發或明確初始化僅授權本次限定操作，使用者及工具限制優先，不授權後續提交、推送、發布、部署。GitHub不執行初始化；未自動讀取AGENTS.md需明確指示。

預設只產生所選語言的 README.md，不加入其他語言檔案或無用語言導覽；只有使用者明確要求多語言 README 時才產生指定語言檔案與導覽。保留自訂內容，只寫確認事實；About 單欄位使用對外語言或簡潔雙語。

## 已初始化專案如何升級

規則升級與首次初始化獨立，不會重建專案。預設不自動連網或升級。可至 [Releases](https://github.com/TaoJinGe/AI-Coding-Rules/releases) 查看正式版本、更新紀錄或訂閱發布通知。

```text
檢查 AI Coding Rules 最新正式版本（https://github.com/TaoJinGe/AI-Coding-Rules/releases），如有新版，讀取對應語言的升級流程，安全合併至本專案 AGENTS.md 與 docs/RULES.md，保留全部屬性和自訂要求；不重新初始化、不改其他檔案、不自動提交推送，衝突先回報。
```

既有舊版專案也可使用上述指令。僅檢查不修改檔案；升級前核實可信舊基準和新版正式標籤對應提交，衝突先回報。新使用者仍按上方初始化，無須安裝Skill或額外工具。

## 為何使用？

- 以索引導覽減少無必要的原始碼讀取與上下文消耗。
- 修改前追蹤功能相依，保護既有功能。
- 跨工作階段、跨 Agent 保存設計思想與開發進度。
- 確定性檢查交給程式，異常交給 AI 判斷。

## 核心工作原理

- **Rules** (`RULES.md`) — AI必須遵守什麼？
- **code-map** — 程式碼在哪裡、負責什麼？
- **flow-map** — 修改影響哪些功能及相依？
- **design/product** — 做什麼、為何做？
- **design/technical** — 如何實作、為何如此實作？
- **todo** — 還要做什麼、哪些已驗證？
- **自動化檢查** — 機械規則及引用是否一致？

讀規則 → 查相關索引及設計 → 分析影響 → 建立todo → 開發測試 → 同步索引設計 → 必要檢查 → 歸檔。

## 初始化後的專案結構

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

兩類地圖都從 `INDEX.md` 開始，AI依真實目錄及功能逐級建立子索引；每份最多300行，可持續拆分，無須一次讀取全部索引。

languages/保存五語核心及產品、平台、能力模組；bootstrap/保存固定清單及組裝驗證工具。只讀選定語言及適用模組，原文拼接，校驗後清理未修改無用原件及空目錄。只保留根AGENTS.md與docs/RULES.md兩份規則。地圖、todo、設計依需求；更新仍只改兩份規則，不重新初始化。

頁面原型按需建立 `docs/design/prototypes/`；一次性檔案使用工具暫存位置或 `.tmp/` 並安全清理。正式程式碼與參考設計分離，根目錄只保留必要檔案。新任務、上下文壓縮或恢復時複核規則，連續執行不機械重讀全文。

## 相容性與使用界線

不綁定技術堆疊，混合可複選，未知類型使用通用規則。組裝採Python 3.8+標準函式庫，非專案執行依賴；無法驗證須回報。不保證完全遵守、Token必降或無Bug。

[繁體中文核心規則](languages/zh-TW/RULES.md) · [專項選擇及組裝](bootstrap/README.zh-TW.md)

## 授權條款

[MIT](LICENSE)
