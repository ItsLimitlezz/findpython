"""What does findpython 0.9.0 do with the files of the Microsoft Store?"""
import os
import subprocess
import sys
from pathlib import Path

import findpython

APPS = Path(os.environ["LOCALAPPDATA"], "Microsoft", "WindowsApps")
print("findpython", findpython.__file__)
print("folder", sorted(p.name for p in APPS.iterdir()))
sub = APPS / "Microsoft.DesktopAppInstaller_8wekyb3d8bbwe"
print("App Installer", sorted(p.name for p in sub.iterdir()) if sub.is_dir() else "missing")
for name in ("python.exe", "python3.exe"):
    p = APPS / name
    print("==", p, "is_file", p.is_file(), "is_symlink", p.is_symlink(), "readable", os.access(p, os.R_OK))
    try:
        p.open("rb").read(1)
        print("open works")
    except Exception as e:
        print("open:", repr(e))
    v = findpython.PythonVersion(p)
    print("valid", v.is_valid())
    try:
        print(v.version)
    except Exception as e:
        print("version:", repr(e))
for args in (["--all"], ["--all", "--no-same-python"], ["--all", "--no-same-file"], ["--no-same-file", "3.12"], ["--all", "--resolve-symlink"]):
    r = subprocess.run([sys.executable, "-m", "findpython", *args], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("====", args, "code", r.returncode)
    print(r.stdout[-1500:])
    print(r.stderr[-2500:])
