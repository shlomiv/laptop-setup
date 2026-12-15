#!/bin/bash
set -e
source "$(dirname "$0")/_common.sh"

info "Setting up DevRev Computer skills..."

COMPUTER_SKILLS_DIR="$HOME/.devrev/computer/don_identity_dvrv-us-1_devo_0_devu-45/agent/skills"

for skill in logseq-journal-v3 logseq-graph-index-v3 check-logseq-todo add-logseq-todo logseq-enrich-contacts; do
    mkdir -p "$COMPUTER_SKILLS_DIR/$skill"
    link_file "$REPO_DIR/dotfiles/devrev-computer/skills/$skill/SKILL.md" "$COMPUTER_SKILLS_DIR/$skill/SKILL.md"
done

mkdir -p "$COMPUTER_SKILLS_DIR/logseq-journal-v3/scripts"
link_file "$REPO_DIR/dotfiles/devrev-computer/skills/logseq-journal-v3/scripts/scan_codex.py" "$COMPUTER_SKILLS_DIR/logseq-journal-v3/scripts/scan_codex.py"

ok "DevRev Computer: all five Logseq skills and Codex journal scanner linked"
