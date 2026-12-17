# laptop-setup

Idempotent macOS workstation configuration with symlink-managed dotfiles.

## Usage

```bash
# Full setup
./setup.sh

# Single module
./modules/karabiner.sh

# Reverse all symlinks
./unlink.sh
```

## Design

1. **Symlinks** — config files live in this repo, symlinked to system paths. Edits anywhere are immediately git-tracked.
2. **Idempotent** — safe to re-run. Checks state before acting, skips if already configured, backs up existing files to `.bak`.
3. **Modular** — each tool is independent. Run one module or all.

## Modules

| Module | What it does |
|--------|-------------|
| `zsh` | Symlinks `.zshrc`, installs oh-my-zsh + plugins (fzf, z, zsh-autosuggestions) |
| `karabiner` | Symlinks karabiner.json (word nav, caps→ctrl, vivaldi profiles, tab↔option, brightness→illumination) |
| `amethyst` | Window manager keybindings via `defaults write` |
| `iterm2` | Saved profile/global key mappings, font, and unlimited scrollback |
| `vivaldi` | Documents profile setup (switching handled by Karabiner) |
| `macos-defaults` | Dock (42px icons), Finder, keyboard repeat, trackpad, input sources |
| `claude-code` | Symlinks settings.json, statusline, `/reminders` and `/journal` skills |
| `claude-at` | Claude session launcher and `vclaude://` URL handler |
| `codex-at` | Codex session launcher and `codex-at://` URL handler |
| `devrev-computer` | Five Logseq skills plus the Codex journal scanner |
| `logseq` | MCP wrapper, link-redirect server, LaunchAgent |
| `devrev-pat` | Keychain-based token manager for CLI tools |

Quit iTerm2 before running its module (or full setup), and run setup from another terminal. Open iTerm2 once first on a new Mac to create its profile. The module updates the first profile and merges saved global shortcuts while retaining unrelated preferences.

The Computer journal skill includes Codex and Computer sessions alongside its other sources. The Codex launcher requires an installed Codex CLI; its macOS URL handler is compiled during setup and requires Xcode Command Line Tools (`xcode-select --install`).

## Structure

```
├── setup.sh              # Orchestrates all modules
├── unlink.sh             # Removes all symlinks, restores backups
├── modules/
│   ├── _common.sh        # Shared: link_file, unlink_file, info/ok/warn/err
│   └── *.sh              # One per tool
└── dotfiles/
    ├── bin/devrev-pat
    ├── claude-code/      # settings, statusline, skills
    ├── iterm2/           # saved preferences and merge helper
    ├── karabiner/        # karabiner.json
    ├── logseq/           # mcp wrapper, link server, LaunchAgent plist
    └── zsh/zshrc
```

## Requirements

1. macOS (tested on Apple Silicon, Sequoia)
2. Homebrew (for app installs)
3. The tools themselves (Karabiner, Amethyst, iTerm2, Logseq, etc.)

## Notes

1. No secrets in this repo — tokens live in macOS Keychain, referenced by label only
2. `devrev-pat` is a generic keychain token manager (add/get/rotate/remove)
3. Logseq link server bridges `http://localhost:12316` → `logseq://` for clickable links in web UIs
