#!/usr/bin/env python3
"""Verify private game staging with synthetic fixtures only."""
from pathlib import Path
import os, plistlib, struct, subprocess, sys, tempfile

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools/build/stage-neondock-private.py"
source_code = (ROOT / "app/Madeira/Library.swift").read_text()
assert 'try fm.moveItem(at: staging, to: target)' in source_code
assert 'guard !model.entries.contains(where: { $0.relativePath == NeonDockPrivateGame.relativePath })' in source_code
assert 'let bundled = eligible.filter { $0.relativePath == NeonDockPrivateGame.relativePath }' in source_code
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    source = root / "Windows"
    app = root / "Madeira.app"
    app.mkdir()
    (app / "Info.plist").write_bytes(plistlib.dumps({"CFBundleDisplayName": "Madeira"}))
    program = "PUKEY_GODDESS_SHOT_TRICK/Binaries/Win64/PUKEY_GODDESS_SHOT_TRICK-Win64-Shipping.exe"
    exe = source / program
    exe.parent.mkdir(parents=True)
    (source / "Engine").mkdir()
    pe = bytearray(80); pe[:2] = b"MZ"
    struct.pack_into("<I", pe, 60, 64)
    struct.pack_into("<4sH", pe, 64, b"PE\0\0", 0x8664)
    exe.write_bytes(pe)
    (source / "PUKEY_GODDESS_SHOT_TRICK.exe").write_bytes(pe)
    (source / "REXAGAMES.COM.url").write_text("unrelated")
    base_env = dict(os.environ, GITHUB_ACTIONS="false")
    cmd = [sys.executable, str(TOOL), str(source), str(app)]
    state = app / "NeonDockPrivateGame"
    def run(env):
        return subprocess.run(cmd, env=env, capture_output=True, check=False)
    assert run(dict(base_env, GITHUB_ACTIONS="true")).returncode != 0 and not state.exists()
    os.symlink(exe, source / "Engine/bad-link")
    assert run(base_env).returncode != 0 and not state.exists()
    (source / "Engine/bad-link").unlink()
    assert run(base_env).returncode == 0
    assert (state / program).read_bytes() == pe
    assert not (state / "REXAGAMES.COM.url").exists()
    assert run(base_env).returncode != 0 and (state / program).read_bytes() == pe
    artwork = root / "Artwork"
    artwork.mkdir()
    (artwork / "catalog.jpg").write_bytes(b"\xff\xd8test")
    (artwork / "pukey-cover.png").write_bytes(b"\x89PNG\r\n\x1a\ntest")
    (artwork / "pukey-play.jpg").write_bytes(b"\xff\xd8test")
    stage_art = [sys.executable, str(TOOL), "--artwork", str(artwork), str(app)]
    assert subprocess.run(stage_art, env=dict(base_env, GITHUB_ACTIONS="true"), capture_output=True).returncode
    assert not (app / "NeonDockArtwork").exists()
    subprocess.run(stage_art, env=base_env, capture_output=True, check=True)
    assert (app / "NeonDockArtwork/pukey-cover.png").read_bytes() == (artwork / "pukey-cover.png").read_bytes()
    assert plistlib.loads((app / "Info.plist").read_bytes())["CFBundleDisplayName"] == "NeonDock"
print("Private packaging: refuses CI and symlinks, preserves existing data, omits unrelated files.")
