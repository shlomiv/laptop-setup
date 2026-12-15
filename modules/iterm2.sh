#!/bin/bash
set -e
source "$(dirname "$0")/_common.sh"

info "Setting up iTerm2..."

# A running app can overwrite preferences with its cached copy on exit.
if pgrep -x iTerm2 >/dev/null; then
    err "Quit iTerm2 before running this module, then run it from another terminal."
    exit 1
fi

settings_tmp=$(mktemp)
trap 'rm -f "$settings_tmp"' EXIT
defaults export com.googlecode.iterm2 "$settings_tmp"
python3 "$REPO_DIR/dotfiles/iterm2/apply-settings.py" "$settings_tmp" "$REPO_DIR/dotfiles/iterm2/settings.json"
defaults import com.googlecode.iterm2 "$settings_tmp"

ok "iTerm2: font, unlimited scrollback, profile navigation and global key mappings configured"
