"""Tests for 7.1.4; no real broker, no credentials, no trading orders.
Windows native view execution is intentionally NOT simulated or reported as passed."""
import sys, os, tempfile, threading, time, sqlite3, shutil, json, urllib.request, urllib.error, http.cookiejar
from pathlib import Path
from unittest.mock import patch
payload=Path(sys.argv[1]).resolve()
previous=Path(sys.argv[2]).resolve()
sys.path.insert(0,str(payload/'app/backend'))
from broker_workspace import validate_terminal_url
import native_workspace as nw
import upgrade_check
for invalid in ['http://broker.example.com/', 'https://localhost/', 'https://127.0.0.1/', 'https://secure.local/', 'https://good.example.com@bad.example.com/', 'https://good.example.com/?token=secret', 'https://good.example.com/#token', 'https://good.example.com:8443/', 'https://good.example.com/%0a', 'https://good.example.com/<script>','javascript:alert(1)']:
    try: nw.normalize({'urls':{'mt5':invalid}})
    except ValueError: pass
    else: raise AssertionError(invalid)
testurls={'mt5':'https://terminal.example.com/login','matchtrader':'https://match.example.com/'}
with tempfile.TemporaryDirectory() as work:
    state=Path(work)
    conf=nw.normalize({'urls':testurls,'platform':'matchtrader','preferences':{'sivaaho.appearance':'{}','secret':'DO_NOT_COPY'},'enabled':True})
    nw.save(state,conf)
    assert nw.settings(state)['urls']==testurls
    assert nw.settings(state)['preferences']['sivaaho.appearance']=='{}'
    assert 'secret' not in nw.settings(state)['preferences']
    assert nw.settings(state)['platform']=='matchtrader'
    nw.update(state,{'urls':{**testurls,'mt5':'https://terminal2.example.com/'}})
    assert nw.settings(state)['enabled'] and nw.settings(state)['urls']['mt5']=='https://terminal2.example.com/'
    with patch.object(nw.sys,'platform','win32'),patch.object(nw,'ready',return_value=True):
        (state/'native-disabled').touch()
        assert nw.status(state)['state']=='error'
        assert not nw.launch(state,'http://127.0.1.1:38541/launch/abc')
    assert nw.status(state)['state']=='unsupported'
print('PASS safe URL checks, independently persisted addresses, preference allowlist, native fallback and retained enabled state',flush=True)
with tempfile.TemporaryDirectory() as work:
    root=Path(work)/'install';(root/'versions').mkdir(parents=True)
    (root/'versions/7.1.4').symlink_to(payload)
    old=root/'versions/7.1.3';old.mkdir()
    shutil.copyfile(previous/'FXJournal.exe',old/'FXJournal.exe')
    shutil.copyfile(previous/'FXJournal.exe',root/'FXJournal.exe')
    data=Path(work)/'data';data.mkdir()
    db=data/'sivaaho.db'
    with sqlite3.connect(db) as con:
        con.execute('create table sample(value text)');con.execute("insert into sample values ('existing record')")
    before=db.read_bytes();(data/'settings.json').write_text('{"preserved":true}')
    n,backup,changed=upgrade_check.upgrade(root,data)
    assert n>3000 and changed==['7.1.3'] and db.read_bytes()==before and (data/'settings.json').read_text()=='{"preserved":true}'
    with sqlite3.connect(backup) as con:assert con.execute('select value from sample').fetchone()==('existing record',)
    assert (old/'FXJournal.exe').read_bytes()==(payload/'FXJournal-forward.exe').read_bytes()
    print('PASS upgrade from 7.1.3, manifest, verified backup and intact database/settings',n,flush=True)
with tempfile.TemporaryDirectory() as tmp:
    os.environ.update(APPDATA=tmp,LOCALAPPDATA=tmp)
    import website
    out=sys.__stdout__
    website.check_build()
    urls=[];website.open_page=lambda p,k:urls.append(f'http://127.0.1.1:{p}/launch/{k}')
    threading.Thread(target=website.run,daemon=True).start()
    try:
        for _ in range(150):
            if urls: break
            time.sleep(.15)
        assert urls,'launcher failed'
        main=urls[0].split('/launch')[0]
        jar=http.cookiejar.CookieJar()
        anon=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        auth=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(jar))
        def request(client,url,body=None,headers=None):
            return client.open(urllib.request.Request(url,data=json.dumps(body).encode() if body is not None else None,headers=headers or {}),timeout=8)
        def denied(client,url,code,body=None,headers=None):
            try: request(client,url,body,headers)
            except urllib.error.HTTPError as ex:assert ex.code==code,(url,ex.code,ex.read())
            else: raise AssertionError(url)
        with request(auth,urls[0]) as r: assert r.headers['X-FX-Build']=='7.1.4'
        denied(anon,main+'/native-workspace/status',403)
        with request(auth,main+'/native-workspace/status') as r: assert json.load(r)['state']=='unsupported'
        denied(auth,main+'/native-workspace/save',403,{'urls':testurls})
        headers={'Origin':main,'Content-Type':'application/json','X-Journal-Native':'1'}
        denied(auth,main+'/native-workspace/enable',400,{'urls':testurls},headers)
        denied(auth,main+'/native-workspace/enable',400,{'urls':testurls,'consent':True},headers)
        with request(auth,main+'/native-workspace/save',{'urls':testurls},headers) as r: assert json.load(r)['urls']==testurls
        with request(auth,main+'/chart-origin') as r:isolated=json.load(r)['origin']
        denied(anon,isolated+'/api/accounts',404)
        with request(anon,isolated+'/terminal-chart.html') as r:assert 'tradingview' in r.read().decode().lower()
        print('PASS real local HTTP: session/origin/consent guards, persistent configuration, existing isolated charts',file=out,flush=True)
        from playwright.sync_api import sync_playwright, expect
        with sync_playwright() as p:
            b=p.chromium.launch(executable_path=sys.argv[3],args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
            # Shim only the native bridge for frontend contract testing; actual native WebView2 host is not executed.
            page=b.new_page(viewport={'width':1440,'height':1000})
            page.add_init_script("Object.defineProperty(window,'__fxjNativeShell',{value:true});window.__sent=[];window.chrome=window.chrome||{};window.chrome.webview={postMessage:v=>window.__sent.push(v)};")
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(urls[0]);page.get_by_text('Dashboard',exact=True).first.wait_for()
            page.evaluate("location.hash='/workspace'")
            page.get_by_role('heading',name='Trading Workspace',exact=True).wait_for()
            inp=page.get_by_label('Official Web Terminal address')
            confirm=page.get_by_role('checkbox',name='I verified',exact=False)
            save=page.get_by_role('button',name='Save terminal address')
            inp.fill('http://localhost/');confirm.check();save.click();page.get_by_role('alert').wait_for()
            inp.fill(testurls['mt5']);confirm.check();save.click()
            expect(page.get_by_role('link',name='Open official site')).to_have_attribute('href',testurls['mt5'])
            page.get_by_role('button',name='Open permanent terminal').click()
            assert page.evaluate('window.__sent.at(-1)')=={'action':'open','platform':'mt5','url':testurls['mt5']}
            page.get_by_role('tab',name='Match-Trader',exact=False).click()
            expect(inp).to_have_value('')
            inp.fill(testurls['matchtrader']);confirm.check();save.click()
            expect(page.get_by_role('link',name='Open official site')).to_have_attribute('href',testurls['matchtrader'])
            page.get_by_role('button',name='Open permanent terminal').click()
            assert page.evaluate('window.__sent.at(-1)')=={'action':'open','platform':'matchtrader','url':testurls['matchtrader']}
            page.evaluate("location.hash='/'")
            page.get_by_role('heading',name='Dashboard',exact=True).wait_for(timeout=10000) if page.get_by_role('heading',name='Dashboard',exact=True).count() else page.wait_for_timeout(500)
            page.evaluate("location.hash='/workspace'")
            page.get_by_role('heading',name='Trading Workspace',exact=True).wait_for()
            expect(inp).to_have_value(testurls['matchtrader'])
            page.reload();page.get_by_role('heading',name='Trading Workspace',exact=True).wait_for();expect(inp).to_have_value(testurls['matchtrader'])
            page.get_by_role('tab',name='MetaTrader 5',exact=False).click()
            expect(inp).to_have_value(testurls['mt5'])
            page.get_by_role('button',name='Forget address').click();expect(inp).to_have_value('')
            expect(page.get_by_role('button',name='Open permanent terminal')).to_be_disabled()
            assert page.evaluate('window.__sent.at(-1)')=={'action':'forget','platform':'mt5'}
            assert nw.settings(website.state)['urls']=={'mt5':'','matchtrader':testurls['matchtrader']}
            assert not errors,errors
            page.set_viewport_size({'width':360,'height':800})
            assert page.locator('.app-main').evaluate('e=>e.scrollWidth<=e.clientWidth+2')
            print('PASS browser: save both URLs, go to dashboard and return, restore last platform, reload, forget, native message contract, 360px fit (bridge test only)',file=out,flush=True)
            b.close()
        website.stop.touch()
    except BaseException:
        import traceback;traceback.print_exc(file=sys.__stderr__);sys.__stderr__.flush()
        if website.log.exists(): print(website.log.read_text()[-3000:],file=sys.__stderr__,flush=True)
        os._exit(1)
    os._exit(0)
