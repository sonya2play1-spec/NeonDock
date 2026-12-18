#!/usr/bin/env python3
"""Check that the test app, app extensions, and link handlers stay separated."""
import plistlib
import re
from pathlib import Path

root = Path(__file__).resolve().parents[2]
src = root / "app/Madeira"
project = (root / "app/Madeira.xcodeproj/project.pbxproj").read_text()
plist = plistlib.loads((src / "Info.plist").read_bytes())
ids = re.findall(r"^\s*MADEIRA_BUNDLE_IDENTIFIER = ([\w.]+);", project, re.M)
assert ids == ["net.piks.madeira.directtouch"] * 2
assert plist["CFBundleIdentifier"] == "$(PRODUCT_BUNDLE_IDENTIFIER)"
for suffix in ("", ".JITHelper", ".MemoryHost"):
    assert project.count(f'PRODUCT_BUNDLE_IDENTIFIER = "$(MADEIRA_BUNDLE_IDENTIFIER){suffix}";') == 2

schemes = [s for u in plist["CFBundleURLTypes"] for s in u["CFBundleURLSchemes"]]
assert schemes == ["madeiratouchlab"]
for part in ("success", "error", "cancel"):
    assert f'"{schemes[0]}://jit-network/{part}"' in (src / "JITNetwork.swift").read_text()
assert f'c.scheme = "{schemes[0]}"' in (src / "SavesAndShortcuts.swift").read_text()
assert f'["madeira", "{schemes[0]}"].contains' in (src / "GameSetupShare.swift").read_text()
for name in ("GameSetupShare", "JITNetwork", "SavesAndShortcuts"):
    source = (src / f"{name}.swift").read_text()
    assert f'== "{schemes[0]}"' in source, name

assert "touchLabLibraryBackground" not in (src / "Library.swift").read_text()
print("Touch Lab: separate bundle, extensions and URL scheme; stock setup text still imports.")
