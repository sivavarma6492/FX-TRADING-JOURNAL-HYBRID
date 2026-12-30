"""Isolated test fixture for wrapper security, terminal selection and upgrades.
No real provider credentials, data, order submission or network login."""
import sys, os, tempfile, threading, time, sqlite3, shutil, json, urllib.request, urllib.error, http.cookiejar
from pathlib import Path
from urllib.parse import quote
payload=Path(sys.argv[1]).resolve()
previous=Path(sys.argv[2]).resolve()
sys.path.insert(0,str(payload/'app/backend'))
from broker_workspace import validate_terminal_url, document
import upgrade_check
for invalid in ['http://broker.example.com/', 'https://localhost/', 'https://127.0.0.1/', 'https://secure.local/', 'https://good.example.com@bad.example.com/', 'https://good.example.com/?token=secret', 'https://good.example.com/#token', 'https://good.example.com:8443/', 'https://good.example.com/%0a', 'https://good.example.com/<script>','javascript:alert(1)']:
    try:validate_terminal_url(invalid)
    except ValueError:pass
    else:raise AssertionError(invalid)
assert validate_terminal_url('https://terminal.example.com/login')==('https://terminal.example.com/login','https://terminal.example.com')
print('PASS public URL validation and rejection of insecure/credential-bearing URLs',flush=True)
with tempfile.TemporaryDirectory() as work:
    root=Path(work)/'install';(root/'versions').mkdir(parents=True)
    (root/'versions/7.1.0').symlink_to(payload)
    old=root/'versions/7.0.8';old.mkdir()
    shutil.copyfile(previous/'FXJournal.exe',old/'FXJournal.exe')
    shutil.copyfile(previous/'FXJournal.exe',root/'FXJournal.exe')
    data=Path(work)/'data';data.mkdir()
    db=data/'sivaaho.db'
    with sqlite3.connect(db) as con:con.execute('create table sample(value text)');con.execute("insert into sample values ('existing record')")
    before=db.read_bytes();(data/'settings.json').write_text('{"preserved":true}')
    n,backup,changed=upgrade_check.upgrade(root,data)
    assert n>3000 and changed==['7.0.8'] and db.read_bytes()==before and (data/'settings.json').read_text()=='{"preserved":true}'
    with sqlite3.connect(backup) as con:assert con.execute('select value from sample').fetchone()==('existing record',)
    assert (old/'FXJournal.exe').read_bytes()==(payload/'FXJournal-forward.exe').read_bytes()
    print('PASS upgrade manifest, previous launcher, verified backup and unchanged database/settings',n,flush=True)
with tempfile.TemporaryDirectory() as tmp:
    os.environ.update(APPDATA=tmp,LOCALAPPDATA=tmp)
    import website
    out=sys.__stdout__
    website.check_build()
    urls=[];website.open_page=lambda p,k:urls.append(f'http://127.0.1.1:{p}/launch/{k}')
    threading.Thread(target=website.run,daemon=True).start()
    try:
      for _ in range(150):
        if urls:break
        time.sleep(.15)
      assert urls,'launcher failed'
      main=urls[0].split('/launch')[0]
      jar=http.cookiejar.CookieJar()
      anon=urllib.request.build_opener(urllib.request.ProxyHandler({}))
      auth=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(jar))
      def request(client,url):return client.open(url,timeout=8)
      def denied(client,url,code):
        try:request(client,url)
        except urllib.error.HTTPError as ex:assert ex.code==code,(url,ex.code)
        else:raise AssertionError(url)
      with request(auth,urls[0]) as r:assert r.headers['X-FX-Build']=='7.1.0'
      with request(auth,main+'/chart-origin') as r:isolated=json.load(r)['origin']
      denied(anon,main+'/chart-origin',403);denied(anon,isolated+'/api/accounts',404);denied(anon,isolated+'/broker-terminal.html?url='+quote('http://localhost/'),400)
      with request(anon,isolated+'/broker-terminal.html?url='+quote('https://terminal.example.com/login')) as r:
        csp=r.headers['Content-Security-Policy'];html=r.read().decode()
        assert 'frame-src https://terminal.example.com;' in csp and 'frame-ancestors '+main in csp
        assert 'sandbox="allow-scripts allow-forms allow-same-origin allow-popups"' in html
        assert '<script' not in html and 'no-referrer' in html
      with request(anon,isolated+'/terminal-chart.html') as r:assert 'tradingview' in r.read().decode().lower()
      print('PASS real sockets: isolated provider wrapper, strict origin CSP, no journal APIs, existing chart shell',file=out,flush=True)
      from playwright.sync_api import sync_playwright
      with sync_playwright() as p:
        b=p.chromium.launch(executable_path=sys.argv[3],args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
        page=b.new_page(viewport={'width':1440,'height':1000})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda m:print('CONSOLE',m.type,m.text[:400],file=out,flush=True) if m.type=='error' else None)
        page.on('requestfailed',lambda r:print('FAILED REQUEST',r.url,r.failure,file=out,flush=True))
        # Use explicitly labeled HTML fixture, never impersonate a real provider.
        page.route('https://terminal.example.com/**',lambda route:route.fulfill(status=200,content_type="text/html; charset=utf-8",body='<h1>Isolated test fixture - no broker connection</h1>'))
        page.goto(urls[0]);page.get_by_text('Dashboard',exact=True).first.wait_for()
        page.evaluate("location.hash='/workspace'")
        page.get_by_role('heading',name='Trading Workspace',exact=True).wait_for()
        inp=page.get_by_label('Official Web Terminal address')
        inp.fill('http://localhost/');page.get_by_role('checkbox',name='I verified',exact=False).check();page.get_by_role('button',name='Save terminal address').click();page.get_by_role('alert').wait_for()
        inp.fill('https://terminal.example.com/login');page.get_by_role('checkbox',name='I verified',exact=False).check();page.get_by_role('button',name='Save terminal address').click()
        assert page.get_by_role('link',name='Open official site').get_attribute('href')=='https://terminal.example.com/login'
        page.get_by_role('button',name='Open inside journal').click()
        page.locator('.broker-frame').wait_for()
        page.wait_for_timeout(3000)
        print('FRAME URLS',[(f.url,f.name) for f in page.frames],file=out,flush=True)
        page.frame_locator('.broker-frame').frame_locator('iframe').get_by_text('Isolated test fixture - no broker connection').wait_for(timeout=8000)
        page.get_by_role('button',name='Expand',exact=True).click();assert page.locator('.broker-expanded').count()==1
        page.keyboard.press('Escape');assert page.locator('.broker-expanded').count()==0
        page.get_by_role('tab',name='Match-Trader').click();assert page.locator('.broker-frame').count()==0 and inp.input_value()==''
        inp.fill('https://match.example.com/');page.get_by_role('checkbox',name='I verified',exact=False).check();page.get_by_role('button',name='Save terminal address').click()
        page.get_by_role('tab',name='MetaTrader 5').click();assert inp.input_value()=='https://terminal.example.com/login'
        page.reload();page.get_by_role('heading',name='Trading Workspace',exact=True).wait_for();assert inp.input_value()=='https://terminal.example.com/login'
        page.set_viewport_size({'width':360,'height':800})
        assert page.locator('.app-main').evaluate('e=>e.scrollWidth<=e.clientWidth+2')
        page.get_by_role('button',name='Forget address').click();assert inp.input_value()=='' and page.get_by_role('button',name='Open inside journal').count()==1 and page.get_by_role('button',name='Open inside journal').is_disabled()
        assert not errors,errors
        print('PASS browser: validation, independent saved URLs, provider isolation, actual nested frame fixture, expand, reload, forget, 360px fit',file=out,flush=True)
        b.close()
      website.stop.touch()
    except BaseException:
      import traceback;traceback.print_exc(file=sys.__stderr__);sys.__stderr__.flush();os._exit(1)
    os._exit(0)
