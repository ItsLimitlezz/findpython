"""With the Python install manager, python.exe and python3.exe in WindowsApps are real ones: are these still found?"""
import os
import subprocess
import sys
import time
from pathlib import Path

T0 = time.time()
APPS = Path(os.environ["LOCALAPPDATA"], "Microsoft", "WindowsApps")
SRC = os.path.abspath("src")
open(os.path.join(SRC, "findpython", "__version__.py"), "w").write('__version__ = "0"\n')
sys.path.insert(0, SRC)
from findpython.utils import is_store_placeholder

OLD = dict(os.environ)
NEW = dict(os.environ, PYTHONPATH=SRC)
FIND = """
from pythonfinder import Finder
from pythonfinder.utils import version_utils
print(version_utils.__file__)
for v in Finder(system=False, global_search=True).find_all_python_versions():
    print(v.path if hasattr(v, 'path') else v, getattr(v, 'version', None) or getattr(getattr(v, 'py_version', None), 'version', None))
"""


def say(*a):
    print("%6.1f" % (time.time() - T0), *a, flush=True)


def run(cmd, env=None, limit=300):
    try:
        p = subprocess.run(cmd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=limit)
        return "code %s\n%s" % (p.returncode, p.stdout.decode("utf-8", "replace").strip()[-3000:])
    except Exception as e:
        return repr(e)[:500]


def look(when):
    say("==== files", when)
    for f in sorted(APPS.iterdir()):
        if f.name.lower().startswith("py"):
            print("   ", f.name, "tag", hex(os.lstat(f).st_reparse_tag), "placeholder", is_store_placeholder(str(f)), flush=True)
    sub = APPS / "Microsoft.DesktopAppInstaller_8wekyb3d8bbwe"
    for f in sorted(sub.iterdir()):
        print("    App Installer", f.name, "placeholder", is_store_placeholder(str(f)), flush=True)


def search(when):
    for name, env in (("old", OLD), ("new", NEW)):
        for args in (["--all", "--path"], ["--all", "--path", "--no-same-file"], ["--all", "--path", "--no-same-python"]):
            say("==== findpython", when, name, args, run([sys.executable, "-m", "findpython", *args], env))
    for name in ("pf-old", "pf-new"):
        say("==== pythonfinder", when, name, run([sys.executable, "-c", FIND], dict(os.environ, PYTHONPATH=os.path.abspath(name))))


look("before")
say(run(["powershell", "-NoProfile", "-Command", "$ProgressPreference='SilentlyContinue'; Invoke-WebRequest https://www.python.org/ftp/python/pymanager/python-manager-26.5.msix -OutFile pm.msix; Add-AppxPackage pm.msix; Get-AppxPackage *Python* | Format-List Name,Version,PackageFullName"]))
look("with the install manager")
say("py install", run([str(APPS / "py.exe"), "install", "3.14"]))
say("python.exe", run([str(APPS / "python.exe"), "-c", "import sys; print(sys.version, sys.executable)"]))
search("with the install manager")
