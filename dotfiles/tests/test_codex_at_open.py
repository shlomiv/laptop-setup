import importlib.machinery
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "codex-at-open"
loader = importlib.machinery.SourceFileLoader("codex_at_open", str(SCRIPT))
spec = importlib.util.spec_from_loader(loader.name, loader)
opener = importlib.util.module_from_spec(spec)
loader.exec_module(opener)


class CodexAtOpenTest(unittest.TestCase):
    def test_iterm_receives_one_quoted_url_argument(self):
        url = "codex-at://file/Users/shlomi/.codex/sessions/rollout-a.jsonl:12"
        with patch.object(opener.sys, "argv", [str(SCRIPT), url]), \
             patch.object(opener.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as run:
            self.assertEqual(opener.main(), 0)
        args, kwargs = run.call_args
        self.assertEqual(args[0], ["osascript", "-", url])
        self.assertIn("quoted form of targetURL", kwargs["input"])

    def test_terminal_fallback_shell_quotes_untrusted_url(self):
        url = "codex-at://file/tmp/rollout-a.jsonl:12?name='; touch /tmp/should-not-run; '"
        with tempfile.TemporaryDirectory() as folder, \
             patch.object(opener.Path, "home", return_value=Path(folder)), \
             patch.object(opener.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as run:
            self.assertEqual(opener.terminal_fallback(url), 0)
            command_file = Path(run.call_args.args[0][-1])
            content = command_file.read_text()
            self.assertIn(opener.shlex.quote(url), content)
            self.assertEqual(run.call_args.args[0][:3], ["open", "-a", "Terminal"])

    def test_rejects_other_url_schemes(self):
        with patch.object(opener.sys, "argv", [str(SCRIPT), "https://example.com"]):
            self.assertEqual(opener.main(), 2)


if __name__ == "__main__":
    unittest.main()
