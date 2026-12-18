#!/usr/bin/env bash
# Codemagic builds must never stage the owner's local game or artwork.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
fail() { printf 'NeonDock CI: %s\n' "$*" >&2; exit 1; }

case "${1:-}" in preflight|build) ;; *) fail "usage: $0 preflight|build";; esac
for setting in NEONDOCK_PRIVATE_GAME_DIR NEONDOCK_PRIVATE_ART_DIR; do
  [[ -z "${!setting:-}" ]] || fail "$setting is forbidden in cloud CI"
done
test -z "$(git ls-files -- '*.rar' '*.ipa' '*.zip' | grep -Ei 'pukey|neondock' || true)" ||
  fail 'private archive tracked in this checkout'
[[ "$(uname -s)-$(uname -m)" == Darwin-arm64 ]] || fail 'an Apple Silicon Mac is required'
for cmd in xcodebuild xcrun brew python3; do
  command -v "$cmd" >/dev/null || fail "missing tool: $cmd"
done
version="$(xcodebuild -version)"
sdk="$(xcrun --sdk iphoneos --show-sdk-version)"
[[ "$version" == 'Xcode 27.'* && "$sdk" == 27.* ]] ||
  fail "Xcode 27 and iOS SDK 27 required, got $version / $sdk"
printf '%s\niOS SDK: %s\n' "$version" "$sdk"

# Codemagic's Xcode image may not include rustup. Keep this local to the job.
export PATH="${CARGO_HOME:-$HOME/.cargo}/bin:$PATH"
if ! command -v rustup >/dev/null; then
  installer="$(mktemp "${TMPDIR:-/tmp}/neondock-rustup.XXXXXX")"
  trap 'rm -f "$installer"' EXIT
  curl --proto '=https' --tlsv1.2 -fsSL --retry 2 https://sh.rustup.rs -o "$installer"
  sh "$installer" -y --profile minimal --default-toolchain stable --no-modify-path
  rm -f "$installer"
  trap - EXIT
fi
rustup --version

if [[ "$1" == preflight ]]; then
  for name in build-inputs ci-component-keys ffmpeg-source-reuse ci-llvm-cache \
    clean-bootstrap app-link-inputs runtime-components control-presets \
    touch-tap-queue touch-gesture touch-lab-identity neondock-menu \
    neondock-github neondock-pukey-controls neondock-private-stage pointer-geometry touch-gamepad; do
    python3 "tests/host/check-${name}.py"
  done
  if [[ -f tests/host/check-steam-cm-transport.py ]]; then
    python3 tests/host/check-steam-cm-transport.py
  fi
  exit
fi

tools/build-ipa.sh
test -s dist/Madeira.ipa || fail 'build did not produce the IPA'
unzip -tq dist/Madeira.ipa
python3 tools/build/runtime-components.py ipa dist/Madeira.ipa
python3 - <<'PY'
from pathlib import PurePosixPath
from zipfile import ZipFile
with ZipFile('dist/Madeira.ipa') as f:
    members = [PurePosixPath(n) for n in f.namelist()]
    if any({'NeonDockPrivateGame', 'NeonDockArtwork'} & set(p.parts) for p in members):
        raise SystemExit('Private game or artwork was bundled; refusing publication')
    apps = {p.parts[1] for p in members if len(p.parts) >= 3 and p.parts[0] == 'Payload' and p.parts[1].endswith('.app')}
    if len(apps) != 1:
        raise SystemExit('Expected one iOS app in the output IPA')
PY
mv dist/Madeira.ipa dist/NeonDock-test.ipa
