<h1 align="center">AI Coding Rules</h1>

<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.es.md">Español</a> · <strong>日本語</strong>
</p>

<p align="center"><strong>AIの遠回りを減らし、開発をコントロールする</strong></p>

<p align="center">
  <a href="https://github.com/TaoJinGe/AI-Coding-Rules/releases"><code>v2.6.3 candidate · v2.6.2 stable</code></a> &nbsp;
  <a href="LICENSE"><code>MIT License</code></a> &nbsp;
  <code>AI Coding</code> &nbsp;
  <code>Vibe Coding</code> &nbsp;
  <code>GitHub Template</code>
</p>

---

v2.6.3 候補版は v2.6.2 のルール、承認、組立機構を維持し、3 回の独立監査に基づいてモジュール選択、後続の専門モジュール網羅、README の整理と版式、言語タグ、基準言語の問題を修正します。ルール導入は機能納品ではないことを明確にし、既定のインストーラー、アンインストール、ソフト内更新、多言語化などの適用モジュールを実際の設計、コード、ビルド設定、テスト、受入に反映し、段階的に未完了の項目は正直に記録します。プログラムはモジュール構造、任意既定クロージャ、除外根拠のフィールド、BCP 47 構造検証を通る言語タグ（ABNF の整形式性に加え、重複 variant と重複拡張 singleton を拒否。IANA レジストリや実際の適用性は確認しない）だけを検証し、利用者原文の真正性や意味的承認は証明できません。曖昧さは AI が利用者へ明示確認を求め、人手監査用の記録を残します。既定単一言語の初期化では未要求のテンプレート README を削除し、実際の作業ツリー、インデックス、コミットツリー、リモートツリーを確認します。Windows インストールウィザード、インストール位置の識別、ソフト内更新規範も完成させます。正式版ではありません。

## すぐ始める

AI開発エージェント向けの無料GitHubテンプレートです。正確なコード探索、知識の継承、変更検証の仕組みを備えた自分のプロジェクトを作成できます。テンプレート自体のインストールは不要です。初期化の組立ツールはPython 3.8+標準ライブラリを使用し、利用できない場合は阻害を報告します。

1. このGitHubリポジトリで **Use this template → Create a new repository** をクリック。
2. 自分のプロジェクト名を入力し、公開/非公開を選択して作成します。Forkではなく独立したリポジトリです。
3. 新しいリポジトリの **Code** ボタンからclone用URLを取得し、PCにcloneしてAI開発ツールで開きます。
4. ファイル操作可能なAI Agentに最初の実開発依頼（対象とOS）を送るか、初期化を明示依頼します：

```text
AGENTS.md を読み、日本語でこのプロジェクトを初期化してください。
```

AIは固定マニフェストからモジュール選択、原文組立・検証、未変更不要原本整理、実マップと選択言語の README.md 作成（追加言語は明示要求時のみ）、該当About設定、保管、commit/push、検証を行います。初期化のみなら停止、実開発依頼済みなら元タスク続行。初回実開発または明示初期化は限定操作のみ承認し利用者・ツール制限優先、後続commit/push/公開/デプロイを含みません。GitHub自体は実行せずAGENTS.md非自動読込には指示が必要です。

既定では選択言語の README.md のみを生成し、他の言語ファイルや不要な言語ナビゲーションを作りません。利用者が明示的に多言語READMEを要求した場合だけ追加言語のファイルとナビゲーションを生成します。カスタム内容を保持し、確認済み事実のみを書き、Aboutは単一欄で公開言語または簡潔な二言語を使います。

## 初期化済みプロジェクトの更新

ルール更新は初期化と独立しプロジェクトを再構築しません。既定で自動通信確認・更新なし。[Releases](https://github.com/TaoJinGe/AI-Coding-Rules/releases) で正式版、変更履歴を確認し通知を購読できます。

```text
AI Coding Rules の最新正式版（https://github.com/TaoJinGe/AI-Coding-Rules/releases）を確認し、新版があれば対応言語の更新手順を読み、このプロジェクトの AGENTS.md と docs/RULES.md に安全に統合してください。全属性・カスタム要求を保持し、再初期化、他ファイル変更、自動commit/pushは禁止。競合は先に報告してください。
```

旧版プロジェクトでも上記指示を使えます。確認のみでは変更せず、更新前に信頼旧基準と新正式タグのcommitを確認し、競合を報告します。新規利用者は上記初期化のみ、Skillや追加ツール導入不要です。

## なぜ使うのか？

- 索引で不要なソース読み込みとコンテキスト消費を減らす。
- 変更前に機能依存を追跡し既存機能を保護する。
- セッションやAIを越えて設計判断と進捗を保存する。
- 機械的検査はツールに、異常の判断はAIに任せる。

## 仕組み

- **Rules** (`RULES.md`) — AIが守るルールは？
- **code-map** — コードの場所と役割は？
- **flow-map** — 変更が影響する機能・依存は？
- **design/product** — 何を、なぜ作る？
- **design/technical** — どう、なぜ実装する？
- **todo** — 残作業と検証済項目は？
- **自動チェック** — 機械的ルールと参照は整合しているか？

ルール → 関連索引・設計 → 影響分析 → todo → 実装・テスト → 同期 → 必要な検査 → 保管。

## 初期化後の構造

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

両マップは `INDEX.md` から始まり、実ディレクトリ・機能領域に応じ下位索引を作成します。各300行以下、固定上限なく分割し関連索引のみ読みます。

languages/は5言語コアと製品・OS・能力モジュール、bootstrap/は固定マニフェストと組立検証工具。選択言語と該当モジュールのみ原文コピー、検証後未変更不要原本・空ディレクトリ整理。ルートAGENTS.mdとdocs/RULES.mdの2ルールを保持。実要件でマップ・todo・設計生成。更新は2ルールのみ、再初期化しません。

ページ原型は必要時 `docs/design/prototypes/` を作成。使い捨てはツール一時位置または `.tmp/` で安全整理。本番コードと参考設計を分離しルートに必要ファイルのみ置きます。新タスク、コンテキスト圧縮、復旧時にルール再確認し継続中は機械的全文再読しません。

## 互換性と限界

技術非依存、複合は複数選択、未知型は共通ルール。Python 3.8+標準ライブラリは組立のみで実行依存ではなく検証不可時は報告。絶対遵守・Token削減・バグなしを保証しません。

[日本語コアルール](languages/ja/RULES.md) · [モジュール選択・組立](bootstrap/README.ja.md)

## ライセンス

[MIT](LICENSE)
