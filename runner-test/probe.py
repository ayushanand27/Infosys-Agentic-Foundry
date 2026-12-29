"""Windows only. python probe.py <Topaz_AgentOS folder>: which holders does a waiting process harm?"""
import os, subprocess as sp, sys, tempfile, time
ROOT = os.path.abspath(sys.argv[1]); PY = sys.executable
N = {"same console": 0, "own console": sp.CREATE_NEW_CONSOLE, "no console": sp.DETACHED_PROCESS,
     "own process group": sp.CREATE_NEW_PROCESS_GROUP}
HOLD = """
import sys,time;sys.path.insert(0,sys.argv[1]);from agent_os.file_lock import portable_lock
with portable_lock(sys.argv[2]):
    open(sys.argv[2]+'.in','w').close();time.sleep(6)
open(sys.argv[2]+'.done','w').close()
"""
WAIT = """
import os,sys,time;sys.path.insert(0,sys.argv[1]);from agent_os.file_lock import portable_lock
t=time.time()
try:
    with portable_lock(sys.argv[2],timeout=3): r='GOT IN after %.2fs'%(time.time()-t)
except BaseException as e: r=type(e).__name__+' '+str(e)[:60].replace(sys.argv[2],'')
open(sys.argv[2]+'.w','w').write(r)
"""
def path(): return os.path.join(tempfile.mkdtemp(), "a.yaml")
print(sys.version.split()[0], ROOT, flush=True)
for h, hf in N.items():
    for w, wf in N.items():
        if w == "own process group": continue
        p = path(); kw = dict(stdin=sp.DEVNULL, stdout=sp.DEVNULL, stderr=sp.DEVNULL)
        H = sp.Popen([PY, "-c", HOLD, ROOT, p], creationflags=hf, **kw)
        end = time.time() + 15
        while not os.path.exists(p + ".in"):
            if time.time() > end: sys.exit(f"holder never started: {h}")
            time.sleep(.05)
        sp.run([PY, "-c", WAIT, ROOT, p], creationflags=wf, **kw)
        alive = H.poll() is None; H.wait()
        r = open(p + ".w").read() if os.path.exists(p + ".w") else "waiter died"
        print(f"holder {h:18}| waiter {w:13}| holder survived {alive!s:5}| holder finished {os.path.exists(p+'.done')!s:5}| waiter {r}", flush=True)
d = sp.Popen([PY, "-c", ""]); d.wait(); dead = d.pid; del d
for w, wf in N.items():
    p = path(); open(p + ".lock", "w").write(str(dead))
    sp.run([PY, "-c", WAIT, ROOT, p], creationflags=wf, stdin=sp.DEVNULL, stdout=sp.DEVNULL, stderr=sp.DEVNULL)
    print(f"leftover lock of a dead process | waiter {w:18}|", open(p + ".w").read() if os.path.exists(p + ".w") else "waiter died", flush=True)
