"""CI-only: verify a real vendor archive, extract and probe the native process.
This is not a clean-OS, offline, UI or document-edit acceptance test.
"""
import argparse
import json
import platform
import os
from pathlib import Path
import struct
import subprocess
import time
import zipfile
from fetch_engine import acquire, LOCK

def machine(path):
    with path.open("rb") as f:
        if f.read(2) != b"MZ":
            raise ValueError("not a PE executable")
        f.seek(0x3c)
        offset = struct.unpack("<I", f.read(4))[0]
        f.seek(offset)
        if f.read(4) != b"PE\0\0":
            raise ValueError("missing PE signature")
        return struct.unpack("<H", f.read(2))[0]

def scoped_processes(root):
    # Use executable path, not process name, because the launcher may delegate.
    script = "Get-CimInstance Win32_Process | Select-Object ProcessId,ExecutablePath | ConvertTo-Json -Compress"
    raw = subprocess.check_output(["powershell.exe","-NoProfile","-NonInteractive","-Command",script],encoding="utf-8",errors="replace").strip()
    data = json.loads(raw or "[]")
    prefix = os.path.normcase(str(root.resolve())) + os.sep
    return [int(x["ProcessId"]) for x in (data if isinstance(data,list) else [data]) if x.get("ExecutablePath") and os.path.normcase(x["ExecutablePath"]).startswith(prefix)]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("arch", choices=["x86","x64"])
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--work", type=Path, required=True, help="isolated disposable CI directory")
    args = p.parse_args()
    report = {"architecture":args.arch,"os":platform.platform(),"stage":"pending","offline_verified":False,"editing_verified":False}
    try:
        if platform.system() != "Windows":
            raise RuntimeError("Windows runner required")
        root = args.work.resolve()
        root.mkdir(parents=True, exist_ok=False)
        manifest = json.loads(LOCK.read_text(encoding="utf-8"))
        asset = next(a for a in manifest["assets"] if a["name"] == f"DesktopEditors_{args.arch}.zip")
        archive = acquire(asset, root)
        report.update(stage="verified_archive", sha256=asset["sha256"], version=manifest["tag"])
        extracted = root / "engine"
        with zipfile.ZipFile(archive) as z:
            # The complete archive is verified against the pinned upstream digest.
            z.extractall(extracted)
            report["archive_entries"] = len(z.infolist())
        candidates = [f for f in extracted.rglob("*.exe") if f.name.lower() == "desktopeditors.exe"]
        if len(candidates) != 1:
            raise RuntimeError(f"expected one DesktopEditors.exe, found {len(candidates)}")
        exe = candidates[0]
        report["executable"] = str(exe.relative_to(extracted))
        report["pe_machine"] = hex(machine(exe))
        if machine(exe) != {"x86":0x14c,"x64":0x8664}[args.arch]:
            raise RuntimeError("executable architecture mismatch")
        report["stage"] = "extracted_verified"
        proc = subprocess.Popen([str(exe)], cwd=str(exe.parent))
        try:
            time.sleep(20)
            code = proc.poll()
            report["process_exit_code_after_20s"] = code
            children = scoped_processes(extracted)
            report["scoped_process_ids"] = children
            if code not in (None, 0) or not children:
                raise RuntimeError(f"no scoped editor process or launcher error: {code}")
            report["stage"] = "scoped_process_alive_20s"
        finally:
            for pid in scoped_processes(extracted):
                subprocess.run(["taskkill","/PID",str(pid),"/T","/F"], check=False, capture_output=True)
            if proc.poll() is None:
                proc.wait(timeout=30)
    except Exception as e:
        report["error"] = str(e)
        raise
    finally:
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
        print(json.dumps(report,ensure_ascii=False))

if __name__ == "__main__":
    main()
