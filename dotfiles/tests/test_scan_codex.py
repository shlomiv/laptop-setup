import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = (Path(__file__).resolve().parents[1] / "devrev-computer" / "skills"
          / "logseq-journal-v3" / "scripts" / "scan_codex.py")


def message(role, text, timestamp, **extra):
    return {"timestamp": timestamp, "type": "response_item", "payload": {
        "type": "message", "role": role, "content": [{"type": "input_text" if role == "user"
         else "output_text", "text": text}], **extra}}


class ScanCodexTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.active = self.root / "sessions" / "rollout-active.jsonl"
        self.archived = self.root / "archived_sessions" / "rollout-archived.jsonl"
        self.active.parent.mkdir()
        self.archived.parent.mkdir()
        events = [
            {"type": "session_meta", "payload": {"cwd": "/example/project"}},
            message("user", "# AGENTS.md instructions", "2026-10-20T04:00:00Z"),
            message("user", "Build the feature", "2026-10-20T04:30:00Z"),
            message("assistant", "Working", "2026-10-20T04:31:00Z", phase="commentary"),
            message("assistant", "Feature built", "2026-10-20T04:32:00Z",
                    phase="final_answer", status="completed"),
            {"type": "turn_context", "payload": {"cwd": "/example/other"}},
            message("user", "Start another task", "2026-10-20T04:40:00Z"),
            message("user", "Next day's task", "2026-10-20T05:10:00Z"),
        ]
        self.active.write_text("\n".join(json.dumps(e) for e in events) + "\n")
        self.archived.write_text(json.dumps(message("user", "Archived work", "2026-10-19T20:00:00Z")) + "\n")

    def scan(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), "--date", "2026-10-19",
                               "--codex-home", str(self.root), *args],
                              env={**os.environ, "TZ": "America/Chicago"},
                              text=True, capture_output=True)

    def test_local_day_archived_coverage_provenance_and_unfinished_work(self):
        before = self.active.read_bytes()
        result = self.scan()
        self.assertEqual(result.returncode, 0, result.stderr)
        turns = {t["prompt"]: t for t in map(json.loads, result.stdout.splitlines())}
        self.assertEqual(set(turns), {"Build the feature", "Start another task", "Archived work"})
        completed = turns["Build the feature"]
        self.assertEqual(completed["user_line"], 3)
        self.assertEqual(completed["result_line"], 5)
        self.assertEqual(completed["result"], "Feature built")
        self.assertTrue(completed["reopen_link"].endswith(":5"))
        unfinished = turns["Start another task"]
        self.assertIsNone(unfinished["result_line"])
        self.assertNotIn("result_link", unfinished)
        self.assertTrue(unfinished["reopen_link"].endswith(":7"))
        self.assertEqual(unfinished["cwd"], "/example/other")
        self.assertEqual(self.active.read_bytes(), before)

    def test_delta_boundary_is_strict(self):
        result = self.scan("--after", "2026-10-19T23:30:00-05:00")
        self.assertEqual(result.returncode, 0, result.stderr)
        turns = list(map(json.loads, result.stdout.splitlines()))
        self.assertEqual([t["prompt"] for t in turns], ["Start another task"])

    def test_rejects_watermark_without_timezone(self):
        result = self.scan("--after", "2026-10-19T23:30:00")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("timezone offset", result.stderr)


if __name__ == "__main__":
    unittest.main()
