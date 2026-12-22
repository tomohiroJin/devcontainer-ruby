# Devcontainer Ruby Reference

[![CI](https://github.com/tomohiroJin/devcontainer-ruby/actions/workflows/ci.yml/badge.svg)](https://github.com/tomohiroJin/devcontainer-ruby/actions/workflows/ci.yml)

このリポジトリは、Ruby の開発環境を提供し、基本構文から制御構文、クラスの書き方、関数型プログラミングまで幅広い学習をサポートします。RuboCop によるコードスタイルチェックや RSpec を用いたテスト駆動開発を簡単に実行できる設定が含まれています。

---

## **目次**

1. [セットアップ](#セットアップ)
   - [ホストの OS ごとの注意点](#ホストの-os-ごとの注意点)
   - [Live Share で共同編集する](#live-share-で共同編集する)
   - [Git と GitHub CLI](#git-と-github-cli)
2. [開発環境の構成](#開発環境の構成)
3. [Rspec の使い方](#rspec-の使い方)
4. [RDoc の生成](#rdoc-の生成)
5. [Reference 一覧](#reference-一覧)
6. [RuboCop の利用方法](#rubocop-の利用方法)

---

## **セットアップ**

### **必要なツール**

- Docker（macOS / Windows は Docker Desktop など）
- Visual Studio Code
  - Dev Containers 拡張機能（`ms-vscode-remote.remote-containers`）

GitHub Codespaces でも同じ構成で開けます（2 コア / 4GB 以上）。

### **環境構築**

1. リポジトリをクローンします。

   ```bash
   git clone https://github.com/tomohiroJin/devcontainer-ruby.git
   cd devcontainer-ruby
   ```

2. VS Code でプロジェクトを開きます。
3. `Dev Containers` 拡張機能を使ってコンテナ内で開発環境を起動します。
4. コンテナ起動後、`scripts/setup.sh` が Ruby の実版を照合し、コミット済み lockfile に従って依存をインストールします。

5. 動作確認として、コンテナのターミナルで以下を実行します（CI でも同じものを実行しています）。

   ```bash
   bundle exec rspec
   bundle exec rubocop
   bundle exec ruby scripts/test_editor_features.rb
   ```

   最後のコマンドは Ruby LSP の補完・定義ジャンプ・RuboCop 整形/診断、rdbg のブレークポイント、`.vscode/launch.json` のデバッグ構成の起動をヘッドレスで検証します（VS Code の GUI 操作の代わりではありません）。

VS Code の推奨拡張は Ruby LSP・Ruby rdbg Debugger・EditorConfig に統一しています。現在の Ruby ファイル・RSpec ファイルは、実行とデバッグの「Debug current Ruby file」「Debug RSpec current file」から起動できます（Bundler の binstub `bin/rdbg` 経由）。

Dev Container では `BUNDLE_APP_CONFIG` をこのリポジトリの `.bundle` に向けています（公式 Ruby イメージの既定は全プロジェクト共通の `/usr/local/bundle`）。そのため、同じコンテナ内で別ディレクトリの Gemfile を扱うと、このリポジトリの `path vendor/bundle` / `frozen true` 設定が適用されます。コンテナはこのリポジトリ専用として使ってください。更新方針、バージョン一覧、監査・検証の記録は [保守記録](docs/maintenance.md) を参照してください。

### **ホストの OS ごとの注意点**

- **macOS**: Apple シリコンでは arm64、Intel では amd64 のイメージがビルドされます。どちらも CI でビルド・テスト・脆弱性の監査をしています。
- **Windows**: Docker Desktop の WSL 2 バックエンドを使います。リポジトリは WSL 側（例: `~/src`）にクローンして `code .` で開くか、**Dev Containers: Clone Repository in Container Volume** を使うと、ファイル操作が速く安定します。Windows 側（`C:\`）に置いたままでも動作しますが、遅くなります。
- **改行コード**: `.gitattributes` で全ファイルを LF に固定しています。`core.autocrlf` の設定に関係なく、Windows でも LF でチェックアウトされます（CI で確認）。RuboCop も LF を要求します。
- **コンテナを使わない場合**: Ruby 4.0.10 と Bundler があれば、macOS / Windows / Linux のホストでも `bundle install` のあと `bundle exec rspec` と `bundle exec rubocop` を実行できます（CI で 3 OS とも確認しています）。Windows は RubyInstaller（Devkit 付き）を使ってください。
- **設定やイメージを変更したとき**: コマンドパレットから **Dev Containers: Rebuild Container** を実行します。

### **Live Share で共同編集する**

コンテナには **Live Share**（`ms-vsliveshare.vsliveshare`）を導入済みです。誰かひとりがホストになり、ほかの人はゲストとして参加します。ホストは、手元の Dev Container（macOS / Windows / Linux）でも、GitHub Codespaces でも構いません。

ホストの手順:

1. 上の手順で Dev Container を開きます。Codespaces の場合は、GitHub のリポジトリページで **Code → Codespaces → Create codespace** を実行します。
2. `scripts/setup.sh`（postCreateCommand）の完了を待ちます。
3. コマンドパレットから **Live Share: Start Collaboration Session** を実行し、GitHub か Microsoft のアカウントでサインインします。
4. 表示された招待リンクをゲストに共有します。
5. ゲストの参加時にはホストの承認が必要です（`liveshare.guestApprovalRequired`）。

ゲスト側に必要なのは Live Share 拡張を入れた VS Code（またはブラウザー）だけで、Docker や Ruby は不要です。ゲストの OS も問いません。補完・定義ジャンプ・RuboCop の診断は、ホストのコンテナの Ruby LSP から提供されます。

- `.vsls.json` により、`.env` 系のファイルはゲストに公開されません。
- ゲストにデバッグやタスク・コマンドの操作を許可する設定は、既定で無効です（ホストのコンテナで任意の処理を実行できる権限になるため）。ターミナルは読み取り専用で共有されます。
- コミットと push はホストが行います。Git と GitHub への認証はホストのコンテナのものが使われます（[Git と GitHub CLI](#git-と-github-cli)）。
- 保存時の整形（Ruby LSP 経由の RuboCop）は、ゲストの保存では動かない可能性があります（このリポジトリでは未確認）。コミット前にホストが `bundle exec rubocop --autocorrect` を実行してください。
- Live Share のセッションと Codespaces 上の起動は未検証です（[保守記録](docs/maintenance.md#2026-12-16-の再監査と-live-share-のホスト構成)）。

### **Git と GitHub CLI**

コンテナには Git、OpenSSH クライアント、**GitHub CLI（`gh`）**、curl、jq、less、bash の補完が入っています。

- **名前とメールアドレス**: VS Code がホストの `~/.gitconfig` をコンテナにコピーします。ホストで未設定の場合（Windows で設定が WSL と Windows の片側にしかない場合を含む）は、コンテナで `git config --global user.name` / `user.email` を設定してください。コンテナを作り直すと消えるので、ホスト側にも設定しておくと確実です。
- **HTTPS の認証**: VS Code がホストの認証情報をコンテナに中継します。うまくいかないときは、コンテナで `gh auth login` を実行し、続けて `gh auth setup-git` を実行すると、Git が `gh` の認証を使います。Codespaces では認証情報が最初から用意されています。
- **SSH でクローンした場合**: `/etc/gitconfig` で、`git@github.com:` の URL を HTTPS に読み替えています。ホストに SSH エージェントがなくても、上の HTTPS の認証で push できます。`.git/config` の URL は書き換えないので、ホスト側は SSH のままです。コンテナでも SSH を使う場合は、ホストで SSH エージェントに鍵を登録したうえで、`export GIT_CONFIG_SYSTEM=/etc/devcontainer/gitconfig-ssh` を設定します。github.com のホスト鍵は `/etc/ssh/ssh_known_hosts` に登録済みです。
- **既定値**: 日本語のファイル名をそのまま表示（`core.quotepath=false`）、`init.defaultBranch=main`、`diff.algorithm=histogram` など。ホストからコピーされた `~/.gitconfig` とリポジトリの設定が優先されます。
- **`gh` の導入元**: GitHub の署名付き apt リポジトリです（2.108.0 以上。署名鍵は `.devcontainer/apt/` に固定し、CI が SHA-256 を照合）。2026-12-16 から 2026-12-22 までは、脆弱性の修正のためソースからビルドしていました（経緯は [保守記録](docs/maintenance.md#2026-12-22-gh-を-apt-リポジトリに戻す)）。
- **シェルの履歴**: 名前付きボリューム（`/commandhistory`）に保存するので、コンテナを作り直しても残ります。エイリアスは `gs`（`git status --short --branch`）、`gd`（`git diff`）、`gl`（`git log` の1行グラフ表示）です。
- **タイムゾーン**: ホストに環境変数 `TZ` があればその値、なければ `Asia/Tokyo` です。

---

## **開発環境の構成**

| 項目 | バージョン / 内容 |
|------|------------------|
| Ruby | `4.0.10`（`.ruby-version` に固定） |
| ベースイメージ | `ruby:4.0.10-slim-trixie`（digest 固定） + 必要な開発ツール（amd64 / arm64） |
| Bundler | `4.1.2`（`Gemfile.lock` の `BUNDLED WITH` と一致） |
| デバッガ | debug gem（rdbg） + Ruby rdbg Debugger 拡張 |
| Language Server | [Ruby LSP](https://github.com/Shopify/ruby-lsp)（Shopify 製） |
| Linter / Formatter | RuboCop（ruby-lsp 経由で利用） |
| テスト | RSpec |
| ドキュメント | RDoc |
| 共同編集 | Live Share（コンテナに導入済み、参加にはホストの承認が必要） |
| Git / GitHub | Git、OpenSSH クライアント、GitHub CLI（GitHub の apt リポジトリ、2.108.0 以上） |
| CI | GitHub Actions（RuboCop・RSpec を Linux / Windows / macOS で実行、gem 監査、コンテナのビルドと監査を amd64 / arm64 で実行） |

Language Server は Ruby LSP に一本化しています（以前は Solargraph を併用していましたが廃止しました）。RuboCop の実行・フォーマットは Ruby LSP 経由で自動的に行われます。

---

## **Rspec の使い方**

このプロジェクトでは RSpec を使用してテストを実行します。

### **テストの実行**

1. 全テストを実行:

   ```bash
   bundle exec rspec
   ```

2. 特定のテストファイルを実行:

   ```bash
   bundle exec rspec spec/reference/loops_spec.rb
   ```

3. 特定の行番号のテストを実行:

   ```bash
   bundle exec rspec spec/reference/loops_spec.rb:10
   ```

4. テスト結果を詳細に表示:

   ```bash
   bundle exec rspec --format documentation
   ```

---

## **RDoc の生成**

RDoc を使用して、このプロジェクトのコードベースから HTML ドキュメントを生成します。

### **手順**

1. RDoc のセットアップ:
   `Gemfile` に以下を追加済みです。

   ```ruby
   gem 'rdoc'
   ```

   必要に応じて以下を実行してください。

   ```bash
   bundle install
   ```

2. ドキュメントの生成:

   ```bash
   bundle exec rdoc
   ```

3. 生成されたドキュメントの確認:
   `doc/index.html` をブラウザで開いてください。

---

## **Reference 一覧**

以下は、このリポジトリで提供している Ruby の学習リファレンスの一覧です。詳細はリンク先の RDoc を参照してください。

| 機能          | 概要                                       | 詳細 |
|---------------|------------------------------------------|------|
| 基本構文       | 変数、配列、ハッシュの基本操作を学ぶ         | [詳細](doc/Reference/Basic/BasicsSyntax.html) |
| 制御構文       | if-else、case 文、三項演算子の使い方         | [詳細](doc/Reference/Basic/ControlFlow.html) |
| ループ文       | while、until、each、times の使い方          | [詳細](doc/Reference/Basic/Loops.html) |
| クラスの書き方  | 継承、抽象化、ポリモーフィズムの例           | [詳細](doc/Reference/Basic/Shape.html) |
| 関数型         | 高階関数、ラムダ、イミュータブルデータ操作の例 | [詳細](doc/Reference/Basic/Functional.html) |

---

## **RuboCop の利用方法**

このプロジェクトでは RuboCop を使用してコードの品質を保ちます。

### **コードスタイルチェック**

```bash
bundle exec rubocop
```

### **自動修正**

```bash
bundle exec rubocop --autocorrect
```

### **特定ファイルをチェック**

```bash
bundle exec rubocop path/to/file.rb
```

---

## **ライセンス**

このリポジトリは MIT ライセンスの下で提供されています。
