"""Verified, recoverable Windows in-place workspace update. No database access."""
import hashlib,json,os,sys,tempfile,uuid
from datetime import datetime
from pathlib import Path
BASE=Path(__file__).resolve().parent
PLAN=json.loads((BASE/'update.json').read_text(encoding='utf-8'))
CHANGES=PLAN['changes']
MANIFEST='upgrade-manifest.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
def atomic(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    fd,old=tempfile.mkstemp(prefix='.workspace-',dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f:f.write(b);f.flush();os.fsync(f.fileno())
        os.replace(old,p)
    finally:
        if os.path.exists(old):os.unlink(old)
def verify_payload():
    for rel,c in CHANGES.items():
        if sha(BASE/'payload'/rel)!=c['new']:raise RuntimeError('Update package checksum mismatch: '+rel)
def verify_install(root):
    mf=root/MANIFEST
    original=mf.read_bytes();m=json.loads(original.decode('utf-8-sig'))
    if m['version']!=PLAN['version']:raise RuntimeError('This update requires exact installed Hybrid 7.1.11.')
    current=m['sha256'];states=[]
    for rel,c in CHANGES.items():
        f=root/rel;actual=sha(f) if f.is_file() else None
        if actual!=current.get(rel):raise RuntimeError('Installed integrity mismatch: '+rel)
        if actual==c['new']:states.append('new')
        elif actual==c['old']:states.append('old')
        else:raise RuntimeError('Unsupported installed revision: '+rel+'. Apply the fixed Universal Broker update first.')
    if all(s=='new' for s in states):return original,m,True
    if not all(s=='old' for s in states):raise RuntimeError('Partial update detected. Restore the workspace backup before retrying.')
    return original,m,False
def restore(root,b):
    data=json.loads((b/'backup.json').read_text())
    mf=(b/MANIFEST).read_bytes()
    if digest(mf)!=data['manifest']:raise RuntimeError('Backup manifest checksum mismatch.')
    for rel,c in CHANGES.items():
        old=c['old']
        if old is not None and sha(b/rel)!=old:raise RuntimeError('Backup checksum mismatch: '+rel)
        cur=sha(root/rel) if (root/rel).is_file() else None
        if cur not in (old,c['new']):raise RuntimeError('Refusing to overwrite a later revision: '+rel)
    for rel,c in CHANGES.items():
        if c['old'] is None:
            (root/rel).unlink(missing_ok=True)
        else:atomic(root/rel,(b/rel).read_bytes())
    atomic(root/MANIFEST,mf)
    for rel,c in CHANGES.items():
        p=root/rel
        if (sha(p) if p.is_file() else None)!=c['old']:raise RuntimeError('Restore verification failed: '+rel)
    if sha(root/MANIFEST)!=data['manifest']:raise RuntimeError('Restore manifest verification failed')
def install(root,state):
    verify_payload()
    before,m,already=verify_install(root)
    if already:print('Trading Workspace update is already installed.');return
    b=state/'WorkspaceBackups'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8])
    b.mkdir(parents=True)
    for rel,c in CHANGES.items():
        if c['old'] is not None:
            atomic(b/rel,(root/rel).read_bytes())
            if sha(b/rel)!=c['old']:raise RuntimeError('Backup verification failed: '+rel)
    atomic(b/MANIFEST,before)
    atomic(b/'backup.json',json.dumps({'manifest':digest(before)}).encode())
    if sha(b/MANIFEST)!=digest(before):raise RuntimeError('Backup manifest verification failed')
    # Save pointer before first change, so a machine interruption can be recovered.
    atomic(state/'workspace-last-backup.txt',str(b).encode('utf-8'))
    if (root/MANIFEST).read_bytes()!=before:raise RuntimeError('Installation changed during backup. No changes made.')
    try:
        for rel,c in CHANGES.items():
            atomic(root/rel,(BASE/'payload'/rel).read_bytes())
            if sha(root/rel)!=c['new']:raise RuntimeError('Replacement verification failed: '+rel)
            m['sha256'][rel]=c['new']
        atomic(root/MANIFEST,json.dumps(m,indent=2).encode())
        if not verify_install(root)[2]:raise RuntimeError('Post-install integrity check failed.')
    except BaseException:
        restore(root,b)
        raise
    print('Trading Command Workspace installed successfully.')
    print('Verified rollback backup:',b)
    print('Journal database, history, credentials and browser profiles were not modified.')
def main():
    mode,root,state=sys.argv[1:4]
    root,state=Path(root).resolve(),Path(state).resolve()
    if mode=='check':
        verify_payload();verify_install(root);print('PASS: verified installed version and update payload.')
    elif mode=='install':install(root,state)
    elif mode=='restore':
        b=Path((state/'workspace-last-backup.txt').read_text(encoding='utf-8')).resolve()
        if b.parent!=(state/'WorkspaceBackups').resolve():raise RuntimeError('Invalid backup location.')
        restore(root,b);print('Previous Universal Broker version restored.')
    else:raise RuntimeError('Unknown update mode')
if __name__=='__main__':
    try:main()
    except Exception as e:
        print('ERROR:',e,file=sys.stderr);sys.exit(1)
