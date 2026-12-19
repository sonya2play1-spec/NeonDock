#!/usr/bin/env python3
"""Check optional NeonDock art placement, launch wiring and the stock fallback."""
import re
from pathlib import Path

root = Path(__file__).resolve().parents[2]
src = (root / "app/Madeira/Library.swift").read_text()
art, rest = src.split("fileprivate struct NeonDockArtwork {", 1)[1].split("struct LibraryView: View {", 1)
lib, detail = rest.split("struct LibraryDetail: View {", 1)
assert all(f'image("{name}")' in art for name in ("catalog.jpg", "pukey-cover.png", "pukey-play.jpg"))
assert 'LibraryModel.documents.appendingPathComponent("NeonDock"' in art
assert 'Bundle.main.bundleURL.appendingPathComponent("NeonDockArtwork"' in art
assert "return pack(at: local) ?? pack(at: bundled)" in art
assert "let scale = min(geo.size.width / 2420, geo.size.height / 1668)" in art
assert ".position(x: target.midX * width, y: target.midY * height)" in art
assert "Button(action: activate)" in art
badge, board = art.split("private struct NeonDockJITBadge", 1)[1].split("private struct NeonDockBoard", 1)
assert "LibraryJITState.shared" in badge and 'state.enabled ? "JIT включён" : "JIT выключен"' in badge
assert ".allowsHitTesting(false)" in badge and ".onAppear { state.refresh() }" in badge
assert ".overlay(alignment: .topLeading)" in board and "NeonDockJITBadge().padding(12)" in board
assert "let now = StikJITHelper.ready" in src
assert "label: pukey.title) { selected = pukey }" in lib
root_catalog, tabs = lib.split("private var standardLibraryTabs", 1)
assert "TabView(" not in root_catalog and "LibraryNavSearch(" not in root_catalog
assert 'if let art = neonDockArt, let pukey = neonDockEntry' in root_catalog
assert ".toolbar(.hidden, for: .navigationBar)" in root_catalog
assert ".statusBarHidden(true)" in root_catalog
assert "showStockCatalog = true" in root_catalog and 'Button("NeonDock")' in tabs
assert "TabView(" in tabs and "LibraryNavSearch(" in tabs
assert ".sheet(item: selection(fullScreen: false))" in lib
assert ".fullScreenCover(item: selection(fullScreen: true))" in lib
assert "(neonDockArt != nil) == fullScreen ? selected : nil" in lib
assert ".ignoresSafeArea(.container)" in board and "LinearGradient(" in board
assert ".statusBarHidden(true)" in detail
assert "guard eligible.count == 1 else { return nil }" in art
assert '$0.listedInLibrary && isPUKEY($0)' in art
assert 'let version = tail.first == "v" ? tail.dropFirst() : tail' in art
assert "return NeonDockArtwork.unambiguousEntry(model.entries)" in lib and "else { library }" in lib
assert "activate: start)" in detail and "model.save(profile); play(profile)" in detail
assert "showStandardControls = true" in detail and "standardDetails" in detail
rect = r"target: CGRect\(x: ([.\d]+), y: ([.\d]+), width: ([.\d]+), height: ([.\d]+)\)"
catalog, play = [list(map(float, fields)) for fields in re.findall(rect, src)]
for w, h in ((1536, 1059), (2420, 1668), (2388, 1668), (1668, 2388), (640, 480), (1366, 768), (768, 1024)):
    scale = min(w / 2420, h / 1668)
    width, height = 2420 * scale, 1668 * scale
    margin_x, margin_y = (w-width)/2, (h-height)/2
    for x, y, dw, dh in (catalog, play):
        assert 0 < margin_x + x*width < margin_x + (x+dw)*width < w
        assert 0 < margin_y + y*height < margin_y + (y+dh)*height < h
    assert catalog[0]+catalog[2] < play[0]
print("NeonDock: fullscreen catalog and Play, proportional tap targets, existing launch and stock settings fallback.")
