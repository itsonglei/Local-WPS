#!/bin/bash
# Connected preparation only; target runtime does not need internet.
set -eu
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
[ ! -e engine ] || { echo "engine already exists; use a new folder"; exit 1; }
case "$(uname -m)" in
  arm64) NAME=ONLYOFFICE-arm.dmg;;
  x86_64) NAME=ONLYOFFICE-x86_64.dmg;;
  *) echo "Unsupported Mac architecture"; exit 1;;
esac
# macOS 12+ preparation host: use built-in plist parser; runtime may be older.
LOCK="$ROOT/upstream.lock.json"
INDEX=0
FOUND=0
while ASSET_NAME="$(/usr/bin/plutil -extract "assets.$INDEX.name" raw -o - "$LOCK" 2>/dev/null)"; do
  if [ "$ASSET_NAME" = "$NAME" ]; then FOUND=1; break; fi
  INDEX=$((INDEX+1))
done
[ "$FOUND" = 1 ] || { echo "Missing locked asset"; exit 1; }
URL="$(/usr/bin/plutil -extract "assets.$INDEX.url" raw -o - "$LOCK")"
HASH="$(/usr/bin/plutil -extract "assets.$INDEX.sha256" raw -o - "$LOCK")"
SIZE="$(/usr/bin/plutil -extract "assets.$INDEX.size" raw -o - "$LOCK")"
TMP="$(mktemp -d "$ROOT/.prepare.XXXXXXXX")"
MOUNT="$TMP/mount"
mkdir "$MOUNT"
cleanup(){ /usr/bin/hdiutil detach "$MOUNT" >/dev/null 2>&1 || true; rm -rf "$TMP"; }
trap cleanup EXIT
ARCHIVE="${1:-$TMP/$NAME}"
if [ "$#" -eq 0 ]; then /usr/bin/curl --fail --location --retry 2 --output "$ARCHIVE" "$URL"; fi
[ "$(stat -f%z "$ARCHIVE")" = "$SIZE" ] || { echo "Size mismatch"; exit 1; }
[ "$(shasum -a 256 "$ARCHIVE" | awk '{print $1}')" = "$HASH" ] || { echo "SHA256 mismatch"; exit 1; }
/usr/bin/hdiutil attach -readonly -nobrowse -mountpoint "$MOUNT" "$ARCHIVE"
mkdir "$TMP/engine"
/usr/bin/ditto "$MOUNT/ONLYOFFICE.app" "$TMP/engine/ONLYOFFICE.app"
[ -x "$TMP/engine/ONLYOFFICE.app/Contents/MacOS/ONLYOFFICE" ]
mv "$TMP/engine" "$ROOT/engine"
echo "Prepared. Copy this whole folder to the offline Mac."
