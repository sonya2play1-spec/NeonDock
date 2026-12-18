#!/usr/bin/env python3
"""Check that the PUKEY preset does not alter other games or a saved layout."""
from pathlib import Path

root = Path(__file__).resolve().parents[2]
lib = (root / "app/Madeira/Library.swift").read_text()
game = (root / "app/Madeira/ContentView.swift").read_text()
starter = lib.split("func begin(_ entry: LibraryEntry, remember:",1)[1].split("wine_exit_status_reset()",1)[0]
assert 'if entry.controls == nil && NeonDockArtwork.isPUKEY(entry)' in starter
assert starter.count("TouchControl(nx:") == 2
assert "action: .joystickWASD" in starter
assert 'action: .key(0x0D), confirmLabel: "OK"' in starter
assert '.pad(' not in starter and "entry.touchControls = true" in starter
assert 'entry.touchControls = controls.visible' in lib
assert 'case .joystickWASD:   return [0x57, 0x44, 0x53, 0x41]' in game
assert 'Text(control.displayLabel)' in game
assert 'if action == .key(0x0D), let confirmLabel' in game
assert 'if let keys = control.action.stickKeys { applyStick(-1, keys) }' in game
assert 'else if isDown, !control.action.isPad { press(false) }' in game
assert 't.type == .direct, LibraryModel.shared.activeUsesNeonDockControls' in game
assert 'if dx != 0 || dy != 0 { postSurfacePointer(dx, dy, F_MOVE) }' in game
assert 'if tmLookActive, let look = tmLookCandidate, ended.contains(look)' in game
assert 'sendPUKEYMenuKey(0x09)' in lib and 'sendPUKEYMenuKey(0x1B)' in lib
assert 'guard model.current == session, !model.menu else { return }' in lib
print("PUKEY: joystick and named OK only; hide settings persist and held keys release.")
