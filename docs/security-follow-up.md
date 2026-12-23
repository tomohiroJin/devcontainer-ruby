# 未解消のコンテナ監査指摘

## 2026-12-22 の再評価（現行、2026-12-23 承認）

**きっかけ**: baseline の期限 **2026-12-30** が近づいたため、期限前に再評価した。同時に gh を GitHub の apt リポジトリからの導入に戻した（[保守記録](maintenance.md#2026-12-22-gh-を-apt-リポジトリに戻す)）。

**根拠**: PR #22 の CI run [51062996993](https://github.com/tomohiroJin/devcontainer-ruby/actions/runs/51062996993)（2026-12-22、Trivy **0.77.0**、Debian 13.8、パッケージ 177）の amd64 / arm64 の「List High and Critical findings」ステップの出力（artifact `ruby-container-audit-amd64` / `-arm64`）。前回の再評価と同じ方法。

- 両アーキテクチャとも **High 121 件 / Critical 2 件（67 CVE）**、すべて `os-pkgs`（Debian）で、修正版のある指摘は **0 件**。両アーキテクチャの検出（CVE・パッケージ・導入版・深刻度・Debian の状態）は完全に一致した。Debian の状態は `affected` 119 件、`fix_deferred` 4 件（perl 系の CVE-2026-9538）。
- apt リポジトリの gh **2.108.0** には High/Critical の指摘はない（123 件すべてが Debian の OS パッケージ）。
- 旧 baseline（119 entry）のままでは、ゲートは両アーキテクチャで `Reviewed: 103; blocking: 20` で失敗した（20 件はすべて下記の新規）。

**解消（baseline から削除。例外を狭めるだけで、承認は不要）**: 両アーキテクチャで検出されなくなった **16 entry**。

- sudo の CVE-2026-150135（1 entry）: `apt-get upgrade` で sudo が 1.9.16p2-3+deb13u5 → **1.9.16p2-3+deb13u8** に上がり、sudo の High/Critical の指摘はなくなった。
- linux-libc-dev 6.12.122-1 の 15 entry（15 CVE、**Critical 1 件を含む**）: CVE-2026-98364、CVE-2026-143188、CVE-2026-143230、CVE-2026-143240、CVE-2026-143286、CVE-2026-143470、CVE-2026-143471、CVE-2026-143483、CVE-2026-143506、CVE-2026-143579、CVE-2026-143633、CVE-2026-143661、CVE-2026-143763、CVE-2026-145924（Critical）、CVE-2026-145925。導入版は同じで、2026-12-16 21:17 UTC の CI run [49907147142](https://github.com/tomohiroJin/devcontainer-ruby/actions/runs/49907147142) から検出されなくなっていたもの。今回も両アーキテクチャで検出されなかった。2026-12-23 に原因を確認した: [devcontainer-c の 2026-12-23 の再評価](https://github.com/tomohiroJin/devcontainer-c/blob/main/docs/security-status.md)で Trivy DB（UpdatedAt 2026-12-22T19:13:42Z）を読んだところ、これらの CVE の修正版は `6.12.122-1`（DSA-6716-1）で、導入版は修正済みだった。12-16 に検出されたのは、当時の DB にこの修正版が登録されていなかったためとみられる（当時の DB は確認していない）。security-tracker.debian.org はこの作業環境から到達できず、直接照合していない。再び検出されれば、ゲートが新規として止める。

**修正で減らせたもの**: 上記の sudo のほか、`apt-get upgrade` で libc6 / libc-bin（2.41-12+deb13u5 → deb13u6）、OpenSSL（3.5.9 → 3.5.10）、libzstd1、passwd / login.defs が更新された。修正版のある指摘はないため、イメージの digest の更新で解消できる指摘もない。Docker Hub の `4.0.10-slim-trixie` には 2026-12-19 更新の新しい digest があるが、この PR では変更していない（Dependabot の更新で扱う）。

**新規: 20 entry（14 CVE、すべて High、修正版なし、Debian の状態は `affected`、amd64 / arm64 共通）**。導入版の変更による entry はない。

- glibc の [CVE-2026-146838](https://security-tracker.debian.org/tracker/CVE-2026-146838)（libc-bin、libc-dev-bin、libc6、libc6-dev 2.41-12+deb13u6。4 entry）。文字コード変換の処理のバッファオーバーフロー（Trivy の title）。C ライブラリで削除できない。
- krb5 の [CVE-2026-144713](https://security-tracker.debian.org/tracker/CVE-2026-144713)（libgssapi-krb5-2、libk5crypto3、libkrb5-3、libkrb5support0 1.21.3-5+deb13u2。4 entry）。auth_to_local の principal の照合の不備（Trivy の title）。
- libsqlite3-0 3.46.1-7+deb13u2 の [CVE-2026-154739](https://security-tracker.debian.org/tracker/CVE-2026-154739)、[CVE-2026-154740](https://security-tracker.debian.org/tracker/CVE-2026-154740)（2 entry。FTS5 のヒープオーバーフロー）。
- linux-libc-dev 6.12.122-1 の 10 CVE（10 entry）: CVE-2026-145989、CVE-2026-146023、CVE-2026-146025、CVE-2026-146101、CVE-2026-146115、CVE-2026-146151、CVE-2026-146163、CVE-2026-146167、CVE-2026-146212、CVE-2026-146214。ビルド用の UAPI ヘッダで、カーネル本体はホスト側。

**継続（期限更新）: 103 entry（53 CVE）**。識別子・導入版・深刻度・アーキテクチャは前回の承認時と同じ。各 entry の `reason` に今回の run での再確認を追記した。Critical は linux-libc-dev の CVE-2026-143060 と openssh-client の CVE-2026-60002 の 2 件。

**結果**: baseline は **123 entry（High 121、Critical 2、67 CVE）**。期限は **2027-01-05**（再評価日 2026-12-22 から 2 週間、従来と同じ間隔）。

**2026-12-23（JST）にメンテナー（tomohiroJin）が PR #22 のレビューで承認した。** 対象は新規 20 entry（上記 14 CVE）、継続 103 entry の期限更新、期限 2027-01-05 で、baseline の `approval` に記録した。前回の承認（2026-12-17、期限 2026-12-30）は下の履歴に残している。ゲートは `approval` 欄を読まないため、承認の記録は baseline とこの文書で管理する。

露出の評価は [露出評価](security-exposure.md)（glibc を追加、krb5・SQLite を更新）。Debian Security Tracker の Web ページはこの作業環境から到達できず、直接は照合していない。Debian の状態は CI の Trivy DB のもの。

追跡: [Issue #20](https://github.com/tomohiroJin/devcontainer-ruby/issues/20)。担当: Repository メンテナー。

| CVE | パッケージ | 深刻度 | 区分 | Debian の状態 | 概要（Trivy DB の title） |
| --- | --- | --- | --- | --- | --- |
| [CVE-2013-7445](https://security-tracker.debian.org/tracker/CVE-2013-7445) | linux-libc-dev | High | 継続 | affected | kernel: memory exhaustion via crafted Graphics Execution Manager (GEM) objects |
| [CVE-2019-19449](https://security-tracker.debian.org/tracker/CVE-2019-19449) | linux-libc-dev | High | 継続 | affected | kernel: mounting a crafted f2fs filesystem image can lead to slab-out-of-bounds read access in f2fs_build_segment_manager in fs/f2fs/segment.c |
| [CVE-2019-19814](https://security-tracker.debian.org/tracker/CVE-2019-19814) | linux-libc-dev | High | 継続 | affected | kernel: out-of-bounds write in __remove_dirty_segment in fs/f2fs/segment.c |
| [CVE-2021-3847](https://security-tracker.debian.org/tracker/CVE-2021-3847) | linux-libc-dev | High | 継続 | affected | kernel: low-privileged user privileges escalation |
| [CVE-2021-3864](https://security-tracker.debian.org/tracker/CVE-2021-3864) | linux-libc-dev | High | 継続 | affected | kernel: descendant's dumpable setting with certain SUID binaries |
| [CVE-2024-21803](https://security-tracker.debian.org/tracker/CVE-2024-21803) | linux-libc-dev | High | 継続 | affected | kernel: bluetooth: use-after-free vulnerability in af_bluetooth.c |
| [CVE-2024-58015](https://security-tracker.debian.org/tracker/CVE-2024-58015) | linux-libc-dev | High | 継続 | affected | kernel: wifi: ath12k: Fix for out-of bound access error |
| [CVE-2025-69720](https://security-tracker.debian.org/tracker/CVE-2025-69720) | libtinfo6, ncurses-base, ncurses-bin | High | 継続 | affected | ncurses: ncurses: Buffer overflow vulnerability may lead to arbitrary code execution. |
| [CVE-2026-0004](https://security-tracker.debian.org/tracker/CVE-2026-0004) | linux-libc-dev | High | 継続 | affected | A transient execution vulnerability in some AMD processors may allow a ... |
| [CVE-2026-8458](https://security-tracker.debian.org/tracker/CVE-2026-8458) | curl, libcurl3t64-gnutls, libcurl4t64 | High | 継続 | affected | curl: libcurl: Unauthorized connection reuse due to a logical error |
| [CVE-2026-9538](https://security-tracker.debian.org/tracker/CVE-2026-9538) | libperl5.40, perl, perl-base, perl-modules-5.40 | High | 継続 | fix_deferred | perl-Archive-Tar: perl-Archive-Tar: Denial of Service via crafted tar header with large entry size |
| [CVE-2026-12064](https://security-tracker.debian.org/tracker/CVE-2026-12064) | curl, libcurl3t64-gnutls, libcurl4t64 | High | 継続 | affected | curl: curl: SSH host verification bypass when using schemeless URLs with SFTP/SCP |
| [CVE-2026-16742](https://security-tracker.debian.org/tracker/CVE-2026-16742) | libsystemd0, libudev1 | High | 継続 | affected | systemd: systemd-homed: Local privilege escalation via missing home-record signature verification |
| [CVE-2026-23102](https://security-tracker.debian.org/tracker/CVE-2026-23102) | linux-libc-dev | High | 継続 | affected | kernel: Linux kernel: Denial of Service due to incorrect SVE context restoration |
| [CVE-2026-31568](https://security-tracker.debian.org/tracker/CVE-2026-31568) | linux-libc-dev | High | 継続 | affected | kernel: s390/mm: Add missing secure storage access fixups for donated memory |
| [CVE-2026-46279](https://security-tracker.debian.org/tracker/CVE-2026-46279) | linux-libc-dev | High | 継続 | affected | kernel: mm/alloc_tag: clear codetag for pages allocated before page_ext initialization |
| [CVE-2026-54369](https://security-tracker.debian.org/tracker/CVE-2026-54369) | libacl1 | High | 継続 | affected | acl: Symlink traversal privilege escalation via libacl functions |
| [CVE-2026-59999](https://security-tracker.debian.org/tracker/CVE-2026-59999) | openssh-client | High | 継続 | affected | openssh: OpenSSH sshd: Security bypass due to incorrect handling of forwarding and tunneling options |
| [CVE-2026-60000](https://security-tracker.debian.org/tracker/CVE-2026-60000) | openssh-client | High | 継続 | affected | openssh: OpenSSH: Denial of Service via excessive GSSAPI authentication attempts |
| [CVE-2026-60002](https://security-tracker.debian.org/tracker/CVE-2026-60002) | openssh-client | Critical | 継続 | affected | openssh: OpenSSH: Use-after-free vulnerability during host key re-exchange on the client side |
| [CVE-2026-72042](https://security-tracker.debian.org/tracker/CVE-2026-72042) | linux-libc-dev | High | 継続 | affected | kernel: ipmi: Fix user refcount underflow in event delivery |
| [CVE-2026-76642](https://security-tracker.debian.org/tracker/CVE-2026-76642) | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | High | 継続 | affected | util-linux: util-linux: failed external mount helper still runs privileged X-mount post-hooks |
| [CVE-2026-78408](https://security-tracker.debian.org/tracker/CVE-2026-78408) | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | High | 継続 | affected | util-linux: util-linux: nsenter --join-cgroup leaks root cgroup migration authority |
| [CVE-2026-78409](https://security-tracker.debian.org/tracker/CVE-2026-78409) | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | High | 継続 | affected | util-linux: util-linux: X-mount.subdir detached-tree resolution can escape via intermediate symlinks |
| [CVE-2026-78410](https://security-tracker.debian.org/tracker/CVE-2026-78410) | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | High | 継続 | affected | util-linux: util-linux: restricted bind mounts do not pin the source, allowing X-mount.owner/group/mode redirection |
| [CVE-2026-89675](https://security-tracker.debian.org/tracker/CVE-2026-89675) | linux-libc-dev | High | 継続 | affected | kernel: nfsd: fix UAF in async copy cancel and shutdown |
| [CVE-2026-90315](https://security-tracker.debian.org/tracker/CVE-2026-90315) | linux-libc-dev | High | 継続 | affected | kernel: PCI/sysfs: Add lockdown checks to legacy I/O and memory handlers |
| [CVE-2026-91094](https://security-tracker.debian.org/tracker/CVE-2026-91094) | dpkg, dpkg-dev, libdpkg-perl | High | 継続 | affected | dpkg: dpkg: Arbitrary file modification or deletion via symlink traversal in quilt packages |
| [CVE-2026-98118](https://security-tracker.debian.org/tracker/CVE-2026-98118) | linux-libc-dev | High | 継続 | affected | kernel: netfs: Fix readahead synchronisation issues by loading all folios upfront |
| [CVE-2026-105437](https://security-tracker.debian.org/tracker/CVE-2026-105437) | git, git-man | High | 継続 | affected | git: git: Heap corruption via integer overflow in merge size calculations |
| [CVE-2026-106553](https://security-tracker.debian.org/tracker/CVE-2026-106553) | openssh-client | High | 継続 | affected | openssh: OpenSSH: Credential disclosure via failed GSSAPI authentication |
| [CVE-2026-106555](https://security-tracker.debian.org/tracker/CVE-2026-106555) | openssh-client | High | 継続 | affected | openssh: OpenSSH: Information disclosure via GSSAPI authentication state persistence |
| [CVE-2026-106583](https://security-tracker.debian.org/tracker/CVE-2026-106583) | openssh-client | High | 継続 | affected | openssh: openssh: Command injection via unvalidated command-line username |
| [CVE-2026-111760](https://security-tracker.debian.org/tracker/CVE-2026-111760) | git, git-man | High | 継続 | affected | git: Git: Arbitrary code execution via unsafe submodule metadata during recursive clones |
| [CVE-2026-113351](https://security-tracker.debian.org/tracker/CVE-2026-113351) | libexpat1 | High | 継続 | affected | expat: expat: Denial of Service via improper memory tracking in XML_ParserReset |
| [CVE-2026-114466](https://security-tracker.debian.org/tracker/CVE-2026-114466) | git, git-man | High | 継続 | affected | git: git: Arbitrary file system access via fast-import features |
| [CVE-2026-115506](https://security-tracker.debian.org/tracker/CVE-2026-115506) | libexpat1 | High | 継続 | affected | expat: expat: Denial of Service via delayed entity amplification detection |
| [CVE-2026-117610](https://security-tracker.debian.org/tracker/CVE-2026-117610) | libexpat1 | High | 継続 | affected | expat: expat: Denial of Service via NULL pointer dereference in external entity parsing |
| [CVE-2026-118370](https://security-tracker.debian.org/tracker/CVE-2026-118370) | libexpat1 | High | 継続 | affected | expat: expat: Denial of Service via integer overflow during XML attribute parsing |
| [CVE-2026-119373](https://security-tracker.debian.org/tracker/CVE-2026-119373) | libsqlite3-0 | High | 継続 | affected | sqlite: sqlite: Denial of service via heap-based buffer overflow in FTS5 |
| [CVE-2026-119374](https://security-tracker.debian.org/tracker/CVE-2026-119374) | libsqlite3-0 | High | 継続 | affected | sqlite: sqlite: Arbitrary code execution via corrupted FTS5 index |
| [CVE-2026-119379](https://security-tracker.debian.org/tracker/CVE-2026-119379) | libsqlite3-0 | High | 継続 | affected | sqlite: sqlite: Arbitrary code execution via crafted session changesets |
| [CVE-2026-119586](https://security-tracker.debian.org/tracker/CVE-2026-119586) | libsqlite3-0 | High | 継続 | affected | sqlite: sqlite: Arbitrary command execution via .recover command |
| [CVE-2026-137717](https://security-tracker.debian.org/tracker/CVE-2026-137717) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | High | 継続 | affected | krb5: krb5: Denial of Service via KDC stack exhaustion |
| [CVE-2026-137992](https://security-tracker.debian.org/tracker/CVE-2026-137992) | libexpat1 | High | 継続 | affected | expat: expat: Denial of Service via duplicate XML attribute declarations |
| [CVE-2026-139082](https://security-tracker.debian.org/tracker/CVE-2026-139082) | linux-libc-dev | High | 継続 | affected | kernel: kernel: Denial of Service via race condition in Bluetooth L2CAP |
| [CVE-2026-139120](https://security-tracker.debian.org/tracker/CVE-2026-139120) | linux-libc-dev | High | 継続 | affected | kernel: kernel: arbitrary code execution via race condition in blk-mq queue initialization |
| [CVE-2026-139706](https://security-tracker.debian.org/tracker/CVE-2026-139706) | linux-libc-dev | High | 継続 | affected | kernel: kernel: Denial of Service via integer underflow in rsassa_pkcs1_sign |
| [CVE-2026-139738](https://security-tracker.debian.org/tracker/CVE-2026-139738) | linux-libc-dev | High | 継続 | affected | kernel: kernel: ath12k: Denial of Service via improper DMA unmapping |
| [CVE-2026-139795](https://security-tracker.debian.org/tracker/CVE-2026-139795) | linux-libc-dev | High | 継続 | affected | kernel: kernel: mana: Denial of Service via unhandled throttled event notifications |
| [CVE-2026-142930](https://security-tracker.debian.org/tracker/CVE-2026-142930) | linux-libc-dev | High | 継続 | affected | kernel: kernel: Use-after-free via stale pointer access in ath12k Wi-Fi driver |
| [CVE-2026-143060](https://security-tracker.debian.org/tracker/CVE-2026-143060) | linux-libc-dev | Critical | 継続 | affected | kernel: kernel: ksmbd: Unauthorized file access via improper access control evaluation |
| [CVE-2026-143400](https://security-tracker.debian.org/tracker/CVE-2026-143400) | linux-libc-dev | High | 継続 | affected | kernel: kernel: Privilege escalation via unchecked RX buffer length in virtio_net |
| [CVE-2026-144713](https://security-tracker.debian.org/tracker/CVE-2026-144713) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | High | 新規（12-22） | affected | krb5: krb5: Unauthorized access via improper auth_to_local principal matching |
| [CVE-2026-145989](https://security-tracker.debian.org/tracker/CVE-2026-145989) | linux-libc-dev | High | 新規（12-22） | affected | kernel: kernel: Data loss via improper writeback error handling in SMB client |
| [CVE-2026-146023](https://security-tracker.debian.org/tracker/CVE-2026-146023) | linux-libc-dev | High | 新規（12-22） | affected | kernel: kernel: Denial of Service via IPv6 route garbage collection lock contention |
| [CVE-2026-146025](https://security-tracker.debian.org/tracker/CVE-2026-146025) | linux-libc-dev | High | 新規（12-22） | affected | kernel: kernel: Denial of Service via invalid locking context in iSCSI target timeout handling |
| [CVE-2026-146101](https://security-tracker.debian.org/tracker/CVE-2026-146101) | linux-libc-dev | High | 新規（12-22） | affected | kernel: kernel: netfilter: Denial of Service via unbounded conntrack master chain depth |
| [CVE-2026-146115](https://security-tracker.debian.org/tracker/CVE-2026-146115) | linux-libc-dev | High | 新規（12-22） | affected | kernel: kernel: Denial of Service via race condition in xfrm device state flush |
| [CVE-2026-146151](https://security-tracker.debian.org/tracker/CVE-2026-146151) | linux-libc-dev | High | 新規（12-22） | affected | kernel: kernel: Denial of Service via use-after-free in XFRM state migration rollback |
| [CVE-2026-146163](https://security-tracker.debian.org/tracker/CVE-2026-146163) | linux-libc-dev | High | 新規（12-22） | affected | kernel: kernel: Denial of Service via use-after-free in Multipath TCP subflow context |
| [CVE-2026-146167](https://security-tracker.debian.org/tracker/CVE-2026-146167) | linux-libc-dev | High | 新規（12-22） | affected | kernel: kernel: Denial of Service via improper socket validation during timewait purge |
| [CVE-2026-146212](https://security-tracker.debian.org/tracker/CVE-2026-146212) | linux-libc-dev | High | 新規（12-22） | affected | kernel: kernel: Denial of Service via oversized NVMe zone append commands |
| [CVE-2026-146214](https://security-tracker.debian.org/tracker/CVE-2026-146214) | linux-libc-dev | High | 新規（12-22） | affected | kernel: kernel: Denial of Service via missing hostport validation in NVMe-oFC target |
| [CVE-2026-146838](https://security-tracker.debian.org/tracker/CVE-2026-146838) | libc-bin, libc-dev-bin, libc6, libc6-dev | High | 新規（12-22） | affected | glibc: glibc: Arbitrary code execution via buffer overflow in character conversion routines |
| [CVE-2026-154739](https://security-tracker.debian.org/tracker/CVE-2026-154739) | libsqlite3-0 | High | 新規（12-22） | affected | sqlite: SQLite: Arbitrary code execution via heap buffer overflow in FTS5 NEAR queries |
| [CVE-2026-154740](https://security-tracker.debian.org/tracker/CVE-2026-154740) | libsqlite3-0 | High | 新規（12-22） | affected | sqlite: sqlite: Arbitrary code execution via heap buffer overflow in FTS5 |

## 2026-12-16 の再評価（履歴、2026-12-17 承認）

**main の CI（container-security）の失敗の原因**: 週次の CI run [49375395314](https://github.com/tomohiroJin/devcontainer-ruby/actions/runs/49375395314)（2026-12-14）で、監査ゲートが次の 2 種類の理由で失敗していた。設計どおりの停止で、検査の不具合ではない。

- baseline の期限 **2026-12-04** の失効。残っていた既知の指摘はすべて「reviewed finding expired」になった。
- 新規・版変更: Debian の更新で linux-libc-dev が 6.12.117-1 → 6.12.121-1 に上がり、その全 CVE が別の識別子になった（Critical 1 件を含む）。Trivy DB の更新で libexpat1 の CVE-2026-137992 も追加された。

**この PR での対応**: まず修正で減らし、残りを再評価した。

- ベースイメージの digest 更新（Dependabot #16、`a4b3e62` → `ccc3afd`。Debian 13.7 → 13.8）と `apt-get upgrade` で、**74 entry（32 CVE）が解消**した。Kerberos ライブラリ 4 パッケージの 14 CVE（56 entry）、sudo の CVE-2026-96512、linux-libc-dev の 17 CVE など。
- GitHub CLI の公開バイナリ（2.107.0）にある golang.org/x/net v0.63.0 の High 2 件（CVE-2026-97044、CVE-2026-97047、v0.64.0 で修正済み）は、修正版があるため baseline に入れられない。gh をソースから x/net v0.64.0 でビルドして解消した（[露出評価](security-exposure.md)、[保守記録](maintenance.md)）。
- 残りは PR #21 の CI run [49849028223](https://github.com/tomohiroJin/devcontainer-ruby/actions/runs/49849028223) の Trivy **0.77.0** で、amd64 と arm64 とも **High 112 件 / Critical 3 件（68 CVE）**、すべて修正版なし（Debian の状態は `affected` 111 件、`fix_deferred` 4 件）。両アーキテクチャの検出は完全に一致した。全件を `Architectures: ["amd64", "arm64"]` 付きで [baseline](../security/container-baseline.json) に記録した。
  - 継続（前回と同じ識別子）: 61 entry。
  - 導入版の変更: linux-libc-dev 6.12.117-1 → 6.12.122-1 の 16 entry。
  - 新規（Trivy DB の追加）: 28 entry。linux-libc-dev 22 件（Critical 2 件を含む）、dpkg 系 3 件、libexpat1・libsqlite3-0・sudo（sudo_logsrvd）各 1 件。
  - この PR のパッケージ追加によるもの: openssh-client 6 件（**Critical 1 件**: CVE-2026-60002）、curl / libcurl4t64 4 件（libcurl3t64-gnutls と同じ 2 CVE）。
- Live Share 用に明示的に導入した libicu76・libkrb5-3・libgssapi-krb5-2 には High/Critical の指摘はない。
- gh をソースからビルドした後の CI run [49851162657](https://github.com/tomohiroJin/devcontainer-ruby/actions/runs/49851162657) で、両アーキテクチャとも検出は上記の OS パッケージ 115 件だけになり（gh の 2 件は消えた）、ゲートは `Reviewed: 115; blocking: 0` で成功した。

**2026-12-17（JST）にメンテナー（tomohiroJin）が PR #21 のレビューで承認した。** 対象は下記の 115 件（High 112、Critical 3、amd64 / arm64 共通）と期限 **2026-12-30**（2 週間、従来と同じ間隔）で、baseline の `approval` に記録した。Critical 3 件（linux-libc-dev 2 件、openssh-client 1 件）を含む。ゲートは `approval` を読まないため、承認の記録は baseline とこの文書で管理する。

**2026-12-17 の追加（承認済み）**: 上記の承認後、手動の CI run [49907147142](https://github.com/tomohiroJin/devcontainer-ruby/actions/runs/49907147142)（2026-12-16 21:17 UTC、Trivy 0.77.0）で、Trivy DB の更新により krb5 の [CVE-2026-137717](https://security-tracker.debian.org/tracker/CVE-2026-137717)（High、「krb5: Denial of Service via KDC stack exhaustion」、Debian の状態は `affected`、修正版なし）が libgssapi-krb5-2・libk5crypto3・libkrb5-3・libkrb5support0（1.21.3-5+deb13u2）に新規で検出され、ゲートが両アーキテクチャで止めた。メンテナー（tomohiroJin）が同日これを確認し、同じ期限（2026-12-30）で 4 entry の追加を承認した。baseline は計 119 entry（High 116、Critical 3）になった。下の表は 12-16 の再評価時点の 115 件で、この 4 件は含まない。

- このコンテナは KDC を動かさず Kerberos も未設定だが、未到達の根拠にはしない（[露出評価](security-exposure.md)）。4 パッケージは git と Live Share の前提で、削除できない。
- 同じ run では、baseline にある linux-libc-dev 6.12.122-1 の 15 entry が検出されなかった（検出は High 102、Critical 2）。当時は原因が未確認で、entry は期限の再評価まで残した。2026-12-22 の再評価で削除し、原因は 2026-12-23 に確認した（上記。導入版が修正済みだった）。

追跡: [Issue #20](https://github.com/tomohiroJin/devcontainer-ruby/issues/20)。担当: Repository メンテナー。

| CVE | パッケージ | 深刻度 | 区分 | Debian の状態 | 概要（Trivy DB の title） |
| --- | --- | --- | --- | --- | --- |
| [CVE-2013-7445](https://security-tracker.debian.org/tracker/CVE-2013-7445) | linux-libc-dev | High | 導入版の変更 | affected | kernel: memory exhaustion via crafted Graphics Execution Manager (GEM) objects |
| [CVE-2019-19449](https://security-tracker.debian.org/tracker/CVE-2019-19449) | linux-libc-dev | High | 導入版の変更 | affected | kernel: mounting a crafted f2fs filesystem image can lead to slab-out-of-bounds read access in f2fs_build_segment_manager in fs/f2fs/segment.c |
| [CVE-2019-19814](https://security-tracker.debian.org/tracker/CVE-2019-19814) | linux-libc-dev | High | 導入版の変更 | affected | kernel: out-of-bounds write in __remove_dirty_segment in fs/f2fs/segment.c |
| [CVE-2021-3847](https://security-tracker.debian.org/tracker/CVE-2021-3847) | linux-libc-dev | High | 導入版の変更 | affected | kernel: low-privileged user privileges escalation |
| [CVE-2021-3864](https://security-tracker.debian.org/tracker/CVE-2021-3864) | linux-libc-dev | High | 導入版の変更 | affected | kernel: descendant's dumpable setting with certain SUID binaries |
| [CVE-2024-21803](https://security-tracker.debian.org/tracker/CVE-2024-21803) | linux-libc-dev | High | 導入版の変更 | affected | kernel: bluetooth: use-after-free vulnerability in af_bluetooth.c |
| [CVE-2024-58015](https://security-tracker.debian.org/tracker/CVE-2024-58015) | linux-libc-dev | High | 導入版の変更 | affected | kernel: wifi: ath12k: Fix for out-of bound access error |
| [CVE-2025-69720](https://security-tracker.debian.org/tracker/CVE-2025-69720) | libtinfo6, ncurses-base, ncurses-bin | High | 継続 | affected | ncurses: ncurses: Buffer overflow vulnerability may lead to arbitrary code execution. |
| [CVE-2026-0004](https://security-tracker.debian.org/tracker/CVE-2026-0004) | linux-libc-dev | High | 導入版の変更 | affected | A transient execution vulnerability in some AMD processors may allow a ... |
| [CVE-2026-8458](https://security-tracker.debian.org/tracker/CVE-2026-8458) | curl, libcurl3t64-gnutls, libcurl4t64 | High | 継続、追加パッケージ | affected | curl: libcurl: Unauthorized connection reuse due to a logical error |
| [CVE-2026-9538](https://security-tracker.debian.org/tracker/CVE-2026-9538) | libperl5.40, perl, perl-base, perl-modules-5.40 | High | 継続 | fix_deferred | perl-Archive-Tar: perl-Archive-Tar: Denial of Service via crafted tar header with large entry size |
| [CVE-2026-12064](https://security-tracker.debian.org/tracker/CVE-2026-12064) | curl, libcurl3t64-gnutls, libcurl4t64 | High | 継続、追加パッケージ | affected | curl: curl: SSH host verification bypass when using schemeless URLs with SFTP/SCP |
| [CVE-2026-16742](https://security-tracker.debian.org/tracker/CVE-2026-16742) | libsystemd0, libudev1 | High | 継続 | affected | systemd: systemd-homed: Local privilege escalation via missing home-record signature verification |
| [CVE-2026-23102](https://security-tracker.debian.org/tracker/CVE-2026-23102) | linux-libc-dev | High | 導入版の変更 | affected | kernel: Linux kernel: Denial of Service due to incorrect SVE context restoration |
| [CVE-2026-31568](https://security-tracker.debian.org/tracker/CVE-2026-31568) | linux-libc-dev | High | 導入版の変更 | affected | kernel: s390/mm: Add missing secure storage access fixups for donated memory |
| [CVE-2026-46279](https://security-tracker.debian.org/tracker/CVE-2026-46279) | linux-libc-dev | High | 導入版の変更 | affected | kernel: mm/alloc_tag: clear codetag for pages allocated before page_ext initialization |
| [CVE-2026-54369](https://security-tracker.debian.org/tracker/CVE-2026-54369) | libacl1 | High | 継続 | affected | acl: Symlink traversal privilege escalation via libacl functions |
| [CVE-2026-59999](https://security-tracker.debian.org/tracker/CVE-2026-59999) | openssh-client | High | 追加パッケージ | affected | openssh: OpenSSH sshd: Security bypass due to incorrect handling of forwarding and tunneling options |
| [CVE-2026-60000](https://security-tracker.debian.org/tracker/CVE-2026-60000) | openssh-client | High | 追加パッケージ | affected | openssh: OpenSSH: Denial of Service via excessive GSSAPI authentication attempts |
| [CVE-2026-60002](https://security-tracker.debian.org/tracker/CVE-2026-60002) | openssh-client | Critical | 追加パッケージ | affected | openssh: OpenSSH: Use-after-free vulnerability during host key re-exchange on the client side |
| [CVE-2026-72042](https://security-tracker.debian.org/tracker/CVE-2026-72042) | linux-libc-dev | High | 導入版の変更 | affected | kernel: ipmi: Fix user refcount underflow in event delivery |
| [CVE-2026-76642](https://security-tracker.debian.org/tracker/CVE-2026-76642) | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | High | 継続 | affected | util-linux: util-linux: failed external mount helper still runs privileged X-mount post-hooks |
| [CVE-2026-78408](https://security-tracker.debian.org/tracker/CVE-2026-78408) | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | High | 継続 | affected | util-linux: util-linux: nsenter --join-cgroup leaks root cgroup migration authority |
| [CVE-2026-78409](https://security-tracker.debian.org/tracker/CVE-2026-78409) | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | High | 継続 | affected | util-linux: util-linux: X-mount.subdir detached-tree resolution can escape via intermediate symlinks |
| [CVE-2026-78410](https://security-tracker.debian.org/tracker/CVE-2026-78410) | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | High | 継続 | affected | util-linux: util-linux: restricted bind mounts do not pin the source, allowing X-mount.owner/group/mode redirection |
| [CVE-2026-89675](https://security-tracker.debian.org/tracker/CVE-2026-89675) | linux-libc-dev | High | 導入版の変更 | affected | kernel: nfsd: fix UAF in async copy cancel and shutdown |
| [CVE-2026-90315](https://security-tracker.debian.org/tracker/CVE-2026-90315) | linux-libc-dev | High | 導入版の変更 | affected | kernel: PCI/sysfs: Add lockdown checks to legacy I/O and memory handlers |
| [CVE-2026-91094](https://security-tracker.debian.org/tracker/CVE-2026-91094) | dpkg, dpkg-dev, libdpkg-perl | High | 新規（DB 追加） | affected | dpkg: dpkg: Arbitrary file modification or deletion via symlink traversal in quilt packages |
| [CVE-2026-98118](https://security-tracker.debian.org/tracker/CVE-2026-98118) | linux-libc-dev | High | 導入版の変更 | affected | kernel: netfs: Fix readahead synchronisation issues by loading all folios upfront |
| [CVE-2026-98364](https://security-tracker.debian.org/tracker/CVE-2026-98364) | linux-libc-dev | High | 導入版の変更 | affected | kernel: xfrm: hold net_device reference under RCU in bundle creation |
| [CVE-2026-105437](https://security-tracker.debian.org/tracker/CVE-2026-105437) | git, git-man | High | 継続 | affected | git: git: Heap corruption via integer overflow in merge size calculations |
| [CVE-2026-106553](https://security-tracker.debian.org/tracker/CVE-2026-106553) | openssh-client | High | 追加パッケージ | affected | openssh: OpenSSH: Credential disclosure via failed GSSAPI authentication |
| [CVE-2026-106555](https://security-tracker.debian.org/tracker/CVE-2026-106555) | openssh-client | High | 追加パッケージ | affected | openssh: OpenSSH: Information disclosure via GSSAPI authentication state persistence |
| [CVE-2026-106583](https://security-tracker.debian.org/tracker/CVE-2026-106583) | openssh-client | High | 追加パッケージ | affected | openssh: openssh: Command injection via unvalidated command-line username |
| [CVE-2026-111760](https://security-tracker.debian.org/tracker/CVE-2026-111760) | git, git-man | High | 継続 | affected | git: Git: Arbitrary code execution via unsafe submodule metadata during recursive clones |
| [CVE-2026-113351](https://security-tracker.debian.org/tracker/CVE-2026-113351) | libexpat1 | High | 継続 | affected | expat: expat: Denial of Service via improper memory tracking in XML_ParserReset |
| [CVE-2026-114466](https://security-tracker.debian.org/tracker/CVE-2026-114466) | git, git-man | High | 継続 | affected | git: git: Arbitrary file system access via fast-import features |
| [CVE-2026-115506](https://security-tracker.debian.org/tracker/CVE-2026-115506) | libexpat1 | High | 継続 | affected | expat: expat: Denial of Service via delayed entity amplification detection |
| [CVE-2026-117610](https://security-tracker.debian.org/tracker/CVE-2026-117610) | libexpat1 | High | 継続 | affected | expat: expat: Denial of Service via NULL pointer dereference in external entity parsing |
| [CVE-2026-118370](https://security-tracker.debian.org/tracker/CVE-2026-118370) | libexpat1 | High | 継続 | affected | expat: expat: Denial of Service via integer overflow during XML attribute parsing |
| [CVE-2026-119373](https://security-tracker.debian.org/tracker/CVE-2026-119373) | libsqlite3-0 | High | 継続 | affected | sqlite: sqlite: Denial of service via heap-based buffer overflow in FTS5 |
| [CVE-2026-119374](https://security-tracker.debian.org/tracker/CVE-2026-119374) | libsqlite3-0 | High | 継続 | affected | sqlite: sqlite: Arbitrary code execution via corrupted FTS5 index |
| [CVE-2026-119379](https://security-tracker.debian.org/tracker/CVE-2026-119379) | libsqlite3-0 | High | 継続 | affected | sqlite: sqlite: Arbitrary code execution via crafted session changesets |
| [CVE-2026-119586](https://security-tracker.debian.org/tracker/CVE-2026-119586) | libsqlite3-0 | High | 新規（DB 追加） | affected | sqlite: sqlite: Arbitrary command execution via .recover command |
| [CVE-2026-137992](https://security-tracker.debian.org/tracker/CVE-2026-137992) | libexpat1 | High | 新規（DB 追加） | affected | expat: expat: Denial of Service via duplicate XML attribute declarations |
| [CVE-2026-139082](https://security-tracker.debian.org/tracker/CVE-2026-139082) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Denial of Service via race condition in Bluetooth L2CAP |
| [CVE-2026-139120](https://security-tracker.debian.org/tracker/CVE-2026-139120) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: arbitrary code execution via race condition in blk-mq queue initialization |
| [CVE-2026-139706](https://security-tracker.debian.org/tracker/CVE-2026-139706) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Denial of Service via integer underflow in rsassa_pkcs1_sign |
| [CVE-2026-139738](https://security-tracker.debian.org/tracker/CVE-2026-139738) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: ath12k: Denial of Service via improper DMA unmapping |
| [CVE-2026-139795](https://security-tracker.debian.org/tracker/CVE-2026-139795) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: mana: Denial of Service via unhandled throttled event notifications |
| [CVE-2026-142930](https://security-tracker.debian.org/tracker/CVE-2026-142930) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Use-after-free via stale pointer access in ath12k Wi-Fi driver |
| [CVE-2026-143060](https://security-tracker.debian.org/tracker/CVE-2026-143060) | linux-libc-dev | Critical | 新規（DB 追加） | affected | kernel: kernel: ksmbd: Unauthorized file access via improper access control evaluation |
| [CVE-2026-143188](https://security-tracker.debian.org/tracker/CVE-2026-143188) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Denial of Service via continuous stream of empty TLS records |
| [CVE-2026-143230](https://security-tracker.debian.org/tracker/CVE-2026-143230) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Denial of Service via NULL pointer dereference in ice driver XDP handling |
| [CVE-2026-143240](https://security-tracker.debian.org/tracker/CVE-2026-143240) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Denial of Service via unthrottled TCP receive queue processing |
| [CVE-2026-143286](https://security-tracker.debian.org/tracker/CVE-2026-143286) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Authentication bypass in NVMe target via host key update failure |
| [CVE-2026-143400](https://security-tracker.debian.org/tracker/CVE-2026-143400) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Privilege escalation via unchecked RX buffer length in virtio_net |
| [CVE-2026-143470](https://security-tracker.debian.org/tracker/CVE-2026-143470) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Denial of Service via recursive connection expiration in IPVS |
| [CVE-2026-143471](https://security-tracker.debian.org/tracker/CVE-2026-143471) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Denial of service in IPVS via race condition during connection deletion |
| [CVE-2026-143483](https://security-tracker.debian.org/tracker/CVE-2026-143483) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Use-after-free via race condition in ALSA timer subsystem |
| [CVE-2026-143506](https://security-tracker.debian.org/tracker/CVE-2026-143506) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Use-after-free vulnerability via invalid SMB write response length |
| [CVE-2026-143579](https://security-tracker.debian.org/tracker/CVE-2026-143579) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Denial of Service via out-of-bounds read in IPv6 extension header handling |
| [CVE-2026-143633](https://security-tracker.debian.org/tracker/CVE-2026-143633) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Memory corruption via missing backup buffer size validation in vmwgfx driver |
| [CVE-2026-143661](https://security-tracker.debian.org/tracker/CVE-2026-143661) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Use-after-free vulnerability in DRM GPU scheduler via race condition during entity teardown |
| [CVE-2026-143763](https://security-tracker.debian.org/tracker/CVE-2026-143763) | linux-libc-dev | High | 新規（DB 追加） | affected | kernel: kernel: Denial of Service via use-after-free in Bluetooth subsystem |
| [CVE-2026-145924](https://security-tracker.debian.org/tracker/CVE-2026-145924) | linux-libc-dev | Critical | 新規（DB 追加） | affected | In the Linux kernel, the following vulnerability has been resolved:  x ... |
| [CVE-2026-145925](https://security-tracker.debian.org/tracker/CVE-2026-145925) | linux-libc-dev | High | 新規（DB 追加） | affected | In the Linux kernel, the following vulnerability has been resolved:  x ... |
| [CVE-2026-150135](https://security-tracker.debian.org/tracker/CVE-2026-150135) | sudo | High | 新規（DB 追加） | affected | sudo: sudo: Denial of Service via NULL pointer dereference in sudo_logsrvd |


## 2026-11-21 の追加（履歴）

main への push で走った CI run [44872905051](https://github.com/tomohiroJin/devcontainer-ruby/actions/runs/44872905051) で、監査ゲートが linux-libc-dev 6.12.117-1 の High を 14 件、新規として検出した。
- 前回 PR の最終実行（04:27 UTC）から main の実行（05:54 UTC）の間に Trivy DB が更新され、2026-11-20 公開のカーネル CVE が追加されたもの。イメージの内容は変わっていない（パッケージ数 164、Debian 13.7）。
- 14 件とも修正版は出ていない。Trivy DB（2026-11-21T01:10Z 更新、Debian Security Tracker 由来）での Debian の状態は 14 件とも `affected`。記録: [recheck.json](audit-2026-11-21/recheck.json)。この照合は CI と同じ系統の DB による状態の付記で、独立した証拠ではない。
- いずれもカーネル本体（iommufd、SCTP、MPTCP、XFS、GUP-fast など）の不具合。このイメージに入っているのはビルド用の UAPI ヘッダだけで、実行中のカーネルはホスト（WSL / Docker Desktop、CI ランナー）のもの。カーネル本体の修正はホスト側の更新で取り込む必要があり、コンテナの再ビルドでは解消しない。ヘッダは新しくコンパイルするプログラムに影響し得るため、無影響とは断定しない。
- 14 件を baseline に追加した。合計は High **151 件（68 CVE）**、Critical 0 件、修正版の提供 0 件。期限は 2026-12-04 のまま。

**2026-11-21 にメンテナー（tomohiroJin）が PR #13 のレビューで承認した。** 11-20 の再評価と追加分を合わせた 151 件、および期限 2026-12-04 が対象（baseline の `approval` に記録）。ゲートはこの欄を判定しないため、新規・変更・修正版の提供・期限切れは引き続き失敗する。

## 2026-11-20 の再評価（履歴）

対象: PR の CI run [44761714650](https://github.com/tomohiroJin/devcontainer-ruby/actions/runs/44761714650)（失敗、期限切れ）と [44762695742](https://github.com/tomohiroJin/devcontainer-ruby/actions/runs/44762695742)（baseline 更新後）。`ruby:4.0.10-slim-trixie` ベース、イメージ config digest `sha256:98aeab17de98e1562cdc2a918990dba7395e094cc37652864039826ff67928d4`、Debian 13.7、パッケージ 164、Trivy 0.76.2。Critical **0 件**、High **137 件（54 CVE）**。修正バージョンが DB に掲載されている指摘は **0 件**（ゲート出力に `fixed-in=` なし）。全件の識別子は [baseline](../security/container-baseline.json) に、生の Trivy JSON は両 run の `ruby-container-audit` artifact（GitHub の保持期間 90 日）にある。この作業環境からは artifact ストレージに到達できなかったため、ゲートのログに出力された Class/Type/CVE/パッケージ/導入版/深刻度から baseline を作成した。

**Trivy DB による CVE 別の状態の付記**: baseline のパッケージ/版 30 組から SBOM（[baseline-packages.cdx.json](audit-2026-11-20/baseline-packages.cdx.json)）を作り、Trivy 0.76.2 と DB（2026-11-20T13:11Z 更新、データソース: Debian Security Tracker）で照合した。結果は [recheck.json](audit-2026-11-20/recheck.json)。入力が baseline のパッケージ/版で、DB も CI と同じ Trivy 0.76.2・同日版のため、137 件の一致はほぼ自明であり独立した証拠ではない。新たに得た情報は CVE ごとの状態で、修正版は 0 件、Debian の状態は `affected` 133 件、`fix_deferred` 4 件（perl 系の CVE-2026-9538。Debian が修正を延期）。security-tracker.debian.org の Web ページはこの環境から到達できず、直接は閲覧していない。

- 解消（7 CVE）: linux-libc-dev の CVE-2025-40025、CVE-2026-98466、CVE-2026-98715、CVE-2026-98853、CVE-2026-98999、CVE-2026-99109（6.12.115-2 → 6.12.117-1 で消滅）、zlib1g の CVE-2026-76844。
- 11-20 に追加された CVE（24 件）: git/git-man 3 件、Kerberos ライブラリ（libgssapi-krb5-2、libk5crypto3、libkrb5-3、libkrb5support0）14 件、libexpat1 1 件、libsqlite3-0 2 件、linux-libc-dev 4 件。いずれも修正版未提供。**パッケージ自体は 11-05 のイメージにも同じ版で含まれており**（Trivy の `pkg_num=164` は両 run で同じ、Dockerfile の apt 行も不変）、Trivy DB の更新で新たに CVE が付いたもの。Ruby 4.0.10 への更新が原因ではない。
- 継続（30 CVE）: 11-05 と同じパッケージ・導入版・深刻度。linux-libc-dev は導入版が変わったため entry を作り直した。

追跡: [Issue #10](https://github.com/tomohiroJin/devcontainer-ruby/issues/10)。担当: Repository メンテナー。次回確認期限: **2026-12-04**（2 週間。12-05 の手動見直しの前日）。この再評価と期限の再設定は、2026-11-21 にメンテナーが PR #13 で承認した（上記）。修正完了まで Issue の完了条件は未充足として扱う。CVE が追加されたパッケージ（git/git-man、Kerberos ライブラリ）の露出評価は [露出評価](security-exposure.md) に追記した。

開発コンテナとして使い、外部へサービスを公開しない。未知の Repository や入力を実行しない。これは全 CVE の回避を保証する措置ではない。Git/sudo/build-essential は開発機能に必要なため保持した。

| CVE | パッケージ | 区分 | Debian の状態 | 概要（Trivy DB の title） |
| --- | --- | --- | --- | --- |
| [CVE-2013-7445](https://security-tracker.debian.org/tracker/CVE-2013-7445) | linux-libc-dev | 継続 | affected | kernel: memory exhaustion via crafted Graphics Execution Manager (GEM) objects |
| [CVE-2019-19449](https://security-tracker.debian.org/tracker/CVE-2019-19449) | linux-libc-dev | 継続 | affected | kernel: mounting a crafted f2fs filesystem image can lead to slab-out-of-bounds read access in f2fs_build_segment_manager in fs/f2fs/segment.c |
| [CVE-2019-19814](https://security-tracker.debian.org/tracker/CVE-2019-19814) | linux-libc-dev | 継続 | affected | kernel: out-of-bounds write in __remove_dirty_segment in fs/f2fs/segment.c |
| [CVE-2021-3847](https://security-tracker.debian.org/tracker/CVE-2021-3847) | linux-libc-dev | 継続 | affected | kernel: low-privileged user privileges escalation |
| [CVE-2021-3864](https://security-tracker.debian.org/tracker/CVE-2021-3864) | linux-libc-dev | 継続 | affected | kernel: descendant's dumpable setting with certain SUID binaries |
| [CVE-2024-21803](https://security-tracker.debian.org/tracker/CVE-2024-21803) | linux-libc-dev | 継続 | affected | kernel: bluetooth: use-after-free vulnerability in af_bluetooth.c |
| [CVE-2024-21963](https://security-tracker.debian.org/tracker/CVE-2024-21963) | linux-libc-dev | 11-20 に DB 追加 | affected | An out-of-bounds read vulnerability in the IOMMU could allow a malicio ... |
| [CVE-2024-58015](https://security-tracker.debian.org/tracker/CVE-2024-58015) | linux-libc-dev | 継続 | affected | kernel: wifi: ath12k: Fix for out-of bound access error |
| [CVE-2025-69720](https://security-tracker.debian.org/tracker/CVE-2025-69720) | libtinfo6, ncurses-base, ncurses-bin | 継続 | affected | ncurses: ncurses: Buffer overflow vulnerability may lead to arbitrary code execution. |
| [CVE-2026-0004](https://security-tracker.debian.org/tracker/CVE-2026-0004) | linux-libc-dev | 11-20 に DB 追加 | affected | A transient execution vulnerability in some AMD processors may allow a ... |
| [CVE-2026-8458](https://security-tracker.debian.org/tracker/CVE-2026-8458) | libcurl3t64-gnutls | 継続 | affected | curl: libcurl: Unauthorized connection reuse due to a logical error |
| [CVE-2026-9538](https://security-tracker.debian.org/tracker/CVE-2026-9538) | libperl5.40, perl, perl-base, perl-modules-5.40 | 継続 | fix_deferred | perl-Archive-Tar: perl-Archive-Tar: Denial of Service via crafted tar header with large entry size |
| [CVE-2026-12064](https://security-tracker.debian.org/tracker/CVE-2026-12064) | libcurl3t64-gnutls | 継続 | affected | curl: curl: SSH host verification bypass when using schemeless URLs with SFTP/SCP |
| [CVE-2026-16742](https://security-tracker.debian.org/tracker/CVE-2026-16742) | libsystemd0, libudev1 | 継続 | affected | systemd: systemd-homed: Local privilege escalation via missing home-record signature verification |
| [CVE-2026-23102](https://security-tracker.debian.org/tracker/CVE-2026-23102) | linux-libc-dev | 継続 | affected | kernel: Linux kernel: Denial of Service due to incorrect SVE context restoration |
| [CVE-2026-31568](https://security-tracker.debian.org/tracker/CVE-2026-31568) | linux-libc-dev | 継続 | affected | kernel: s390/mm: Add missing secure storage access fixups for donated memory |
| [CVE-2026-46279](https://security-tracker.debian.org/tracker/CVE-2026-46279) | linux-libc-dev | 継続 | affected | kernel: mm/alloc_tag: clear codetag for pages allocated before page_ext initialization |
| [CVE-2026-54369](https://security-tracker.debian.org/tracker/CVE-2026-54369) | libacl1 | 継続 | affected | acl: Symlink traversal privilege escalation via libacl functions |
| [CVE-2026-71199](https://security-tracker.debian.org/tracker/CVE-2026-71199) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | 11-20 に DB 追加 | affected | krb5: Alteration of authentication indicators in CAMMAC container |
| [CVE-2026-71200](https://security-tracker.debian.org/tracker/CVE-2026-71200) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | 11-20 に DB 追加 | affected | krb5: Unauthenticated KDC NULL pointer dereference KDC DoS via crafted PKINIT pre-auth request |
| [CVE-2026-72042](https://security-tracker.debian.org/tracker/CVE-2026-72042) | linux-libc-dev | 継続 | affected | kernel: ipmi: Fix user refcount underflow in event delivery |
| [CVE-2026-76642](https://security-tracker.debian.org/tracker/CVE-2026-76642) | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | 継続 | affected | util-linux: util-linux: failed external mount helper still runs privileged X-mount post-hooks |
| [CVE-2026-78408](https://security-tracker.debian.org/tracker/CVE-2026-78408) | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | 継続 | affected | util-linux: util-linux: nsenter --join-cgroup leaks root cgroup migration authority |
| [CVE-2026-78409](https://security-tracker.debian.org/tracker/CVE-2026-78409) | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | 継続 | affected | util-linux: util-linux: X-mount.subdir detached-tree resolution can escape via intermediate symlinks |
| [CVE-2026-78410](https://security-tracker.debian.org/tracker/CVE-2026-78410) | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | 継続 | affected | util-linux: util-linux: restricted bind mounts do not pin the source, allowing X-mount.owner/group/mode redirection |
| [CVE-2026-89675](https://security-tracker.debian.org/tracker/CVE-2026-89675) | linux-libc-dev | 継続 | affected | kernel: nfsd: fix UAF in async copy cancel and shutdown |
| [CVE-2026-90315](https://security-tracker.debian.org/tracker/CVE-2026-90315) | linux-libc-dev | 継続 | affected | kernel: PCI/sysfs: Add lockdown checks to legacy I/O and memory handlers |
| [CVE-2026-96512](https://security-tracker.debian.org/tracker/CVE-2026-96512) | sudo | 継続 | affected | sudo: sudo: TZ environment variable allows bypass of NOTBEFORE/NOTAFTER time-based authorization |
| [CVE-2026-98118](https://security-tracker.debian.org/tracker/CVE-2026-98118) | linux-libc-dev | 継続 | affected | kernel: netfs: Fix readahead synchronisation issues by loading all folios upfront |
| [CVE-2026-98364](https://security-tracker.debian.org/tracker/CVE-2026-98364) | linux-libc-dev | 継続 | affected | kernel: xfrm: hold net_device reference under RCU in bundle creation |
| [CVE-2026-99272](https://security-tracker.debian.org/tracker/CVE-2026-99272) | linux-libc-dev | 11-20 に DB 追加 | affected | kernel: kernel: out-of-bounds read in SMB client via crafted read response |
| [CVE-2026-99387](https://security-tracker.debian.org/tracker/CVE-2026-99387) | linux-libc-dev | 11-20 に DB 追加 | affected | kernel: kernel: Information disclosure via out-of-bounds read in SMB client |
| [CVE-2026-105437](https://security-tracker.debian.org/tracker/CVE-2026-105437) | git, git-man | 11-20 に DB 追加 | affected | git: git: Heap corruption via integer overflow in merge size calculations |
| [CVE-2026-107364](https://security-tracker.debian.org/tracker/CVE-2026-107364) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | 11-20 に DB 追加 | affected | krb5: Unauthenticated KDC DoS based on ASN.1 decoder read overrun |
| [CVE-2026-111760](https://security-tracker.debian.org/tracker/CVE-2026-111760) | git, git-man | 11-20 に DB 追加 | affected | git: Git: Arbitrary code execution via unsafe submodule metadata during recursive clones |
| [CVE-2026-112315](https://security-tracker.debian.org/tracker/CVE-2026-112315) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | 11-20 に DB 追加 | affected | krb5: MIT krb5 kadmind unauthenticated memory leak DoS in RPCSEC_GSS buffer decode failure |
| [CVE-2026-112316](https://security-tracker.debian.org/tracker/CVE-2026-112316) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | 11-20 に DB 追加 | affected | krb5: MIT krb5 kadmind authenticated memory leak DoS in xdr_krb5_tl_data() decode failure |
| [CVE-2026-112317](https://security-tracker.debian.org/tracker/CVE-2026-112317) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | 11-20 に DB 追加 | affected | krb5: MIT krb5 KDC unauthenticated memory leak DoS in KDB keytab key decryption error path |
| [CVE-2026-112318](https://security-tracker.debian.org/tracker/CVE-2026-112318) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | 11-20 に DB 追加 | affected | krb5: MIT krb5 kadmind authenticated DoS exploiting dereference of null policy name pointers |
| [CVE-2026-112319](https://security-tracker.debian.org/tracker/CVE-2026-112319) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | 11-20 に DB 追加 | affected | krb5: MIT krb5 kadmind authenticated memory exhaustion DoS via unbounded RPC XDR allocation |
| [CVE-2026-112320](https://security-tracker.debian.org/tracker/CVE-2026-112320) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | 11-20 に DB 追加 | affected | krb5: MIT krb5 kadmind unauthenticated memory leak DoS via GSS-RPC auth flavor switching |
| [CVE-2026-112321](https://security-tracker.debian.org/tracker/CVE-2026-112321) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | 11-20 に DB 追加 | affected | krb5: MIT krb5 kadmind unauthenticated memory leak DoS via AUTH_GSSAPI_INIT error paths |
| [CVE-2026-112322](https://security-tracker.debian.org/tracker/CVE-2026-112322) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | 11-20 に DB 追加 | affected | krb5: MIT krb5 kadmind unauthenticated CPU DoS via AUTH_GSSAPI client states cleanup |
| [CVE-2026-112323](https://security-tracker.debian.org/tracker/CVE-2026-112323) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | 11-20 に DB 追加 | affected | krb5: MIT krb5 kadmind unauthenticated memory exhaustion via failed AUTH_GSSAPI_INIT requests |
| [CVE-2026-113351](https://security-tracker.debian.org/tracker/CVE-2026-113351) | libexpat1 | 継続 | affected | expat: expat: Denial of Service via improper memory tracking in XML_ParserReset |
| [CVE-2026-114466](https://security-tracker.debian.org/tracker/CVE-2026-114466) | git, git-man | 11-20 に DB 追加 | affected | git: git: Arbitrary file system access via fast-import features |
| [CVE-2026-115506](https://security-tracker.debian.org/tracker/CVE-2026-115506) | libexpat1 | 11-20 に DB 追加 | affected | expat: expat: Denial of Service via delayed entity amplification detection |
| [CVE-2026-117610](https://security-tracker.debian.org/tracker/CVE-2026-117610) | libexpat1 | 継続 | affected | expat: expat: Denial of Service via NULL pointer dereference in external entity parsing |
| [CVE-2026-118370](https://security-tracker.debian.org/tracker/CVE-2026-118370) | libexpat1 | 継続 | affected | expat: expat: Denial of Service via integer overflow during XML attribute parsing |
| [CVE-2026-118380](https://security-tracker.debian.org/tracker/CVE-2026-118380) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | 11-20 に DB 追加 | affected | krb5: kadmind: request alteration and protected information disclosure |
| [CVE-2026-119079](https://security-tracker.debian.org/tracker/CVE-2026-119079) | libgssapi-krb5-2, libk5crypto3, libkrb5-3, libkrb5support0 | 11-20 に DB 追加 | affected | krb5: MIT krb5 KDC unauthenticated CPU DoS via quadratic ASN.1 SEQUENCE OF decoding |
| [CVE-2026-119373](https://security-tracker.debian.org/tracker/CVE-2026-119373) | libsqlite3-0 | 継続 | affected | sqlite: sqlite: Denial of service via heap-based buffer overflow in FTS5 |
| [CVE-2026-119374](https://security-tracker.debian.org/tracker/CVE-2026-119374) | libsqlite3-0 | 11-20 に DB 追加 | affected | sqlite: sqlite: Arbitrary code execution via corrupted FTS5 index |
| [CVE-2026-119379](https://security-tracker.debian.org/tracker/CVE-2026-119379) | libsqlite3-0 | 11-20 に DB 追加 | affected | sqlite: sqlite: Arbitrary code execution via crafted session changesets |
| [CVE-2026-99568](https://security-tracker.debian.org/tracker/CVE-2026-99568) | linux-libc-dev | 11-21 に DB 追加 | affected | kernel: kernel: out-of-bounds memory write in iommufd via missing bounds check in IOVA bitmap |
| [CVE-2026-99583](https://security-tracker.debian.org/tracker/CVE-2026-99583) | linux-libc-dev | 11-21 に DB 追加 | affected | kernel: kernel: Denial of Service via use-after-free in SCTP socket migration |
| [CVE-2026-99590](https://security-tracker.debian.org/tracker/CVE-2026-99590) | linux-libc-dev | 11-21 に DB 追加 | affected | kernel: kernel: Ceph: out-of-bounds write via oversized inline data |
| [CVE-2026-99591](https://security-tracker.debian.org/tracker/CVE-2026-99591) | linux-libc-dev | 11-21 に DB 追加 | affected | kernel: kernel: hypervisor memory corruption via AMD IOMMU device table out-of-bounds read |
| [CVE-2026-99634](https://security-tracker.debian.org/tracker/CVE-2026-99634) | linux-libc-dev | 11-21 に DB 追加 | affected | kernel: kernel: Use-after-free in MPTCP via TCP Fast Open on MP_JOIN subflows |
| [CVE-2026-99636](https://security-tracker.debian.org/tracker/CVE-2026-99636) | linux-libc-dev | 11-21 に DB 追加 | affected | kernel: kernel: Denial of Service via negative TCP header offset |
| [CVE-2026-99659](https://security-tracker.debian.org/tracker/CVE-2026-99659) | linux-libc-dev | 11-21 に DB 追加 | affected | kernel: kernel: Memory corruption via integer truncation during TLB range flushing |
| [CVE-2026-99661](https://security-tracker.debian.org/tracker/CVE-2026-99661) | linux-libc-dev | 11-21 に DB 追加 | affected | kernel: kernel: Memory corruption via integer overflow in GUP-fast |
| [CVE-2026-99662](https://security-tracker.debian.org/tracker/CVE-2026-99662) | linux-libc-dev | 11-21 に DB 追加 | affected | kernel: kernel: Out-of-bounds write in GUP-fast via zero page count |
| [CVE-2026-99677](https://security-tracker.debian.org/tracker/CVE-2026-99677) | linux-libc-dev | 11-21 に DB 追加 | affected | kernel: kernel: XFS: information disclosure via improper pNFS layout range validation |
| [CVE-2026-99679](https://security-tracker.debian.org/tracker/CVE-2026-99679) | linux-libc-dev | 11-21 に DB 追加 | affected | kernel: kernel: xfs: Denial of Service via invalid pNFS LAYOUTCOMMIT range |
| [CVE-2026-99707](https://security-tracker.debian.org/tracker/CVE-2026-99707) | linux-libc-dev | 11-21 に DB 追加 | affected | kernel: kernel: privilege escalation via missing TLB flush in khugepaged |
| [CVE-2026-99754](https://security-tracker.debian.org/tracker/CVE-2026-99754) | linux-libc-dev | 11-21 に DB 追加 | affected | kernel: kernel: Denial of Service via unterminated iSCSI session identifier |
| [CVE-2026-99758](https://security-tracker.debian.org/tracker/CVE-2026-99758) | linux-libc-dev | 11-21 に DB 追加 | affected | kernel: kernel: sctp: Denial of Service via missing chunk padding check in sctp_init_cause() |

## 2026-11-05 の記録（履歴）

検査日 2026-11-05 / Trivy 0.76.2 / Debian 13.7 / `ruby:4.0.9-slim-trixie`。Critical 0 件、High 75 件（37 CVE）、修正版の提供 0 件。生の結果は [container-audit.json](container-audit.json)。元の MCR イメージの 451 件から削減し、修正可能だった JSON の Critical を解消した。期限 2026-11-12 に失効し、上記の再評価で置き換えた。
