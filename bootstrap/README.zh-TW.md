# 規則組裝

<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <strong>繁體中文</strong> · <a href="README.es.md">Español</a> · <a href="README.ja.md">日本語</a>
</p>

本目錄隨範本分發，只在初始化驗證通過後刪除；它不是業務執行相依。僅使用 Python 3.8+ 標準庫。Agent 必須先對照可信上游提交核實組裝程式與清單。清單記錄確切的 Git 物件雜湊；組裝程式只讀取選定語言與模組的檔案。組裝程式記錄呼叫者傳入的 `--source`，但不會取得該提交，也不能證明檔案來自該提交。

- `--locale`：zh-CN、en、zh-TW、es、ja。
- `--source`：經核實的確切上游提交，不是衍生儲存庫的 HEAD。組裝程式只記錄該值；呼叫者必須核實該提交、組裝程式與清單。
- `--select`：來自 manifest.json 的確切產品／平台／能力 ID，以空格分隔。產品與平台可多選。預設值適用於選中的產品及作為相依加入的產品；排除可選預設項時使用 `--omit`。未知專案類型：省略未知 ID，使用通用策略與適用的已知能力模組，並在產品屬性中記錄「其他」。 產品類型確定後必須完整採用 manifest 預設模組及相依；簡單版、首版、MVP、小型軟體等範圍描述不是省略預設模組的授權，不明確時先詢問。
- `--omit`：明確排除可選預設項；必選策略模組與明確選擇的模組不能排除。相依方保留時不能排除其相依。 只有使用者明確排除，或存在可證實且記錄的適用性、平台限制例外時才能排除預設模組，並逐項提供 --omit-evidence。
- `--omit-evidence`：排除依據 JSON 檔案；鍵為 --omit 中的每個模組 ID，值為 {kind, basis}，使用者明確排除時另含 quote。kind 只能是 user_explicit、applicability 或 platform_limit；basis 與 quote 非空、不超過 300 字元且不得含 |、換行或控制字元。user_explicit 的 quote 必須是使用者包含明確排除措辭的原文；缺少、額外或不一致均拒絕。依據寫入規則來源標記和接入 todo。
- `--properties`：可選的狀態覆寫 JSON 物件（UTF-8，可帶或不帶 BOM）。鍵：seo、new_tab、readme、installer、updater、ui_i18n、release_notes、ci、product、areas、git_commit_auth、git_push_auth、release_auth、release_policy。狀態為 enabled、disabled、pending、not_applicable、partial；`ci` 為 local_first 或 pending；`product` 僅接受 `other`，用於在已知產品之外補充未知專案類型。`partial` 必須在 `areas` 中有對應項目；`areas` 是將屬性鍵對應到簡短非敏感區域說明的物件（例如 `{"readme":"partial","areas":{"readme":"Simplified Chinese and English only"}}`）。僅選中 `features/frontend` 時，`new_tab` 才能為 enabled 或 partial。這些屬性不授予 Git 提交、推送或發布授權。 語言基準屬性 ui_base_language、ui_fallback_language、release_notes_base_language 接受 pending 或有效語言標籤；非 pending 的介面語言需選中 features/i18n，發布說明基準需啟用 release_notes；由開發者和產品實際情況決定，不預設簡體中文或開發者工作語言。
- 授權與發布策略屬性：`git_commit_auth`、`git_push_auth`、`release_auth` 預設 `unauthorized`，接受 `unauthorized`、`one_time` 或 `{"mode":"standing","details":"..."}`。`release_policy` 預設 `manual`，接受 `manual` 或 `linked`；`linked` 必須同時具備長期正式發布授權，且本身不授予推送授權。長期授權的 details 必須非空、不超過 300 個字元，且不得包含 `|`、換行或控制字元。呼叫者必須記錄授權日期、倉庫、遠端、分支、允許的操作、條件與例外；不得寫入憑證、金鑰或含憑證 URL。組裝程式只校驗格式，無法核實授權是否存在。不得從工具權限、Git 歷史、文件預設值或本次初始化授權推斷長期授權。一次性初始化授權記錄在接入 todo；這些屬性表值只能來自使用者明確輸入。
- 停用預設能力模組時，排除該模組（必要時連同相依它的模組），並設定對應狀態；README／發布國際化關閉時，保留策略模組並將對應屬性設為 disabled。專案實際需要的額外要求應寫入經核實的專案規則／設計，而不是由組裝程式自行編造。
- 不指定輸出參數：顯示計畫與雜湊，不寫入檔案。`--output`：建立新的候選檔案（永不覆寫）。`--verify`：逐位元組比較現有候選檔案，不寫入。程式不修改專案檔案，也不刪除或推送任何內容。只有驗證通過並完成根 AGENTS.md 安全檢查後才安裝與清理。

範例（將 `VERIFIED_COMMIT` 設為經核實的確切上游 40 位提交）：

```sh
python bootstrap/assemble.py --locale zh-CN --source "$VERIFIED_COMMIT" --select products/desktop platforms/windows --output /path/to/new-candidate.md
python bootstrap/assemble.py --locale zh-CN --source "$VERIFIED_COMMIT" --select products/desktop platforms/windows --verify /path/to/new-candidate.md
```

其他語言使用相同的模組 ID 與固定順序。首次組裝只複製原文，允許確定性填充屬性表與來源標記；不由 AI 歸納、重排或重新編號。正式發布前維護者執行 `python bootstrap/test_assemble.py` 與 `python bootstrap/test_workflow.py`；舊版本條款追蹤由維護者核驗並記錄。程式只負責候選組裝與校驗，初始化提交、README 產生及安全清理由 Agent 依據根入口完成。候選版需明確授權測試；未經完整驗證不可作為正式版本。 派生專案預設只產生所選語言的 README.md，不產生其他語言檔案或語言導覽；`readme` 屬性預設停用，只有使用者明確要求多語言 README 時才依指定語言產生。 執行永久測試需要包含 v2.5 基線提交與 v2.6.1 tag 的完整 Git 歷史，淺克隆無法滿足。
