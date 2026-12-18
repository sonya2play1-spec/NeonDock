#!/usr/bin/env python3
"""Exercise the actual Swift touch release/cancel methods with fake finger events."""
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
src = (root / "app/Madeira/ContentView.swift").read_text()
start = src.index("    private func touchModeEnded(")
end = src.index("    // ==================================================================", start)
reset_start = src.index("    private func tmResetGesture()")
reset_end = src.index("    /// Midpoint", reset_start)
route = next(line for line in src.splitlines() if "private var routeThroughTouchMode:" in line)
look_start = src.index("    private func tmHandleLook(")
look_end = src.index("    private func touchModeMoved(", look_start)
methods = route + "\n" + src[reset_start:reset_end] + src[look_start:look_end] + src[start:end]
for operation in ("Began", "Moved", "Ended", "Cancelled"):
    assert f"if routeThroughTouchMode {{ touchMode{operation}(" in src
harness = '''
import Foundation

// The host harness deliberately defines its own coordinates. macOS Foundation
// need not expose UIKit/CoreGraphics conveniences such as CGPoint.zero.
struct HostPoint {
    var x: CGFloat
    var y: CGFloat
    static let zero = HostPoint(x: 0, y: 0)
}
typealias CGPoint = HostPoint

class UITouch: NSObject {
    var point: CGPoint
    init(_ x: Int, _ y: Int) { self.point = CGPoint(x: CGFloat(x), y: CGFloat(y)) }
    func location(in _: Surface) -> CGPoint { point }
}

func winios_post_touch_tap(_ x: Int32, _ y: Int32) -> Int32 {
    Surface.messages.append("click \\(x),\\(y)")
    return 1
}

class InputSettings {
    static let shared = InputSettings()
    var sensRel = 1.0
}

class HardwareInput {
    static let shared = HardwareInput()
    var hardwareOwnsRelativeMotion = false
}

class Surface {
    static var messages: [String] = []
    private var tmDownPoints: [UITouch: CGPoint] = [:]
    private var tmLiveTouches: Set<UITouch> = []
    private var tmGestureDownPoint = CGPoint.zero
    private var tmGeneration = 0
    private var tmTwoFingerLastY: CGFloat = 0
    private var tmScrollAccum: CGFloat = 0
    private var tmPeak = 0
    private var tmResolved = false
    private var tmDragTouch: UITouch?
    private var tmLookCandidate: UITouch?
    private var tmLookActive = false
    private var tmLookPoint = CGPoint.zero
    private var tmLookCarry = CGPoint.zero
    private var tmLastDragGuestPoint: (Int32, Int32)?
    private var tmSlopBroken = false
    private static let tmSlop: CGFloat = 10
    private let F_RDOWN: UInt32 = 8, F_RUP: UInt32 = 16
    private let F_MDOWN: UInt32 = 32, F_MUP: UInt32 = 64
    var touchPointerMode = true
    var useTouchPath: Bool { routeThroughTouchMode }
    func begin(_ fingers: UITouch...) {
        for t in fingers { tmDownPoints[t] = t.point; tmLiveTouches.insert(t) }
        tmPeak = tmDownPoints.count
    }
    func armDrag(_ t: UITouch) {
        tmResolved = true; tmDragTouch = t; tmLastDragGuestPoint = mapPoint(t.point)
    }
    func detach() { tmCancelOnDetach() }
    func simulateLook(_ t: UITouch) {
        tmLookCandidate = t; tmLookActive = true; tmResolved = true
    }
    func simulateLookCandidate(_ t: UITouch) { tmLookCandidate = t }
    func moveLook(_ t: UITouch) {
        precondition(tmHandleLook(t, point: t.point, start: tmDownPoints[t]!))
    }
    private let F_MOVE: UInt32 = 1
    private func postSurfacePointer(_ x: Int32, _ y: Int32, _ flags: UInt32) {
        Surface.messages.append("move \\(x),\\(y) flags=\\(flags)")
    }
    func end(_ fingers: UITouch...) { touchModeEnded(Set(fingers)) }
    func cancel(_ t: UITouch) { touchModeCancelled([t]) }
    private func tmMidpoint() -> CGPoint {
        let n = CGFloat(tmDownPoints.count)
        return CGPoint(x: tmDownPoints.values.reduce(0) { $0 + $1.x } / n,
                       y: tmDownPoints.values.reduce(0) { $0 + $1.y } / n)
    }
    private func mapPoint(_ p: CGPoint) -> (Int32, Int32) { (Int32(p.x), Int32(p.y)) }
    private func postSurfaceTouchDown(_ x: Int32, _ y: Int32) {
        Surface.messages.append("down \\(x),\\(y)")
    }
    private func postSurfaceTouchUp(_ x: Int32, _ y: Int32) {
        Surface.messages.append("up \\(x),\\(y)")
    }
    private func tmAbsoluteClick(down: UInt32, up: UInt32, at p: CGPoint) {
        let (x, y) = mapPoint(p)
        Surface.messages.append("multi \\(down),\\(up) at \\(x),\\(y)")
    }
'''
checks = '''
}
let v = Surface()
let first = UITouch(20, 40), second = UITouch(60, 80), overlay = UITouch(0, 0)
v.begin(first, second)
v.end(overlay)
v.end(first)
precondition(Surface.messages.isEmpty)
v.end(second)
precondition(Surface.messages == ["multi 8,16 at 40,60"])
Surface.messages.removeAll()
v.begin(first)
v.cancel(overlay)
v.end(first)
v.begin(second)
v.end(second)
precondition(Surface.messages == ["click 20,40", "click 60,80"])
Surface.messages.removeAll()
v.begin(first)
first.point.x += 11
v.end(first)
precondition(Surface.messages.isEmpty)
v.begin(second)
v.armDrag(second)
v.touchPointerMode = false
precondition(v.useTouchPath)
v.cancel(second)
precondition(!v.useTouchPath)
v.end(second)
precondition(Surface.messages == ["up 60,80"])
Surface.messages.removeAll()
v.touchPointerMode = true
v.begin(second)
v.detach()
v.end(second)
precondition(Surface.messages.isEmpty)
v.begin(second)
v.armDrag(second)
second.point.x += 50
v.detach()
v.detach()
v.end(second)
precondition(Surface.messages == ["up 60,80"])
v.begin(second)
v.end(second)
precondition(Surface.messages == ["up 60,80", "click 110,80"])
Surface.messages.removeAll()
v.begin(second)
v.simulateLook(second)
v.end(second)
precondition(Surface.messages.isEmpty)
v.begin(second)
v.simulateLookCandidate(second)
v.end(second)
precondition(Surface.messages == ["click 110,80"])
Surface.messages.removeAll()
v.begin(second)
v.simulateLookCandidate(second)
second.point.x += 8
v.moveLook(second)
second.point.x += 8
v.moveLook(second)
precondition(Surface.messages.isEmpty)
second.point.x += 6
second.point.y -= 3
v.moveLook(second)
v.end(second)
precondition(Surface.messages == ["move 6,-3 flags=1"])

'''
# The UIKit-facing callbacks are real; view, coordinates and sink are stubs.
with tempfile.TemporaryDirectory() as d:
    p = Path(d) / "main.swift"
    p.write_text(harness + methods + checks)
    exe = Path(d) / "touch"
    subprocess.run([os.environ.get("SWIFTC", "swiftc"), str(p), "-o", str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
print("Touch release: unrelated fingers, staggered lifts, distinct taps, final movement, cancelled drag and view detachment.")
