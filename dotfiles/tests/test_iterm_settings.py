import copy
import importlib.util
import json
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "iterm2" / "apply-settings.py"
SETTINGS = ROOT / "iterm2" / "settings.json"
spec = importlib.util.spec_from_file_location("iterm_settings", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ITermSettingsTest(unittest.TestCase):
    def test_preserves_unmanaged_preferences_and_other_profiles(self):
        prefs = {"New Bookmarks": [
            {"Name": "Primary", "Guid": "keep", "Keyboard Map": {"custom": {"Action": 1}}},
            {"Name": "Other", "Scrollback Lines": 500}],
            "GlobalKeyMap": {"custom": {"Action": 2}, "0xd-0x20000-0x24": {"Action": 11}},
            "Other Preference": True}
        settings = json.loads(SETTINGS.read_text())
        module.apply_settings(prefs, settings)
        self.assertEqual(prefs["New Bookmarks"][1], {"Name": "Other", "Scrollback Lines": 500})
        self.assertEqual(prefs["New Bookmarks"][0]["Guid"], "keep")
        self.assertIn("custom", prefs["New Bookmarks"][0]["Keyboard Map"])
        self.assertIn("custom", prefs["GlobalKeyMap"])
        self.assertTrue(prefs["Other Preference"])
        self.assertTrue(prefs["New Bookmarks"][0]["Unlimited Scrollback"])
        self.assertNotIn("0xd-0x20000-0x24", prefs["GlobalKeyMap"])
        self.assertEqual(prefs["GlobalKeyMap"]["0xd-0x20000-0x24-0x1"]["Text"], "0x0a")
        first = copy.deepcopy(prefs)
        module.apply_settings(prefs, settings)
        self.assertEqual(prefs, first)

    def test_cli_handles_binary_and_xml_without_losing_other_values(self):
        for fmt in [plistlib.FMT_XML, plistlib.FMT_BINARY]:
            with self.subTest(fmt=fmt), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "preferences.plist"
                path.write_bytes(plistlib.dumps({"New Bookmarks": [{}], "Other": b"data"}, fmt=fmt))
                result = subprocess.run([sys.executable, str(SCRIPT), str(path), str(SETTINGS)], capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                prefs = plistlib.loads(path.read_bytes())
                self.assertEqual(prefs["Other"], b"data")
                self.assertTrue(prefs["New Bookmarks"][0]["Unlimited Scrollback"])

    def test_missing_profile_fails_without_mutating_preferences(self):
        prefs = {"Other": "keep"}
        with self.assertRaisesRegex(ValueError, "Open iTerm2 once"):
            module.apply_settings(prefs, json.loads(SETTINGS.read_text()))
        self.assertEqual(prefs, {"Other": "keep"})


if __name__ == "__main__":
    unittest.main()
