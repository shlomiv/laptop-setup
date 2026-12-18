#!/bin/bash
set -e
source "$(dirname "$0")/_common.sh"

info "Setting up codex-at..."

mkdir -p "$HOME/bin"
link_file "$REPO_DIR/dotfiles/bin/codex-at" "$HOME/bin/codex-at"
link_file "$REPO_DIR/dotfiles/bin/codex-at-open" "$HOME/bin/codex-at-open"
chmod +x "$HOME/bin/codex-at" "$HOME/bin/codex-at-open"

APP_DIR="$HOME/Applications/CodexAt.app"
mkdir -p "$APP_DIR/Contents/MacOS"
link_file "$REPO_DIR/dotfiles/codex-at.app/Contents/Info.plist" "$APP_DIR/Contents/Info.plist"
link_file "$REPO_DIR/dotfiles/codex-at.app/Contents/MacOS/CodexAt" "$APP_DIR/Contents/MacOS/CodexAt"
chmod +x "$APP_DIR/Contents/MacOS/CodexAt"

/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$APP_DIR"

ok "codex-at: scripts + codex-at:// URL scheme registered"
