# syntax=docker/dockerfile:1

# GitHub CLI, built from the source of the official release with one change:
# golang.org/x/net is raised from v0.63.0 to v0.64.0. The released gh 2.107.0
# binary (latest on 2026-12-16) contains x/net v0.63.0 with two High findings
# fixed in v0.64.0 (CVE-2026-97044, CVE-2026-97047). The audit gate blocks any
# finding that has a fix, and gh's trunk already uses v0.64.0. Once a gh release
# ships x/net >= v0.64.0, return to GitHub's signed apt repository (see
# docs/maintenance.md) and drop this stage.
# The tag is checked against its commit, and go.sum (verified against the Go
# checksum database) pins every module.
FROM golang:1.27.5-trixie@sha256:0927a69e8e51ee2a7c8a9eebd81faf0dc9b363f3192a7e84f8c9b41635565f3c AS gh-build
ARG GH_VERSION=2.107.0
ARG GH_COMMIT=402901daf95f1035868ff9b3ca73ed4e5a9c9e5c
ARG GH_XNET_VERSION=v0.64.0
RUN --mount=type=secret,id=proxy_ca \
    if [ -f /run/secrets/proxy_ca ]; then export SSL_CERT_FILE=/run/secrets/proxy_ca GIT_SSL_CAINFO=/run/secrets/proxy_ca; fi; \
    git clone --quiet --depth 1 --branch "v$GH_VERSION" https://github.com/cli/cli /src/gh \
    && cd /src/gh \
    && test "$(git rev-parse HEAD)" = "$GH_COMMIT" \
    && go get "golang.org/x/net@$GH_XNET_VERSION" \
    && go mod tidy \
    && test "$(git diff --name-only | tr '\n' ' ')" = "go.mod go.sum " \
    && CGO_ENABLED=0 go build -trimpath \
        -ldflags "-s -w -X github.com/cli/cli/v2/internal/build.Version=$GH_VERSION" \
        -o /out/gh ./cmd/gh \
    && /out/gh --version \
    && go version -m /out/gh | grep -Eq "golang.org/x/net[[:space:]]+$GH_XNET_VERSION[[:space:]]"

FROM ruby:4.0.10-slim-trixie@sha256:ccc3afdcf3fdf474e7faea6b82ee071e5744c1c045bbf126cc9ecd407f8ce0df

ARG USERNAME=vscode
ARG USER_UID=1000
ARG USER_GID=1000
# Fixed group for the shared gem directory. VS Code rewrites the remote user's
# UID/GID to match the host user (updateRemoteUserUID), but keeps supplementary
# groups, so write access granted through this group survives that remapping.
ARG GEM_GROUP=rubygems
ARG GEM_GID=2000
ARG BUNDLER_VERSION=4.1.2
ARG JSON_VERSION=3.3.1

# The slim image has none of the everyday tools. Added here:
# - build-essential, git, sudo, ca-certificates: native gem builds and the basics.
# - openssh-client, curl, jq, less, bash-completion: Git over SSH and shell use.
# - libicu76, libkrb5-3, libgssapi-krb5-2: native libraries of the Live Share
#   agent that the slim image lacks (OpenSSL, zlib and libstdc++ are already there).
RUN apt-get update \
    && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends \
        build-essential git sudo ca-certificates \
        openssh-client curl jq less bash-completion \
        libicu76 libkrb5-3 libgssapi-krb5-2 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid "$USER_GID" "$USERNAME" \
    && groupadd --gid "$GEM_GID" "$GEM_GROUP" \
    && useradd --uid "$USER_UID" --gid "$USER_GID" --groups "$GEM_GROUP" -m -s /bin/bash "$USERNAME" \
    && echo "$USERNAME ALL=(root) NOPASSWD:ALL" > "/etc/sudoers.d/$USERNAME" \
    && chmod 0440 "/etc/sudoers.d/$USERNAME"

COPY --from=gh-build /out/gh /usr/local/bin/gh
RUN gh completion -s bash > /usr/share/bash-completion/completions/gh

COPY --chmod=644 shell/gitconfig /etc/gitconfig
COPY --chmod=644 shell/bashrc /etc/devcontainer/bashrc
# github.com host keys: no trust-on-first-use prompt, and no silent acceptance
# of another key. Keys of other hosts go to the user's ~/.ssh/known_hosts.
COPY --chmod=644 ssh/ssh_known_hosts /etc/ssh/ssh_known_hosts

# /commandhistory is the mount point of the shell-history volume. A new named
# volume copies this directory's mode. It is world-writable with the sticky bit
# (like /tmp) because Dev Containers may change the user's UID to match the
# host, and that change only re-owns the home directory.
# gitconfig-ssh is /etc/gitconfig without the rule that turns github.com SSH
# remotes into HTTPS; GIT_CONFIG_SYSTEM can point to it to keep SSH.
# COPY --chmod also applies to the directory it creates, hence the chmod.
RUN install -d -m 1777 /commandhistory \
    && chmod 755 /etc/devcontainer \
    && printf '\n# Dev Container shell additions (history volume, git aliases).\n[ -r /etc/devcontainer/bashrc ] && . /etc/devcontainer/bashrc\n' >> "/home/$USERNAME/.bashrc" \
    && cp /etc/gitconfig /etc/devcontainer/gitconfig-ssh \
    && git config --file /etc/devcontainer/gitconfig-ssh --remove-section url.https://github.com/

# Optional secret supports managed TLS proxies without persisting their CA.
RUN --mount=type=secret,id=proxy_ca \
    if [ -f /run/secrets/proxy_ca ]; then export SSL_CERT_FILE=/run/secrets/proxy_ca; fi; \
    gem install bundler --version "$BUNDLER_VERSION" --no-document \
    && gem install json --version "$JSON_VERSION" --no-document

# Replace the vulnerable bundled JSON copy, including its library/native files.
# Keep the patched gem as the only JSON implementation, rather than suppressing a scan.
# Then hand GEM_HOME to the gem group: the Ruby LSP extension installs/updates its own
# ruby-lsp gem there as the remote user, and the root-owned subdirectories created by
# the installs above would make that fail with Gem::FilePermissionError.
RUN ruby -rjson -rfileutils -rrbconfig -e 'version = ENV.fetch("JSON_VERSION"); abort "unexpected JSON" unless JSON::VERSION == version; abort "wrong JSON source" unless $LOADED_FEATURES.any? { |f| f.include?("/json-#{version}/lib/json.rb") }; [RbConfig::CONFIG.fetch("rubylibdir"), RbConfig::CONFIG.fetch("archdir")].each { |dir| FileUtils.rm_rf(File.join(dir, "json")); FileUtils.rm_f(File.join(dir, "json.rb")) }; Dir.glob(File.join(Gem.default_specifications_dir, "json-*.gemspec")).each { |f| FileUtils.rm_f(f) }' \
    && ruby -rjson -e 'abort "unexpected JSON" unless JSON::VERSION == ENV.fetch("JSON_VERSION"); abort "JSON round trip failed" unless JSON.parse(JSON.generate({"日本語" => [1, true, nil]})) == {"日本語" => [1, true, nil]}' \
    && chgrp -R "$GEM_GROUP" "$GEM_HOME" \
    && chmod -R g+rwX "$GEM_HOME" \
    && find "$GEM_HOME" -type d -exec chmod g+s {} +

USER $USERNAME
WORKDIR /workspaces/devcontainer-ruby
