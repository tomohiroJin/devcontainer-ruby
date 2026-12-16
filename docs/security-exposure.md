# 未修正パッケージの露出評価

評価日: 2026-11-06 JST（監査実行日 2026-11-05 UTC）、2026-11-20 再評価（CI run 44761714650）、2026-12-16 再評価（CI run [49849028223](https://github.com/tomohiroJin/devcontainer-ruby/actions/runs/49849028223)、amd64 / arm64）。対象は [監査記録](container-audit.json) と [厳密な baseline](../security/container-baseline.json) にある導入版のみ。全指摘の Debian 修正版は当該 Trivy DB で未提供。これは無影響の証拠ではない。CVE 別の公式情報は [残件一覧](security-follow-up.md) の advisory と [Debian security tracker](https://security-tracker.debian.org/tracker/) を照合する。新しい版・深刻度・CVE は別途評価する。

以下は Dockerfile の導入パッケージ、[Debian のパッケージ内容](https://packages.debian.org/trixie/)、開発コンテナの起動方法に基づくパッケージ単位の評価。各 baseline entry の `reason` にもパッケージ別の内容を記録した。全 CVE の悪用可否を動的検証したという意味ではない。

| パッケージ群 | 使用・証拠 | 露出と制約 |
| --- | --- | --- |
| linux-libc-dev | [UAPI ヘッダ一覧](https://packages.debian.org/trixie/amd64/linux-libc-dev/filelist)。build-essential 経由のビルド依存 | イメージ内で稼働するカーネルではなくビルド用ヘッダ。実行時カーネルはホストが管理する。ただしヘッダ定義を取り込んだ生成プログラムへの影響は別途評価が必要。カーネル由来 CVE を一律に無影響とはしない。カーネル本体の不具合（2026-11-21 追加の 14 件を含む）は、ホスト（WSL / Docker Desktop、CI ランナー）のカーネル更新で修正を取り込む必要があり、コンテナの再ビルドでは解消しない |
| sudo | [sudo 内容](https://packages.debian.org/trixie/amd64/sudo/filelist)、Dockerfile の NOPASSWD 設定 | 開発操作のためコンテナ内 root を意図的に許す。vscode/root の間を防御境界として扱えない。未知の Repository やスクリプトを実行しない。ホストへの影響まで防止できるとは断定しない |
| bsdutils、login、mount、util-linux、libblkid1、liblastlog2-2、libmount1、libsmartcols1、libuuid1 | [util-linux 内容](https://packages.debian.org/trixie/amd64/util-linux/filelist)、[mount](https://packages.debian.org/trixie/amd64/mount/filelist)。ファイルシステム・ユーザーセッションの基盤 | 開発ツールから実行/呼び出し可能。ワークスペースのファイルやメタデータ、マウント操作が入力になる。追加の capability、privileged mode、不明なデバイス/マウントを与えない。到達不能とは扱わない |
| libcurl3t64-gnutls | [内容](https://packages.debian.org/trixie/amd64/libcurl3t64-gnutls/filelist)。Git の HTTPS クライアント依存 | 不正な remote 応答がライブラリへ到達し得る。信頼するリポジトリ/remote に限定する。TLS 検証を無効化しないことだけで全 CVE を回避できるとは言わない |
| git、git-man（11-20 に CVE 追加。パッケージは 11-05 から同じ版で存在） | [git 内容](https://packages.debian.org/trixie/amd64/git/filelist)、[git-man 内容](https://packages.debian.org/trixie/amd64/git-man/filelist)。開発に必須の Git CLI | clone/fetch/checkout や hooks の実行で、remote 応答・リポジトリ内容が入力になる。信頼する remote/リポジトリに限定し、未知の hooks を実行しない。git-man は man ページのみ（`dpkg -L` で実行ファイルなし）で、指摘は git ソースパッケージ由来 |
| libgssapi-krb5-2、libk5crypto3、libkrb5-3、libkrb5support0（11-20 に CVE 追加。パッケージは 11-05 から同じ版で存在） | Debian の依存関係 `git` → `libcurl3t64-gnutls` → `libgssapi-krb5-2` → krb5 系。`git-remote-http` が `libgssapi_krb5.so.2` / `libkrb5.so.3` をリンクする（`ldd` で確認） | Kerberos は未設定（`/etc/krb5.conf` なし、KDC なし）だが、HTTPS remote が GSSAPI/SPNEGO 認証を提示すると libcurl 経由でライブラリに到達し得る。信頼する HTTPS remote に限定する。未設定であることを無影響の根拠にしない |
| libexpat1 | [XML パーサの共有ライブラリ](https://packages.debian.org/trixie/amd64/libexpat1/filelist) | 外部 XML を解析する native consumer が使う可能性がある。XML サービスを公開していないことだけでは不使用を証明しない。未知の XML を処理しない |
| zlib1g | [圧縮ライブラリ](https://packages.debian.org/trixie/amd64/zlib1g/filelist) | 2026-11-20 の再スキャンで High 指摘なし（CVE-2026-76844 は解消）。以後は新規指摘として評価する |
| libsqlite3-0 | [SQLite ライブラリ](https://packages.debian.org/trixie/amd64/libsqlite3-0/filelist) | DB サーバを起動していないが、native consumer は DB ファイルを開ける。未知の DB ファイルを扱わず、ライブラリが到達不能とは断定しない |
| libacl1 | [ACL ライブラリ](https://packages.debian.org/trixie/amd64/libacl1/filelist) | ファイル操作ツールから権限メタデータを処理し得る。不明なファイルシステム/権限設定の取り込みを避ける |
| libsystemd0、libudev1 | [systemd client](https://packages.debian.org/trixie/amd64/libsystemd0/filelist)、[udev client](https://packages.debian.org/trixie/amd64/libudev1/filelist) | コンテナは systemd/udev daemon ではなく開発プロセスを起動するが、共有ライブラリ API は利用可能。追加デバイス公開や privileged mode を避ける。daemon 不在をライブラリ無影響の根拠にしない |
| libtinfo6、ncurses-base、ncurses-bin | [ncurses](https://packages.debian.org/trixie/amd64/ncurses-bin/filelist) の端末機能 | 対話操作の端末制御や terminfo が入力になる。未知の端末定義を読み込まない。対話用途に限定しても影響がゼロとはしない |
| openssh-client（2026-12-16 追加。Issue #20） | [内容](https://packages.debian.org/trixie/openssh-client)。Git の SSH 接続用。github.com のホスト鍵は `/etc/ssh/ssh_known_hosts` に固定し、`/etc/gitconfig` が github.com の SSH の URL を既定で HTTPS に読み替える | Critical 1 件（CVE-2026-60002、ホスト鍵の再交換時の use-after-free）を含む 6 件。sshd の CVE も Debian がソースパッケージ単位で追跡するためこのパッケージに付くが、sshd は導入していない。クライアント側の不具合は、悪意のある、または乗っ取られたサーバーへ接続したときに到達する。接続先は信頼するホストに限る。github.com 以外の初回接続は鍵を確認してから受け入れる |
| curl、libcurl4t64（2026-12-16 追加。Issue #20） | [curl](https://packages.debian.org/trixie/curl)、[libcurl4t64](https://packages.debian.org/trixie/libcurl4t64)。対話用の HTTP クライアント | CVE は libcurl3t64-gnutls と同じ 2 件（SFTP/SCP のホスト検証、接続の再利用）。開発者が指定した URL にだけ接続する。信頼しないホストに使わず、取得したスクリプトをそのままシェルに渡さない |
| dpkg、dpkg-dev、libdpkg-perl（2026-12-16 に CVE 追加） | [dpkg-dev](https://packages.debian.org/trixie/dpkg-dev)。build-essential の依存 | CVE-2026-91094 は細工した quilt 形式のソースパッケージの展開時の symlink 追跡。このイメージでソースパッケージは扱わない。`dpkg-source` で信頼しないパッケージを展開しない |
| libicu76、libkrb5-3、libgssapi-krb5-2（2026-12-16 に Live Share 用として明示的に導入） | Live Share のエージェントの前提ライブラリ。krb5 系は従来も git の依存として入っていた | 2026-12-16 のスキャンで High/Critical なし（11-20 の krb5 の 14 CVE は Debian 13.8 の更新で解消）。以後は新規指摘として評価する |
| gh（2026-12-16 追加。Issue #20） | GitHub CLI 2.107.0 を公式のソース（タグとコミットを照合）から golang.org/x/net v0.64.0 でビルドした Go バイナリ | 公開バイナリの x/net v0.63.0 にある High 2 件（v0.64.0 で修正）を避けるため。2026-12-16 のスキャンで High/Critical なし。gh の次のリリースが x/net ≥ v0.64.0 を含んだら公式 apt リポジトリに戻す（[保守記録](maintenance.md)） |
| libperl5.40、perl、perl-base、perl-modules-5.40 | [Perl 内容](https://packages.debian.org/trixie/amd64/perl/filelist)。開発ツールや hooks から使用可能 | スクリプト/Repository hooks を実行すると interpreter に到達する。信頼しない hooks を実行しない。未使用の保証はしない |

担当・追跡 Issue・期限（2026-11-12 → 2026-12-04 → 2026-12-16 の再評価で 2026-12-30、2026-12-17 に承認）は [残件一覧](security-follow-up.md) を保持する。期限はゲートで当日 UTC 00:00（JST 09:00）から有効。正式な更新は [CI 方針](ci-security-policy.md) の人による再評価を必須とし、週次の自動延長は行わない。

実物確認: `ruby-issue10-lean` 内の `dpkg-query -W` で Git が libcurl3t64-gnutls/libexpat1/zlib1g/perl に依存し、build-essential → libc6-dev → linux-libc-dev の依存関係を確認した。`dpkg -L linux-libc-dev` の内容は `/usr/include/` 配下のヘッダであり、プロセスの UID は1000だった。これは各 CVE の悪用実験を行ったという意味ではない。

2026-11-20 の確認: CVE が追加されたパッケージの依存関係・ファイル一覧・`ldd` は、同じ Debian 版（git 1:2.47.3-0+deb13u1、libcurl3t64-gnutls 8.14.1-2+deb13u7、krb5 1.21.3-5+deb13u1）を含む `ruby:4.0.10-trixie` で確認した。作業環境から deb.debian.org に到達できず Dev Container イメージ自体はローカルでビルドしていない。イメージ内容の一次証拠は CI のビルドと Trivy 結果である。

2026-12-16 の確認: Dev Container イメージ（apt 段を含む）は作業環境から deb.debian.org に到達できないため、CI（amd64 は ubuntu-latest、arm64 は ubuntu-24.04-arm）でビルドとスキャンを行った。両アーキテクチャの検出（CVE・パッケージ・導入版・深刻度・Debian の状態）は完全に一致した。gh のビルド段（golang イメージ）は作業環境でも実行し、x/net 以外の依存が変わらないこと（`go.mod` の差分 1 行）を確認した。
