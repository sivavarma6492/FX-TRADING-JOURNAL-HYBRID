"""Real localhost process test in an empty user profile; no existing desktop installation or broker."""
import http.cookiejar
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
BACKEND=ROOT/'windows/app/backend'
UI=ROOT/'windows/app/dist'

def request(opener,url):
    try:
        with opener.open(url,timeout=10) as r:
            return r.status,r.headers,r.read()
    except urllib.error.HTTPError as e:
        return e.code,e.headers,e.read()

def run():
    with tempfile.TemporaryDirectory(prefix='fxj-clean-source-test-') as d:
        root=Path(d)
        appdata=root/'roaming'
        local=root/'local'
        # Tests use fake per-user directories only. Do not run Windows native login or download SDK.
        env={**os.environ,'APPDATA':str(appdata),'LOCALAPPDATA':str(local),'PYTHONPATH':str(BACKEND),'PYTHONUNBUFFERED':'1'}
        env.pop('SIVAAHO_UI_DIR',None)
        state=local/'FXJournalWeb'
        # Headless exception: launch through the real website.run but skip opening a GUI.
        command='import website; website.open_page=lambda *args: None; website.check_build(); website.run()'
        p=subprocess.Popen([sys.executable,'-c',command],cwd=BACKEND,env=env)
        try:
            for _ in range(300):
                if (state/'running.json').exists() or p.poll() is not None:break
                time.sleep(.1)
            assert (state/'running.json').is_file(), 'fresh launcher failed; check startup log'
            info=json.loads((state/'running.json').read_text())
            base=f"http://127.0.1.1:{info['port']}"
            anon=urllib.request.build_opener(urllib.request.ProxyHandler({}))
            jar=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            assert request(anon,base+'/')[0]==403
            assert request(anon,base+'/api/accounts')[0]==403
            status,headers,body=request(jar,base+'/launch/'+info['key'])
            assert status==200 and 'text/html' in headers['content-type'] and body==(UI/'index.html').read_bytes()
            assets=re.findall(rb'(?:src|href)="\./(assets/[^"]+)"',body)
            assert len(assets)>=2
            for rel in assets:
                path=rel.decode('ascii')
                assert request(anon,base+'/'+path)[0]==403
                a,_,data=request(jar,base+'/'+path)
                assert a==200 and data==(UI/path).read_bytes()
            assert request(jar,base+'/assets/nonexistent.js')[0]==404
            assert request(jar,base+'/api/auth/state')[0]==200
            assert request(jar,base+'/api/accounts')[0]==200
            assert request(jar,base+'/api/unknown-source-path')[0]==404
            assert request(jar,base+'/native-workspace/status')[0]==200
            assert request(jar,base+'/manifest.webmanifest')[0]==200
            # Test revision-specific reconnect without ever using a stale installed process.
            assert info['source_revision']
            test=subprocess.run([sys.executable,'-c','import website; website.open_page=lambda *args: None; assert website.current()'],cwd=BACKEND,env=env)
            assert test.returncode==0
            (state/'running.json').write_text(json.dumps({**info,'source_revision':'different'}))
            test=subprocess.run([sys.executable,'-c','import website; assert not website.current()'],cwd=BACKEND,env=env)
            assert test.returncode==0
            (state/'running.json').write_text(json.dumps(info))
            db=appdata/'FX-TRADING JOURNAL/data/sivaaho.db'
            with sqlite3.connect(db) as c:
                assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
                assert c.execute('select version_num from alembic_version').fetchone()[0]=='0011'
            assert 'PASS: authenticated local HTML and compiled assets verified.' in (state/'startup.log').read_text()
            assert not (state/'native-7.1.1').exists()
            print('PASS: fresh source startup, database migration, authenticated dashboard, JS/CSS byte match, account API, denied unauthenticated requests, missing asset 404 and revision-specific reconnect.')
        finally:
            (state/'stop').touch()
            try:p.wait(timeout=15)
            except subprocess.TimeoutExpired:p.terminate();p.wait(timeout=10)
            if p.returncode not in (0,None):print((state/'startup.log').read_text()[-2500:])
if __name__=='__main__':run()
