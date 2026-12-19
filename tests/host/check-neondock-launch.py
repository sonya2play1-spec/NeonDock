#!/usr/bin/env python3
"""The bundled game launches its original bootstrap without changing stored entries."""
from pathlib import Path

root = Path(__file__).resolve().parents[2]
lib = (root / "app/Madeira/Library.swift").read_text()
content = (root / "app/Madeira/ContentView.swift").read_text()
launch = lib.split("var launchRelativePath: String {", 1)[1].split("var launchWindowsPath:", 1)[0]
classification = lib.split("var usesNeonDockLauncher: Bool {", 1)[1].split("var launchRelativePath:", 1)[0]
assert "relativePath == NeonDockPrivateGame.relativePath" in classification
assert "NeonDockPrivateGame.source != nil" in classification
assert "steamAppID == nil" in classification and "eaOfferID == nil" in classification
assert "if usesNeonDockLauncher" in launch
assert "return NeonDockPrivateGame.bootstrapRelativePath" in launch
assert "else { return relativePath }" in launch
bundled = lib.split("private enum NeonDockPrivateGame {", 1)[1].split("fileprivate struct NeonDockArtwork {", 1)[0]
assert 'static let bootstrap = "PUKEY_GODDESS_SHOT_TRICK.exe"' in bundled
assert 'static let bootstrapRelativePath = directory + "/" + bootstrap' in bundled
assert 'static let relativePath = directory + "/" + executable' in bundled
assert "appendingPathComponent(bootstrap).path" in bundled
assert "return steamWorkingWindowsPath ?? Self.folder(of: launchWindowsPath)" in lib
assert "LibraryModel.executable(entry.launchRelativePath)" in content
assert "let program = target.appendingPathComponent(executable)" in bundled
catalog = content.split("private func launchCatalogEntry", 1)[1].split("private func launchLibraryEntry", 1)[0]
assert "guard entry.usesNeonDockLauncher else { launchLibraryEntry(entry); return }" in catalog
assert "jitReadyForLaunch(" in catalog and "guard canStartWindowsSession()" in catalog
assert "startWindowsProgram(entry)" in catalog and "startLibraryEntry(" not in catalog
assert "startDock(" not in catalog and "GameRecommendations" not in catalog
assert "LibraryView(play: launchCatalogEntry," in content
adapter = content.split("private func startWindowsProgram", 1)[1].split("static func reassertBCDSwitches", 1)[0]
assert "runWineFullSequence(profile: entry)" in adapter
print("NeonDock: bundled game uses its original launcher and installation directory; other games and saved entries are unchanged.")
