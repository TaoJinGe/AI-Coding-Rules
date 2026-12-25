# ルールの組み立て

<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.es.md">Español</a> · <strong>日本語</strong>
</p>

このディレクトリはテンプレートとともに配布され、初期化の検証後だけ削除されます。業務実行時の依存ではありません。Python 3.8+ の標準ライブラリのみを使用します。Agent は信頼できる上流の正確なコミットに対して、組立プログラムとマニフェストを先に検証しなければなりません。マニフェストは正確な Git ブロブハッシュを記録し、組立プログラムは選択した言語とモジュールのファイルだけを読み込みます。組立プログラムは呼び出し元が渡した `--source` を記録しますが、そのコミットを取得せず、ファイルがそのコミット由来であることも証明しません。

- `--locale`: zh-CN、en、zh-TW、es、ja。
- `--source`: 検証済みの正確な上流コミット。派生リポジトリの HEAD ではありません。組立プログラムはこの値だけを記録します。呼び出し元がコミット、組立プログラム、マニフェストを検証します。
- `--select`: manifest.json の正確な製品／プラットフォーム／能力 ID を空白区切りで指定します。製品とプラットフォームは複数選択できます。既定値は選択した製品と依存関係で追加された製品に適用されます。任意の既定値を明示的に除外するには `--omit` を使います。未知のプロジェクト種別：未知 ID を省略し、共通ポリシーと該当する既知の能力モジュールを使い、製品属性を「その他」と記録します。 製品種別が決まったら manifest の既定モジュールと依存を完全に採用し、簡易版、初版、MVP、小型ソフトなどの範囲表現を既定省略の承認にしない。不明なら確認する。
- `--omit`: 任意の既定値を明示的に除外します。必須ポリシーモジュールと明示的に選択したモジュールは除外できません。依存先が選択されている間、その依存元は除外できません。 既定モジュールの除外は、利用者の明示的除外または確認可能かつ記録した適用性・プラットフォーム制限の例外だけに限り、除外モジュールごとに --omit-evidence を提供する。
- `--omit-evidence`: 除外根拠 JSON ファイル。キーは --omit の各除外モジュール ID、値は {kind, basis}、利用者の明示的除外では quote も含む。kind は user_explicit、applicability、platform_limit のいずれか。basis と quote は非空で 300 文字以下、|、改行、制御文字を含まない。user_explicit の quote は明確な除外表現を含む利用者原文とする。欠落、余分、不一致の根拠は拒否する。根拠は出所記録と導入 todo に記録する。
- `--properties`: 任意の状態上書き JSON オブジェクト（UTF-8、BOM の有無を問わない）。キー：seo、new_tab、readme、installer、updater、ui_i18n、release_notes、ci、product、areas、git_commit_auth、git_push_auth、release_auth、release_policy。状態は enabled、disabled、pending、not_applicable、partial。`ci` は local_first または pending。`product` は既知製品に加えて未知のプロジェクト種別を追加する場合のみ `other` を受け付けます。`partial` は `areas` に対応する項目が必要です。`areas` は属性キーを短い非機密の領域説明へ対応付けるオブジェクトです（例：`{"readme":"partial","areas":{"readme":"Simplified Chinese and English only"}}`）。`new_tab` は `features/frontend` を選択した場合のみ enabled または partial にできます。これらの属性は Git の commit、push、リリース承認を付与しません。 言語属性 ui_base_language、ui_fallback_language、release_notes_base_language は pending または有効な言語タグを受け付ける。pending でない UI 言語には features/i18n が必要で、リリースノート基準には release_notes の有効化が必要。開発者と製品の実情で決め、簡体中文や作業言語を既定値にしない。
- 承認とリリース方針の属性：`git_commit_auth`、`git_push_auth`、`release_auth` の既定は `unauthorized` で、`unauthorized`、`one_time`、`{"mode":"standing","details":"..."}` を受け付けます。`release_policy` の既定は `manual` で、`manual` または `linked` を受け付けます。`linked` には継続的な正式リリース承認が必要で、それ自体は push 承認を付与しません。継続承認の details は空でないこと、最大 300 文字、`|`・改行・制御文字を含まないことが必要です。呼び出し元は承認日、リポジトリ、リモート、ブランチ、許可される操作、条件、例外を記録しなければなりません。資格情報、秘密、資格情報を含む URL を決して含めてはなりません。組立プログラムは形式だけを検証し、承認の実在を検証できません。ツール権限、Git 履歴、文書上の既定値、今回の初期化承認から継続承認を推測しないでください。一回限りの初期化承認は導入 todo に記録し、これらの属性表の値はユーザーの明示入力だけから設定します。
- 既定の能力モジュールを無効にするには、そのモジュール（必要なら依存モジュールも）を除外し、対応する状態を設定します。README／リリースの多言語化を無効にする場合は、ポリシーモジュールを残して対応する属性を disabled にします。プロジェクトに実際に必要な追加要件は、検証済みのプロジェクトルール／設計に記録し、組立プログラムが作り出してはなりません。
- 出力オプションなし：計画とハッシュを表示し、ファイルを書きません。`--output`：新しい候補ファイルを作成します（上書きしません）。`--verify`：既存の候補をバイト単位で比較し、書き込みません。プログラムはプロジェクトファイルを変更せず、削除や push も行いません。検証とルート AGENTS.md の安全確認の後だけ、導入と整理を行います。

例（`VERIFIED_COMMIT` を検証済みの正確な 40 文字の上流コミットに設定）：

```sh
python bootstrap/assemble.py --locale zh-CN --source "$VERIFIED_COMMIT" --select products/desktop platforms/windows --output /path/to/new-candidate.md
python bootstrap/assemble.py --locale zh-CN --source "$VERIFIED_COMMIT" --select products/desktop platforms/windows --verify /path/to/new-candidate.md
```

他の言語も同じモジュール ID と固定順を使います。初回の組立は原文をコピーするだけで、属性表と由来を決定的に埋めることを許可します。AI による要約、並べ替え、再採番は禁止です。正式リリース前に保守者が `python bootstrap/test_assemble.py` と `python bootstrap/test_workflow.py` を実行します。旧版の条項追跡は保守者が検証して記録します。プログラムは候補の組立と検証だけを担当し、初期化の commit、README 生成、安全な整理は Agent がルート入口に従って行います。候補版は明示的な承認を得たテストが必要で、完全な検証なしに正式版として扱えません。 派生プロジェクトは既定で選択言語の README.md のみを生成し、他の言語ファイルや言語ナビゲーションを作りません。`readme` 属性の既定は無効で、追加の README 言語は利用者が明示的に要求した場合だけ生成します。 永久テストの実行には v2.5 基準コミットと v2.6.1 タグを含む完全なGit履歴が必要で、浅いクローンでは不十分です。
