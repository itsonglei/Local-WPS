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
# plutil can read JSON on supported modern macOS; use the pinned values embedded in the lock.
get_asset() {
  /usr/bin/osascript -l JavaScript -e 'function run(argv){ObjC.import("Foundation");const data=$.NSData.dataWithContentsOfFile(argv[0]);const obj=JSON.parse(ObjC.unwrap($.NSString.alloc.initWithDataEncoding(data,$.NSUTF8StringEncoding)));const a=obj.assets.find(x=>x.name===argv[1]);if(!a)throw Error("missing asset");return [a.url,a.sha256,String(a.size)].join("\n")}' "$ROOT/upstream.lock.json" "$NAME"
}
META="$(get_asset)"
URL="$(printf '%s\n' "$META" | sed -n '1p')"
HASH="$(printf '%s\n' "$META" | sed -n '2p')"
SIZE="$(printf '%s\n' "$META" | sed -n '3p')"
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
