#!/bin/bash
set -e
source "$(dirname "$0")/_common.sh"

info "Setting up codex-at..."

if ! xcrun --find swiftc >/dev/null 2>&1; then
    err "Swift compiler not found. Run xcode-select --install, then retry."
    exit 1
fi

# Compile before modifying the installed app; a failed build leaves it usable.
build_dir=$(mktemp -d)
trap 'rm -rf "$build_dir"' EXIT
xcrun swiftc "$REPO_DIR/dotfiles/codex-at.app/src/main.swift" \
    -o "$build_dir/CodexAt" -framework Cocoa
chmod +x "$build_dir/CodexAt"

mkdir -p "$HOME/bin"
link_file "$REPO_DIR/dotfiles/bin/codex-at" "$HOME/bin/codex-at"
link_file "$REPO_DIR/dotfiles/bin/codex-at-open" "$HOME/bin/codex-at-open"
chmod +x "$HOME/bin/codex-at" "$HOME/bin/codex-at-open"

APP_DIR="$HOME/Applications/CodexAt.app"
mkdir -p "$APP_DIR/Contents/MacOS"
link_file "$REPO_DIR/dotfiles/codex-at.app/Contents/Info.plist" "$APP_DIR/Contents/Info.plist"
# Replace the old binary or symlink without writing through it into the repo.
mv -f "$build_dir/CodexAt" "$APP_DIR/Contents/MacOS/CodexAt"

/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$APP_DIR"

ok "codex-at: app compiled, scripts installed, codex-at:// URL scheme registered"
