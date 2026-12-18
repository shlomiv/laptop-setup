import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "codex-at"
SESSION = "11111111-1111-4111-8111-111111111111"
TURN1 = "22222222-2222-4222-8222-222222222222"
TURN2 = "33333333-3333-4333-8333-333333333333"
FORK = "44444444-4444-4444-8444-444444444444"


def record(kind, payload, turn=None):
    value = {"timestamp": "2026-10-19T20:17:15Z", "type": kind, "payload": payload}
    if turn:
        value["metadata"] = {"retained_source": {"id": {"turn_id": turn}}}
    return json.dumps(value)


class CodexAtTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="codex-at-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.home = self.root / ".codex"
        folder = self.home / "sessions" / "2026" / "10" / "19"
        folder.mkdir(parents=True)
        self.path = folder / f"rollout-2026-10-19T15-17-15-{SESSION}.jsonl"
        self.cwd = self.root / "project"
        self.cwd.mkdir()
        self.other_cwd = self.root / "other-project"
        self.other_cwd.mkdir()
        self.path.write_text("\n".join([
            record("session_meta", {"id": SESSION, "session_id": SESSION, "cwd": str(self.cwd)}),
            record("event_msg", {"type": "task_started", "turn_id": TURN1}),
            record("response_item", {"type": "message", "role": "user", "content": []}, TURN1),
            record("response_item", {"type": "message", "role": "assistant", "phase": "commentary", "content": []}, TURN1),
            record("response_item", {"type": "message", "role": "assistant", "phase": "final_answer", "status": "completed", "content": []}, TURN1),
            record("event_msg", {"type": "task_complete", "turn_id": TURN1}),
            record("turn_context", {"type": "turn_context", "turn_id": TURN2, "cwd": str(self.other_cwd)}),
            record("response_item", {"type": "message", "role": "user", "content": []}, TURN2),
        ]) + "\n")
        self.env = {**os.environ, "CODEX_HOME": str(self.home)}

    def run_at(self, line, *flags, target=None, env=None):
        return subprocess.run([sys.executable, str(SCRIPT), target or f"{self.path}:{line}", *flags],
                              text=True, capture_output=True, env=env or self.env)

    def test_prompt_forks_before_turn(self):
        result = self.run_at(3, "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)
        self.assertEqual(value["beforeTurnId"], TURN1)
        self.assertEqual(value["cwd"], str(self.cwd))

    def test_completed_answer_forks_through_turn(self):
        url = f"codex-at://file{self.path}:5?name=Built+the+feature"
        result = self.run_at(5, "--dry-run", target=url)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["lastTurnId"], TURN1)
        self.assertEqual(json.loads(result.stdout)["cwd"], str(self.cwd))

    def test_later_turn_uses_its_own_working_directory(self):
        result = self.run_at(8, "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["cwd"], str(self.other_cwd))

    def test_rejects_intermediate_message(self):
        result = self.run_at(4, "--dry-run")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("intermediate", result.stderr)

    def test_rejects_paths_outside_codex_home(self):
        outside = self.root / "rollout-fake.jsonl"
        outside.write_text(self.path.read_text())
        result = self.run_at(5, "--dry-run", target=f"{outside}:5")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Only rollouts", result.stderr)

    def test_rejects_unfinished_final_answer(self):
        self.path.write_text(self.path.read_text().replace('"type": "task_complete"', '"type": "turn_aborted"'))
        result = self.run_at(5, "--dry-run")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not completed", result.stderr)

    def test_fork_only_sends_precise_turn_and_preserves_rollout(self):
        binary = self.root / "mock-codex"
        capture = self.root / "requests.jsonl"
        binary.write_text("""#!/usr/bin/env python3
import json, os, sys
with open(os.environ['MOCK_REQUESTS'], 'w') as log:
 for line in sys.stdin:
  request = json.loads(line)
  log.write(json.dumps(request) + '\\n'); log.flush()
  if request.get('method') == 'initialize':
   print(json.dumps({'id': request['id'], 'result': {'userAgent': 'mock'}}), flush=True)
  elif request.get('method') == 'thread/fork':
   print(json.dumps({'id': request['id'], 'result': {'thread': {'id': os.environ['MOCK_FORK_ID']}}}), flush=True)
""")
        binary.chmod(0o755)
        before = self.path.read_bytes()
        env = {**self.env, "CODEX_AT_CODEX_BIN": str(binary), "MOCK_REQUESTS": str(capture), "MOCK_FORK_ID": FORK}
        result = self.run_at(5, "--fork-only", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(FORK, result.stdout)
        self.assertEqual(before, self.path.read_bytes())
        calls = [json.loads(line) for line in capture.read_text().splitlines()]
        self.assertEqual([call["method"] for call in calls], ["initialize", "initialized", "thread/fork"])
        self.assertEqual(calls[-1]["params"], {"threadId": SESSION, "lastTurnId": TURN1, "excludeTurns": True})


if __name__ == "__main__":
    unittest.main()
