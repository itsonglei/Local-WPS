"""Developer/preparation machine only. Output folder contains all runtime files.
Uses official unmodified vendor package; does not publish or install it.
"""
import argparse
import json
from pathlib import Path
import plistlib
import shutil
import subprocess
import tempfile
import zipfile
from fetch_engine import LOCK, verify, acquire

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {"win-x86":"DesktopEditors_x86.zip","win-x64":"DesktopEditors_x64.zip","mac-arm":"ONLYOFFICE-arm.dmg","mac-intel":"ONLYOFFICE-x86_64.dmg"}

def assemble(target, out, archive, launcher):
    if out.exists():
        raise ValueError("Output must not exist")
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    asset = next(a for a in lock["assets"] if a["name"] == TARGETS[target])
    if not verify(archive, asset):
        raise ValueError("Vendor asset failed SHA-256/size verification")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent, prefix=".assemble-") as temp:
        stage = Path(temp)/"Local-WPS"
        stage.mkdir()
        engine = stage/"engine"
        engine.mkdir()
        if target.startswith("win"):
            if launcher is None or not launcher.is_file():
                raise ValueError("Provide compiled Local-WPS.exe with --launcher")
            with zipfile.ZipFile(archive) as z:
                z.extractall(engine)
            if not (engine/"DesktopEditors.exe").is_file():
                raise ValueError("Unexpected vendor ZIP layout")
            shutil.copy2(launcher,stage/"Local-WPS.exe")
            for cmd in (ROOT/"launcher/windows").glob("*.cmd"):
                shutil.copy2(cmd,stage/cmd.name)
        else:
            mounted = plistlib.loads(subprocess.check_output(["hdiutil","attach","-readonly","-nobrowse","-plist",str(archive.resolve())]))
            entities = mounted["system-entities"]
            devices = [x["dev-entry"] for x in entities if x.get("dev-entry")]
            try:
                apps = [p for x in entities if x.get("mount-point") for p in Path(x["mount-point"]).glob("ONLYOFFICE.app")]
                if len(apps) != 1:
                    raise ValueError("Expected one ONLYOFFICE.app")
                subprocess.run(["ditto",str(apps[0]),str(engine/"ONLYOFFICE.app")],check=True)
            finally:
                if devices: subprocess.run(["hdiutil","detach",devices[0]],check=True)
            script=stage/"Local-WPS.command"
            shutil.copy2(ROOT/"launcher/macos/Local-WPS.command",script)
            script.chmod(0o755)
        shutil.copy2(ROOT/"docs/PORTABLE.md",stage/"README.md")
        (stage/"upstream.json").write_text(json.dumps({"target":target,"tag":lock["tag"],"asset":asset,"source":lock["source"]},indent=2),encoding="utf-8")
        stage.rename(out)

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("target",choices=TARGETS)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--archive",type=Path)
    p.add_argument("--launcher",type=Path)
    a=p.parse_args()
    assets=json.loads(LOCK.read_text(encoding="utf-8"))["assets"]
    asset=next(x for x in assets if x["name"]==TARGETS[a.target])
    archive=a.archive or acquire(asset,ROOT/"vendor")
    assemble(a.target,a.out.resolve(),archive,a.launcher)
