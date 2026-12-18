#!/usr/bin/env python3
"""Read-only scanner for local Codex turns to include in a Logseq day journal."""
import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path
from urllib.parse import quote


def local_time(value):
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt.astimezone() if dt.tzinfo is not None else None
    except (TypeError, ValueError, AttributeError):
        return None


def message_text(payload):
    content = payload.get("content") or []
    if isinstance(content, str):
        return content.strip()
    if not isinstance(content, list):
        return ""
    return "\n".join(part.get("text", "") for part in content
                     if isinstance(part, dict) and part.get("type") in ("input_text", "output_text")).strip()


def human_prompt(text):
    # IDE events and injected context can also carry role=user.
    return bool(text) and not text.startswith(("<", "# AGENTS.md instructions"))


def link(path, line):
    return f"vscode://file{quote(str(path), safe='/')}:{line}"


def reopen_link(path, line):
    return f"codex-at://file{quote(str(path), safe='/')}:{line}"


def scan_file(path, target_day, after):
    cwd = ""
    turn = None
    with path.open(encoding="utf-8", errors="replace") as stream:
        for line_no, raw in enumerate(stream, 1):
            try:
                event = json.loads(raw)
            except ValueError:
                continue
            payload = event.get("payload") or {}
            typ = event.get("type")
            if typ == "session_meta":
                cwd = payload.get("cwd") or ""
            elif typ == "turn_context":
                cwd = payload.get("cwd") or cwd
            if typ != "response_item" or payload.get("type") != "message":
                continue
            role = payload.get("role")
            text = message_text(payload)
            if role == "user":
                if not human_prompt(text):
                    continue
                if turn:
                    yield turn
                turn = None
                timestamp = local_time(event.get("timestamp"))
                if timestamp and timestamp.date() == target_day and (after is None or timestamp > after):
                    turn = {"time": timestamp.isoformat(), "cwd": cwd, "session": str(path),
                            "user_line": line_no, "result_line": None, "prompt": text[:1200],
                            "result": "", "fingerprint": f"{path.name}:{line_no}",
                            "prompt_link": link(path, line_no),
                            "reopen_link": reopen_link(path, line_no)}
            elif (role == "assistant" and turn and payload.get("phase") == "final_answer"
                  and payload.get("status") == "completed"):
                turn["result_line"] = line_no
                turn["result"] = text[:1800]
                turn["result_link"] = link(path, line_no)
                turn["reopen_link"] = reopen_link(path, line_no)
    if turn:
        yield turn


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", required=True, type=date.fromisoformat)
    parser.add_argument("--after", help="Strict last_journaled ISO timestamp with UTC offset")
    parser.add_argument("--codex-home", type=Path, default=Path.home() / ".codex")
    args = parser.parse_args()
    after = local_time(args.after) if args.after else None
    if args.after and after is None:
        parser.error("--after must be an ISO timestamp with timezone offset")
    files = sorted({p for root in ("sessions", "archived_sessions")
                    for p in (args.codex_home / root).rglob("rollout-*.jsonl")})
    count = 0
    for path in files:
        for item in scan_file(path, args.date, after):
            print(json.dumps(item, ensure_ascii=False))
            count += 1
    print(f"Codex: scanned {len(files)} rollouts; found {count} human turns on {args.date}", file=sys.stderr)


if __name__ == "__main__":
    main()
