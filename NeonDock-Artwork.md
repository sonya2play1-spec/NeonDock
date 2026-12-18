# NeonDock artwork (private, optional)

The catalog uses three owner-provided originals from the app's local
Documents/NeonDock folder: catalog.jpg, pukey-cover.png (transparent),
and pukey-play.jpg. All three are 2420 × 1668. The catalog uses the original
two-layer artwork, not the annotated red-rectangle screenshot. Keep the
artwork separate from publicly shared source and build artifacts.

Copy the folder via Files and reopen the app. A visible imported entry for
PUKEY GODDESS SHOT TRICK or Drunken Goddess Reflux is required. Tap the cover
to open the Play screen. Only the Play button calls the existing launcher.
The gear opens per-game controls; the library options menu restores the
standard catalog. Incomplete/missing assets leave the standard catalog enabled.
The animation file is separate and not played by this initial integration.

## Optional private game seed

On a local macOS/Xcode build only, set `NEONDOCK_PRIVATE_GAME_DIR` to the
verified extracted Windows game directory before packaging. The build stages
the Engine folder, game folder, launcher and notices before signing.
GitHub Actions refuses this mode. Keep the original archive, the extracted
files and the resulting personal IPA out of any public source or artifacts.

On the first catalog visit after the Wine drive is ready, the app copies the
bundled data into a version-specific writable directory, then adds the Windows
x64 executable to the library. Existing folders are never overwritten.
The copy requires additional device storage; the iOS bundle retains its copy.

For the local private package, `NEONDOCK_PRIVATE_ART_DIR` can point to
the same three-file folder. It puts high-resolution artwork in the .app
before signing and sets the Home Screen label to NeonDock. This does not
replace the compiled AppIcon. The user-provided 1024 × 1024 icon is a
separate input; verify the icon on the device before final delivery.

## Acceptance checks still requiring a built app and an iPad

- Install beside the original Madeira. Check its icon, name and untouched saves.
- Cold start: bundled game appears without a manual import; low space or a pre-existing game folder must not overwrite data.
- Tap outside the game card, then the card, then outside Play; only the real Play hit area should request launch.
- Check portrait/landscape fit, safe areas, Back and settings, plus JIT status before and after a real connection.
- Check cold and repeat Play, with JIT off/on. Keep any launch logs.
- In PUKEY's first and second rounds, tap a cup/card directly, then separately press OK. Verify the selected item changes before OK and the picker closes only on OK.
- Leave and reopen the game; verify the same profile/controls and save data are still present.
