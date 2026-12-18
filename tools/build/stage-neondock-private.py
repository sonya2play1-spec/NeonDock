#!/usr/bin/env python3
"""Stage the owner's verified, extracted Windows game in a local iOS .app."""
import os
import plistlib
from pathlib import Path
import shutil
import stat
import struct
import sys
import tempfile

PROGRAM = "PUKEY_GODDESS_SHOT_TRICK/Binaries/Win64/PUKEY_GODDESS_SHOT_TRICK-Win64-Shipping.exe"
BASE = ("Engine", "PUKEY_GODDESS_SHOT_TRICK", "PUKEY_GODDESS_SHOT_TRICK.exe")
BUNDLE_NAME = "NeonDockPrivateGame"


def validate_pe(path):
    with path.open("rb") as f:
        dos = f.read(64)
        if len(dos) != 64 or dos[:2] != b"MZ":
            raise ValueError(f"Not a PE: {path.name}")
        offset = struct.unpack_from("<I", dos, 60)[0]
        if not 64 <= offset < 16 * 1024 * 1024:
            raise ValueError("Invalid PE offset")
        f.seek(offset)
        if f.read(6) != b"PE\0\0\x64\x86":
            raise ValueError("Expected Windows x64 executable")


def stage(source, app):
    if os.environ.get("GITHUB_ACTIONS", "").lower() == "true":
        raise RuntimeError("The owner's game is intentionally excluded from GitHub Actions")
    if not (app / "Info.plist").is_file() or app.suffix != ".app":
        raise ValueError("Expected an already built .app directory")
    if any(not (source / name).exists() for name in BASE):
        raise ValueError("The extracted Windows game tree is incomplete")
    paths = [source / name for name in BASE]
    for folder in paths[:2]:
        if not folder.is_dir():
            raise ValueError(f"Expected directory: {folder.name}")
    paths += [p for d in paths[:2] for p in d.rglob("*")]
    for item in paths:
        mode = item.lstat().st_mode
        if not (stat.S_ISDIR(mode) or stat.S_ISREG(mode)):
            raise ValueError(f"Unexpected link or file kind: {item.name}")
    validate_pe(source / PROGRAM)
    target = app / BUNDLE_NAME
    if target.exists() or target.is_symlink():
        raise FileExistsError("Private game already staged; refusing replacement")
    total = sum(p.stat().st_size for p in paths if p.is_file())
    if shutil.disk_usage(app).free < total + (128 << 20):
        raise OSError("Not enough disk space for the private game data")
    with tempfile.TemporaryDirectory(prefix=".neondock-", dir=app) as temp:
        dest = Path(temp) / BUNDLE_NAME
        dest.mkdir()
        for name in BASE:
            p = source / name
            if p.is_dir():
                shutil.copytree(p, dest / name)
            else:
                shutil.copy2(p, dest / name)
        notices = source / "NOTICES.txt"
        if notices.is_file() and not notices.is_symlink():
            shutil.copy2(notices, dest / notices.name)
        validate_pe(dest / PROGRAM)
        dest.rename(target)
    return total


def stage_artwork(source, app):
    if os.environ.get("GITHUB_ACTIONS", "").lower() == "true":
        raise RuntimeError("The owner's artwork is intentionally excluded from GitHub Actions")
    files = {"catalog.jpg": b"\xff\xd8", "pukey-cover.png": b"\x89PNG\r\n\x1a\n",
             "pukey-play.jpg": b"\xff\xd8"}
    for name, signature in files.items():
        path = source / name
        if not path.is_file() or path.is_symlink() or not 1 <= path.stat().st_size <= 20_000_000:
            raise ValueError(f"Bad artwork file: {name}")
        with path.open("rb") as f:
            if f.read(len(signature)) != signature:
                raise ValueError(f"Wrong artwork format: {name}")
    target = app / "NeonDockArtwork"
    if target.exists() or target.is_symlink():
        raise FileExistsError("Artwork already staged; refusing replacement")
    plist = app / "Info.plist"
    with plist.open("rb") as f:
        info = plistlib.load(f)
    with tempfile.TemporaryDirectory(prefix=".neondock-art-", dir=app) as temp:
        dest = Path(temp) / "NeonDockArtwork"
        dest.mkdir()
        for name in files:
            shutil.copyfile(source / name, dest / name)
        dest.rename(target)
    info["CFBundleDisplayName"] = "NeonDock"
    with plist.open("wb") as f:
        plistlib.dump(info, f, fmt=plistlib.FMT_BINARY)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--artwork":
        stage_artwork(Path(sys.argv[2]), Path(sys.argv[3]))
        print("Staged private catalog artwork")
    elif len(sys.argv) == 3:
        print(f"Staged private Windows game: {stage(Path(sys.argv[1]), Path(sys.argv[2]))} bytes")
    else:
        raise SystemExit("usage: stage-neondock-private.py [--artwork] SOURCE BUILT_APP")
