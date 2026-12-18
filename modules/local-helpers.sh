#!/bin/bash
set -e
source "$(dirname "$0")/_common.sh"

info "Setting up local helpers..."

mkdir -p "$HOME/bin"
for name in vid-compress.sh logseq-startup; do
    link_file "$REPO_DIR/dotfiles/bin/$name" "$HOME/bin/$name"
    chmod +x "$HOME/bin/$name"
done

ok "Local helpers: vid-compress.sh and logseq-startup linked"
