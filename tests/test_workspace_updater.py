"""Isolated file replacement tests; never target installed journal."""
import hashlib, json, shutil, subprocess, sys, tempfile
from pathlib import Path
def test_workspace_updater(base, patch):
    cfg=json.loads((patch/'update.json').read_text()); changes=cfg['changes']
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d);root=tmp/'installed';state=tmp/'state';root.mkdir();state.mkdir()
        for rel, pair in changes.items():
            if pair['old'] is not None:
                p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(base/rel,p)
        shutil.copyfile(base/'upgrade-manifest.json',root/'upgrade-manifest.json')
        original=(root/'upgrade-manifest.json').read_bytes()
        db=state/'journal.sqlite';db.write_bytes(b'isolated test fixture')
        def run(mode,ok=True):
            p=subprocess.run([sys.executable,str(patch/'Update-Workspace.py'),mode,str(root),str(state)],capture_output=True,text=True)
            assert (p.returncode==0)==ok,p.stdout+p.stderr
        run('check');run('install');run('install')
        for rel,pair in changes.items():assert hashlib.sha256((root/rel).read_bytes()).hexdigest()==pair['new']
        assert db.read_bytes()==b'isolated test fixture'
        run('restore');assert (root/'upgrade-manifest.json').read_bytes()==original
        for rel,pair in changes.items():
            f=root/rel
            assert (hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else None)==pair['old']
        f=root/'app/backend/website.py';f.write_bytes(b'changed unknown revision')
        run('install',False);assert f.read_bytes()==b'changed unknown revision'
        assert db.read_bytes()==b'isolated test fixture'
    print('PASS: isolated update, idempotence, rollback, tamper refusal and unchanged data fixture.')
if __name__=='__main__':test_workspace_updater(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
