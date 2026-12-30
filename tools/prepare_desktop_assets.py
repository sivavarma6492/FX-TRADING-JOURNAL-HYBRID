"""Publish an editable Vite build to this checkout's runnable desktop distribution.
Never reads or modifies an installed journal or user database.
"""
import hashlib,json,re,shutil,tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
src=ROOT/'desktop/frontend/dist'
dest=ROOT/'windows/app/dist'
launcher=ROOT/'windows/app/backend/website.py'
manifest=ROOT/'windows/upgrade-manifest.json'

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def publish():
    index=src/'index.html'
    if not index.is_file():raise SystemExit('Run npm run build inside desktop/frontend first.')
    matches=re.findall(r'(?:src|href)="\./(assets/[^"]+)"',index.read_text(encoding='utf-8'))
    if not matches or any(not (src/x).is_file() or '..' in Path(x).parts for x in matches):raise SystemExit('Compiled frontend assets are missing or invalid.')
    files=[p for p in sorted(src.rglob('*')) if p.is_file()]
    hashes={p.relative_to(src).as_posix():digest(p) for p in files}
    if any(p.is_symlink() for p in src.rglob('*')):raise SystemExit('Unexpected symlink in compiled frontend.')
    updated,n=re.subn(r'for name,digest in \{.*?\}\.items\(\):','for name,digest in '+repr(hashes)+'.items():',launcher.read_text(),count=1)
    if n!=1:raise SystemExit('Launcher integrity check could not be updated.')
    m=json.loads(manifest.read_text())
    m['sha256']={k:v for k,v in m['sha256'].items() if not k.startswith('app/dist/')}
    for name,h in hashes.items():m['sha256']['app/dist/'+name]=h
    m['sha256']['app/backend/website.py']=hashlib.sha256(updated.encode()).hexdigest()
    # Keep the original directory until a complete verified copy exists.
    with tempfile.TemporaryDirectory(prefix='.desktop-assets-',dir=dest.parent) as tmp:
        stage=Path(tmp)/'next';prev=Path(tmp)/'previous'
        shutil.copytree(src,stage)
        if any(digest(stage/f)!=h for f,h in hashes.items()):raise RuntimeError('Frontend copy verification failed.')
        old_launcher=launcher.read_bytes();old_manifest=manifest.read_bytes()
        dest.rename(prev)
        try:
            stage.rename(dest)
            launcher.write_text(updated,encoding='utf-8',newline='\n')
            manifest.write_text(json.dumps(m,indent=2)+'\n',encoding='utf-8')
        except BaseException:
            if dest.exists():shutil.rmtree(dest)
            prev.rename(dest);launcher.write_bytes(old_launcher);manifest.write_bytes(old_manifest);raise
    print(f'Published {len(hashes)} compiled desktop files and refreshed launcher hashes.')
if __name__=='__main__':publish()
