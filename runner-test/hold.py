import sys,time;sys.path.insert(0,sys.argv[1]);from agent_os.file_lock import portable_lock
with portable_lock('demo.yaml'):
    print('holder in',flush=True);time.sleep(5);print('holder done',flush=True)
