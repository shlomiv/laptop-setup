#!/usr/bin/env python3
"""Apply the saved iTerm settings to an exported preferences plist."""
import json
from pathlib import Path
import plistlib
import sys


def apply_settings(preferences, settings):
    profiles = preferences.get("New Bookmarks", [])
    if not profiles:
        raise ValueError("Open iTerm2 once to create a profile, then quit it and retry.")
    profile = profiles[0]
    for key, value in settings["profile"].items():
        if key == "Keyboard Map":
            profile.setdefault(key, {}).update(value)
        else:
            profile[key] = value
    global_keys = preferences.setdefault("GlobalKeyMap", {})
    for key in settings.get("obsolete_global_keys", []):
        global_keys.pop(key, None)
    global_keys.update(settings["global_key_map"])


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: apply-settings.py EXPORTED_PLIST SETTINGS_JSON")
    path = Path(sys.argv[1])
    raw = path.read_bytes()
    preferences = plistlib.loads(raw)
    settings = json.loads(Path(sys.argv[2]).read_text())
    try:
        apply_settings(preferences, settings)
    except ValueError as error:
        raise SystemExit(str(error)) from error
    fmt = plistlib.FMT_BINARY if raw.startswith(b"bplist") else plistlib.FMT_XML
    path.write_bytes(plistlib.dumps(preferences, fmt=fmt))


if __name__ == "__main__":
    main()
