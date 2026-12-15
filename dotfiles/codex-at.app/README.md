# codex-at

Fork a Codex conversation at a journaled point without changing its original history.

## Usage

```bash
codex-at ~/.codex/sessions/2026/10/19/rollout-...jsonl:123 --dry-run
codex-at ~/.codex/sessions/2026/10/19/rollout-...jsonl:123
```

Click a Logseq link such as:

```markdown
[Codex reopen](codex-at://file/Users/shlomi/.codex/sessions/2026/10/19/rollout-...jsonl:123)
```

A link to a **user prompt** branches before that turn; a link to a **completed final answer** branches through it. The utility reads the line's turn ID from the rollout, calls Codex's supported `thread/fork` operation, and opens the new branch with `codex resume`. The original conversation and JSONL file remain untouched. The fork shares the source's current workspace files – this is conversation history branching, not a Git checkout or filesystem snapshot.

`--fork-only` creates a branch and prints the command to reopen it without launching an interactive Codex session. `--dry-run` checks the source and turn mapping without creating anything. The utility only accepts rollouts under `~/.codex/sessions/` or `~/.codex/archived_sessions/`. If Codex's app bundle moves and `codex` is not on PATH, set `CODEX_AT_CODEX_BIN` to the CLI executable.

## Components

1. `bin/codex-at` – Validates the selected rollout, forks via app-server, resumes the new thread.
2. `bin/codex-at-open` – Opens iTerm2 with a safely quoted command, falling back to Terminal if iTerm2 automation is unavailable.
3. `codex-at.app` – Registers the `codex-at://` macOS URL scheme.

## Install

From the repository root (also included by `./setup.sh`):

```bash
./modules/codex-at.sh
```

The module installs the scripts and bundled Apple Silicon app, then registers the URL handler. Install the Codex CLI separately. To rebuild the app from source on your Mac:

```bash
swiftc dotfiles/codex-at.app/src/main.swift -o dotfiles/codex-at.app/Contents/MacOS/CodexAt -framework Cocoa
```

## Test

```bash
python3 -m unittest discover -s tests -p 'test_codex_at*.py' -v
```

The automated tests use temporary rollouts and a mocked app-server. A real `--fork-only` check can verify the installed Codex version without opening the TUI.
