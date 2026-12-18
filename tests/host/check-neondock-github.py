#!/usr/bin/env python3
"""Verify the public workflow can be staged without the user's private assets."""
import re
import subprocess
from pathlib import Path, PurePosixPath

root = Path(__file__).resolve().parents[2]
workflow = (root / ".github/workflows/build.yml").read_text()
assert re.search(r"^  workflow_dispatch:", workflow, re.M)
assert "'codex/pr-build-*'" in workflow
assert re.search(r"^permissions:\s*\n  contents: read$", workflow, re.M)
assert set(re.findall(r"^\s+runs-on: ([\w-]+)$", workflow, re.M)) == {"xcode-27"}
assert "submodules: recursive" in workflow
assert "run: tools/build-ipa.sh" in workflow
assert "name: Madeira-ipa" in workflow
assert "NEONDOCK_PRIVATE_GAME_DIR" not in workflow
assert "NEONDOCK_PRIVATE_ART_DIR" not in workflow
tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
for name in filter(None, tracked):
    path = PurePosixPath(name.lower())
    assert not ({"nd-private", "nd-edit", "neondockprivategame", "neondockartwork"} & set(path.parts)), name
    assert path.name not in {"catalog.jpg", "pukey-cover.png", "pukey-play.jpg", "img_4340.jpg"}, name
    assert not (path.suffix in {".rar",".ipa"} and ("pukey" in name.lower() or "neondock" in name.lower())), name
print("GitHub preflight: source-only inputs, standard Xcode runner, manual trigger and IPA artifact.")
