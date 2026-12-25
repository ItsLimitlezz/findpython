"""Four searches at the same time, again and again: do they hang at the files of the Microsoft Store?"""
import os
import statistics
import subprocess
import sys
import threading
import time

VARIANT = os.environ["VARIANT"]
T0 = time.time()
SRC = os.path.abspath("src")
open(os.path.join(SRC, "findpython", "__version__.py"), "w").write('__version__ = "0"\n')
OLD = dict(os.environ)
NEW = dict(os.environ, PYTHONPATH=SRC)
ENV = {"before": OLD, "after": NEW}[VARIANT]
CMD = [sys.executable, "-m", "findpython", "--all"]
# the same, but writes down where it is after 40 s
WATCHED = [sys.executable, "-c", "import faulthandler, runpy, sys; faulthandler.dump_traceback_later(40, file=open(sys.argv[1], 'w')); sys.argv = sys.argv[2:]; runpy.run_module(sys.argv[0], run_name='__main__', alter_sys=True)"]


def say(*a):
    print("%6.1f" % (time.time() - T0), *a, flush=True)


def once(env, *args):
    t = time.time()
    p = subprocess.run([*CMD, *args], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return time.time() - t, p.returncode, p.stdout.decode("utf-8", "replace").strip()


def answers(name):
    r = ["NO ANSWER"]

    def work():
        p = subprocess.run([os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "WindowsApps", name)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        r[0] = "code %s %s" % (p.returncode, p.stdout.decode("utf-8", "replace").strip()[:60])

    t = threading.Thread(target=work, daemon=True)
    t.start()
    t.join(30)
    return r[0]


for env, name in ((OLD, "old"), (NEW, "new")):
    p = subprocess.run([sys.executable, "-c", "import findpython; print(findpython.__file__)"], env=env, stdout=subprocess.PIPE)
    say(name, p.stdout.decode().strip())
old, new = once(OLD), once(NEW)
say("old %.2f s, code %s\n%s" % old)
say("same result:", old[1:] == new[1:])
a, b = [], []
for _ in range(8):
    a.append(once(OLD)[0])
    b.append(once(NEW)[0])
say("RESULT alone: old %.2f s, new %.2f s (medians of 8)" % (statistics.median(a), statistics.median(b)))
n, end, stuck, times, start = 0, time.time() + 540, [], [], time.time()
while time.time() < end and not stuck:
    n += 1
    t = time.time()
    logs = [f"w-{n}-{i}.txt" for i in range(4)]
    ps = [subprocess.Popen([*WATCHED, l, *CMD[2:]], env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for l in logs]
    while time.time() - t < 60 and any(p.poll() is None for p in ps):
        time.sleep(0.05)
    times.append(time.time() - t)
    stuck = [l for p, l in zip(ps, logs) if p.poll() is None]
say("RESULT", VARIANT, "rounds", n, "searches", 4 * n, "in %.0f s" % (sum(times[:-1]) if stuck else sum(times)), "median %.2f s" % statistics.median(times), ("HANGS %d of 4" % len(stuck)) if stuck else "no hang")
for l in stuck[:4]:
    print(open(l, encoding="utf-8", errors="replace").read()[:3500], flush=True)
say("python.exe:", answers("python.exe"))
say("python3.exe:", answers("python3.exe"))
sys.stdout.flush()
os._exit(1 if stuck else 0)
