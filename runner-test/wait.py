import subprocess,sys,time;sys.path.insert(0,sys.argv[1])
from agent_os.file_lock import portable_lock
p=subprocess.Popen([sys.executable,'hold.py',sys.argv[1]],stdout=subprocess.PIPE,stdin=subprocess.DEVNULL,text=True);print(p.stdout.readline().strip())
t=time.time()
try:
    with portable_lock('demo.yaml',timeout=2): print('waiter got in after %.2fs'%(time.time()-t))
except BaseException as e: print('waiter:',type(e).__name__,e)
print('holder still running:',p.poll() is None)
print('holder said:',repr(p.communicate()[0]),'exit',p.returncode)
