import os
from pathlib import Path
import signal
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "claude-at"


class ClaudeAtTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="claude-at-test-")
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        home = root / "home"
        bin_dir = root / "bin"
        bin_dir.mkdir()
        claude = bin_dir / "claude"
        claude.write_text('#!/bin/bash\nexit "${MOCK_CLAUDE_EXIT:-0}"\n')
        claude.chmod(0o755)
        self.env = {
            **os.environ,
            "HOME": str(home),
            "PATH": str(bin_dir) + os.pathsep + os.environ["PATH"],
        }
        project_key = str(Path("/tmp/claude-at").resolve()).replace("/", "-")
        project = home / ".claude" / "projects" / project_key
        project.mkdir(parents=True)
        session_id = "11111111-1111-4111-8111-111111111111"
        (project / ".bootstrapped").write_text(session_id + "\n")
        self.session = project / (session_id + ".jsonl")
        self.backup = project / (session_id + ".jsonl.bootstrap")
        self.original = '{"type":"user","message":"bootstrap"}\n'
        self.session.write_text(self.original)
        self.source = root / "22222222-2222-4222-8222-222222222222.jsonl"
        self.source.write_text('{"type":"user","message":"source"}\n')

    def launch(self, exit_code=0):
        return subprocess.run(
            ["bash", str(SCRIPT), str(self.source) + ":1"],
            env={**self.env, "MOCK_CLAUDE_EXIT": str(exit_code)},
            text=True,
            capture_output=True,
        )

    def test_restores_bootstrap_when_claude_fails(self):
        result = self.launch(exit_code=23)
        self.assertEqual(result.returncode, 23, result.stdout + result.stderr)
        self.assertEqual(self.session.read_text(), self.original)
        self.assertFalse(self.backup.exists())

    def test_recovers_missing_bootstrap_from_leftover_backup(self):
        self.session.rename(self.backup)
        result = self.launch()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.session.read_text(), self.original)
        self.assertFalse(self.backup.exists())

    def test_restores_bootstrap_after_successful_launch(self):
        result = self.launch()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.session.read_text(), self.original)
        self.assertFalse(self.backup.exists())

    def test_restores_bootstrap_when_terminated(self):
        claude = Path(self.env["PATH"].split(os.pathsep)[0]) / "claude"
        claude.write_text('#!/bin/bash\nkill -TERM "$PPID"\n')
        result = self.launch()
        self.assertEqual(result.returncode, 143, result.stdout + result.stderr)
        self.assertEqual(self.session.read_text(), self.original)
        self.assertFalse(self.backup.exists())

    def test_restores_bootstrap_when_terminal_closes(self):
        claude = Path(self.env["PATH"].split(os.pathsep)[0]) / "claude"
        claude.write_text('#!/bin/bash\nkill -HUP "$PPID"\n')
        result = self.launch()
        self.assertEqual(result.returncode, -signal.SIGHUP, result.stdout + result.stderr)
        self.assertEqual(self.session.read_text(), self.original)
        self.assertFalse(self.backup.exists())


if __name__ == "__main__":
    unittest.main()
