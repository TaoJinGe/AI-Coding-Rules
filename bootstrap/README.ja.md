# ルールの組み立て

<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.es.md">Español</a> · <strong>日本語</strong>
</p>

このディレクトリはテンプレートとともに配布され、初期化の検証後だけ削除されます。業務実行時の依存ではありません。Python 3.8+ の標準ライブラリのみを使用します。Agent は信頼できる上流の正確なコミットに対して、組立プログラムとマニフェストを先に検証しなければなりません。マニフェストは正確な Git ブロブハッシュを記録し、組立プログラムは選択した言語とモジュールのファイルだけを読み込みます。組立プログラムは呼び出し元が渡した `--source` を記録しますが、そのコミットを取得せず、ファイルがそのコミット由来であることも証明しません。

- `--locale`: zh-CN、en、zh-TW、es、ja。
- `--source`: 検証済みの正確な上流コミット。派生リポジトリの HEAD ではありません。組立プログラムはこの値だけを記録します。呼び出し元がコミット、組立プログラム、マニフェストを検証します。
- `--select`: manifest.json の正確な製品／プラットフォーム／能力 ID を空白区切りで指定。複数製品・プラットフォーム可。製品種別は既知の実際の開発ニーズと一致しなければならず、製品確定後は manifest の既定モジュールと依存を完全に採用する。簡易版、初版、MVP、小型ソフトなどの範囲表現は省略承認ではない。能力・プラットフォームモジュールは製品なしで選択できない（依存が製品を自動追加する場合を除く）。利用者が初期化だけを要求し製品未確定の場合に限り、空のモジュール集合で汎用初期化を完了し、後から1.3節に従って専門モジュールを復元する。 選択モジュールの導入は機能完成ではない。後続開発では、インストール済み RULES の1.4節に従い、適用される既定機能を設計、コード、ビルド設定、テスト、受入に反映する。
- `--omit`: 選択製品の任意既定クロージャに属するモジュールだけを除外できる。必須、明示選択、未除外モジュールが依存するモジュールは除外できない。利用者の明示的除外と直接確認がある場合だけ除外でき、適用性やプラットフォーム制限の AI 判断自体は承認ではない。各除外に --omit-evidence が必要。
- `--omit-evidence`: 除外確認申告 JSON。各 --omit モジュールは {kind, basis, quote, confirmed} に対応：kind は user_explicit のみ、basis は 12-300 文字の除外説明、quote は 4-1000 文字の利用者原文抜粋、confirmed は true が必要。プログラムは構造、選択製品の任意既定クロージャ、フィールドの有無だけを検証し、原文の真正性や意味的承認は証明できず、回避不能な証明でもない。AI は実際の利用者メッセージに基づき、曖昧・反語的・未決定・条件付き回答は明示確認を求め、捏造してはならない。人手の再審査が記録を確認する。
- `--properties`: 任意の状態上書き JSON オブジェクト（UTF-8、BOM の有無を問わない）。キー：auto_local_ci、auto_version_push、seo、new_tab、readme、installer、updater、ui_i18n、release_notes、ci、product、areas、git_commit_auth、git_push_auth、release_auth、release_policy。状態は enabled、disabled、pending、not_applicable、partial。`ci` は local_first または pending。`product` は既知製品に加えて未知のプロジェクト種別を追加する場合のみ `other` を受け付けます。`partial` は `areas` に対応する項目が必要です。`areas` は属性キーを短い非機密の領域説明へ対応付けるオブジェクトです（例：`{"readme":"partial","areas":{"readme":"Simplified Chinese and English only"}}`）。`new_tab` は `features/frontend` を選択した場合のみ enabled または partial にできます。これらの属性は Git の commit、push、リリース承認を付与しません。 言語属性 ui_base_language、ui_fallback_language、release_notes_base_language は pending または BCP 47 構造検証を通る言語タグを受け付ける（ABNF の整形式性に加え、重複 variant と重複拡張 singleton を拒否。IANA レジストリや実際の適用性は確認せず、全体の長さ上限なし）。pending でない UI 言語には features/i18n が必要で、リリースノート基準には release_notes の有効化が必要。開発者と製品の実情で決め、簡体中文や作業言語を既定値にしない。 readme=disabled の既定単一言語初期化では、未要求・未変更のテンプレート README を削除し、実際の作業ツリー、インデックス、コミットツリー、リモートツリーで確認する。features/updater その他のモジュール除外でこの整理を省略しない。
- 正式バージョンタスクの前に docs/RULES.md の属性表を読み、現在の表値を実行の根拠とします。利用者が表を直接編集した場合、次のタスクは必ず再読して従います。2つのスイッチ `auto_local_ci`、`auto_version_push` は既定で `enabled` で、個別に `disabled` にできます。再組立や更新時は現在の表値を属性 JSON に戻し、既存の明示制限を保持します。`auto_local_ci=disabled` ではローカル CI を自動実行せず、同一最終コミットの合格証拠だけを認めます。`auto_version_push=disabled` ではバージョンを自動 push せず、タグ作成・push や公開も行わず、`release_policy=linked` より優先します。CI 失敗時は push、タグ付け、公開を禁止し、通常の開発ではリリースを起動しません。スイッチは承認済み正式バージョンタスクの実行手順だけを制御し、継続的な権限を与えません。
- 承認とリリース方針の属性：`git_commit_auth`、`git_push_auth`、`release_auth` の既定は `unauthorized` で、`unauthorized`、`one_time`、`{"mode":"standing","details":"..."}` を受け付けます。`release_policy` の既定は `manual` で、`manual` または `linked` を受け付けます。`linked` には継続的な正式リリース承認が必要で、それ自体は push 承認を付与しません。継続承認の details は空でないこと、最大 300 文字、`|`・改行・制御文字を含まないことが必要です。呼び出し元は承認日、リポジトリ、リモート、ブランチ、許可される操作、条件、例外を記録しなければなりません。資格情報、秘密、資格情報を含む URL を決して含めてはなりません。組立プログラムは形式だけを検証し、承認の実在を検証できません。ツール権限、Git 履歴、文書上の既定値、今回の初期化承認から継続承認を推測しないでください。一回限りの初期化承認は導入 todo に記録し、これらの属性表の値はユーザーの明示入力だけから設定します。
- 既定の能力モジュールを無効にするには、そのモジュール（必要なら依存モジュールも）を除外し、対応する状態を設定します。README／リリースの多言語化を無効にする場合は、ポリシーモジュールを残して対応する属性を disabled にします。プロジェクトに実際に必要な追加要件は、検証済みのプロジェクトルール／設計に記録し、組立プログラムが作り出してはなりません。
- 出力オプションなし：計画とハッシュを表示し、ファイルを書きません。`--output`：新しい候補ファイルを作成します（上書きしません）。`--verify`：既存の候補をバイト単位で比較し、書き込みません。プログラムはプロジェクトファイルを変更せず、削除や push も行いません。検証とルート AGENTS.md の安全確認の後だけ、導入と整理を行います。

例（`VERIFIED_COMMIT` を検証済みの正確な 40 文字の上流コミットに設定）：

```sh
python bootstrap/assemble.py --locale zh-CN --source "$VERIFIED_COMMIT" --select products/desktop platforms/windows --output /path/to/new-candidate.md
python bootstrap/assemble.py --locale zh-CN --source "$VERIFIED_COMMIT" --select products/desktop platforms/windows --verify /path/to/new-candidate.md
```

他の言語も同じモジュール ID と固定順を使います。初回の組立は原文をコピーするだけで、属性表と由来を決定的に埋めることを許可します。AI による要約、並べ替え、再採番は禁止です。正式リリース前に保守者が `python bootstrap/test_assemble.py` と `python bootstrap/test_workflow.py` を実行します。旧版の条項追跡は保守者が検証して記録します。プログラムは候補の組立と検証だけを担当し、初期化の commit、README 生成、安全な整理は Agent がルート入口に従って行います。候補版は明示的な承認を得たテストが必要で、完全な検証なしに正式版として扱えません。 派生プロジェクトは既定で選択言語の README.md のみを生成し、他の言語ファイルや言語ナビゲーションを作りません。`readme` 属性の既定は無効で、追加の README 言語は利用者が明示的に要求した場合だけ生成します。 永久テストの実行には v2.5 基準コミットと v2.6.1 タグを含む完全なGit履歴が必要で、浅いクローンでは不十分です。
