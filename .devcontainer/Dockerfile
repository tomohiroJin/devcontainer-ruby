# syntax=docker/dockerfile:1
FROM ruby:4.0.10-slim-trixie@sha256:ccc3afdcf3fdf474e7faea6b82ee071e5744c1c045bbf126cc9ecd407f8ce0df

ARG USERNAME=vscode
ARG USER_UID=1000
ARG USER_GID=1000
# Fixed group for the shared gem directory. VS Code rewrites the remote user's
# UID/GID to match the host user (updateRemoteUserUID), but keeps supplementary
# groups, so write access granted through this group survives that remapping.
ARG GEM_GROUP=rubygems
ARG GEM_GID=2000
RUN apt-get update \
    && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends build-essential git sudo ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid "$USER_GID" "$USERNAME" \
    && groupadd --gid "$GEM_GID" "$GEM_GROUP" \
    && useradd --uid "$USER_UID" --gid "$USER_GID" --groups "$GEM_GROUP" -m -s /bin/bash "$USERNAME" \
    && echo "$USERNAME ALL=(root) NOPASSWD:ALL" > "/etc/sudoers.d/$USERNAME" \
    && chmod 0440 "/etc/sudoers.d/$USERNAME"

# Optional secret supports managed TLS proxies without persisting their CA.
RUN --mount=type=secret,id=proxy_ca \
    if [ -f /run/secrets/proxy_ca ]; then export SSL_CERT_FILE=/run/secrets/proxy_ca; fi; \
    gem install bundler --version 4.1.0 --no-document \
    && gem install json --version 3.1.0 --no-document

# Replace the vulnerable bundled JSON copy, including its library/native files.
# Keep the patched gem as the only JSON implementation, rather than suppressing a scan.
# Then hand GEM_HOME to the gem group: the Ruby LSP extension installs/updates its own
# ruby-lsp gem there as the remote user, and the root-owned subdirectories created by
# the installs above would make that fail with Gem::FilePermissionError.
RUN ruby -rjson -rfileutils -rrbconfig -e 'abort "unexpected JSON" unless JSON::VERSION == "3.1.0"; abort "wrong JSON source" unless $LOADED_FEATURES.any? { |f| f.include?("/json-3.1.0/lib/json.rb") }; [RbConfig::CONFIG.fetch("rubylibdir"), RbConfig::CONFIG.fetch("archdir")].each { |dir| FileUtils.rm_rf(File.join(dir, "json")); FileUtils.rm_f(File.join(dir, "json.rb")) }; Dir.glob(File.join(Gem.default_specifications_dir, "json-*.gemspec")).each { |f| FileUtils.rm_f(f) }' \
    && ruby -rjson -e 'abort "unexpected JSON" unless JSON::VERSION == "3.1.0"; abort "JSON round trip failed" unless JSON.parse(JSON.generate({"日本語" => [1, true, nil]})) == {"日本語" => [1, true, nil]}' \
    && chgrp -R "$GEM_GROUP" "$GEM_HOME" \
    && chmod -R g+rwX "$GEM_HOME" \
    && find "$GEM_HOME" -type d -exec chmod g+s {} +

USER $USERNAME
WORKDIR /workspaces/devcontainer-ruby
