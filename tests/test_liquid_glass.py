"""Exercise real built UI, no broker logins or real user data. Windows native host and
physical Android rendering are separate acceptance tests."""
import sys, os, tempfile, threading, time, sqlite3, shutil, json, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
payload=Path(sys.argv[1]).resolve()
previous=Path(sys.argv[2]).resolve()
outdir=Path(sys.argv[4]).resolve();outdir.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(payload/'app/backend'))
import upgrade_check
import native_workspace as nw
with tempfile.TemporaryDirectory() as work:
    root=Path(work)/'install';(root/'versions').mkdir(parents=True)
    (root/'versions/7.1.4').symlink_to(payload)
    old=root/'versions/7.1.3';old.mkdir()
    shutil.copyfile(previous/'FXJournal.exe',old/'FXJournal.exe')
    shutil.copyfile(previous/'FXJournal.exe',root/'FXJournal.exe')
    data=Path(work)/'data';data.mkdir()
    db=data/'sivaaho.db'
    with sqlite3.connect(db) as con:
        con.execute('create table sample(value text)')
        con.execute("insert into sample values ('existing record')")
    before=db.read_bytes()
    (data/'settings.json').write_text('{"preserved":true}')
    conf={'urls':{'mt5':'https://terminal.example.com/','matchtrader':'https://match.example.com/'},'enabled':True,'platform':'matchtrader'}
    nw.save(data,nw.normalize(conf));native=(data/'native-workspace.json').read_bytes()
    n,backup,changed=upgrade_check.upgrade(root,data)
    assert n>3000 and changed==['7.1.3'] and db.read_bytes()==before and (data/'settings.json').read_text()=='{"preserved":true}'
    assert (data/'native-workspace.json').read_bytes()==native and nw.paths(data)[0].name=='native-7.1.1'
    with sqlite3.connect(backup) as con:assert con.execute('select value from sample').fetchone()==('existing record',)
    print('PASS upgrade from 7.1.3, verified DB backup and untouched DB/settings/native workspace; reused native host path',n,flush=True)
SKINS=[("Sculpted 3D · Lime","clay-3d"),("Sculpted 3D · Lavender","lavender-3d"),("Premium Glass","premium"),("Professional Light","pro-light"),("Professional Dark","pro-dark"),("Classic Navy","classic"),("Pastel Clay","pastel"),("Clean Glass","clean"),("Aurora Glass","aurora"),("Prism 3D Glass","prism"),("Skyline Glass","skyline"),("Pearl Glass","pearl"),("Legacy Classic · 5.5.1","legacy"),("Midnight Glass","midnight")]
SAMPLE="""()=>{const c=document.querySelector('#fx-liquid-water');if(!c||c.style.display==='none')return null;
 const ctx=c.getContext('2d'),v=ctx.getImageData(0,0,c.width,c.height).data;
 let sum=0,non=0,hash=0,top=0;for(let i=3;i<v.length;i+=4){sum+=v[i];if(i<Math.floor(c.height*.65)*c.width*4)top+=v[i];if(v[i]){non++;hash=(Math.imul(hash,31)+v[i]+v[i-1]+i)|0}}
 const el=document.querySelector('[data-fluid-active="true"]');const r=el?.getBoundingClientRect();const cs=el&&getComputedStyle(el);
 return {non,sum,hash,top,width:c.width,height:c.height,pointers:getComputedStyle(c).pointerEvents,aria:c.getAttribute('aria-hidden'),geometry:el?{translate:cs.translate,scale:cs.scale,radius:cs.borderRadius,left:r.left,top:r.top,width:r.width,height:r.height}:null};}"""
def inspect(page):
    sample=page.evaluate(SAMPLE)
    assert sample and sample['non']>20 and sample['sum']>100,sample
    assert sample['pointers']=='none' and sample['aria']=='true'
    assert sample['width']*sample['height']<660000
    return sample
def move(page,loc,touch=False):
    loc.scroll_into_view_if_needed();page.wait_for_timeout(100)
    r=loc.bounding_box();assert r
    xx=r['x']+min(80,r['width']/2); yy=r['y']+min(28,r['height']/2)
    if touch:page.touchscreen.tap(xx,yy)
    else:
        page.mouse.move(xx+10,yy+5);page.mouse.move(xx,yy,steps=3)
    page.wait_for_timeout(370)
    return inspect(page)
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
        with sync_playwright() as p:
            b=p.chromium.launch(executable_path=sys.argv[3],args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
            page=b.new_page(viewport={'width':1440,'height':1000})
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(urls[0]);page.get_by_text('Dashboard',exact=True).first.wait_for()
            page.evaluate("location.hash='/appearance'")
            page.get_by_role('heading',name='Liquid Glass effects',exact=True).wait_for()
            sample=page.locator('[data-liquid-surface]').first
            toggle=page.get_by_role('checkbox',name='Liquid Glass in all themes')
            expect(toggle).to_be_checked()
            # Old high settings migrate to calmer defaults, without forcing on the effect.
            page.evaluate("""()=>{let a=JSON.parse(localStorage.getItem('sivaaho.appearance'));delete a.liquidRelease;a.liquidStyle="waves";delete a.liquidQuiet;a.liquidIntensity=42;a.liquidSpeed=35;a.liquidGlow=36;a.liquidMotion=false;localStorage.setItem('sivaaho.appearance',JSON.stringify(a))}""")
            prevskin=page.locator('html').get_attribute('data-skin')
            page.reload();page.get_by_role('heading',name='Liquid Glass effects',exact=True).wait_for()
            expect(toggle).not_to_be_checked()
            assert page.locator('html').get_attribute('data-skin')==prevskin
            assert page.locator('html').get_attribute('data-liquid-style')=='fluid'
            assert page.locator('html').get_attribute('data-liquid-intensity')=='65'
            assert page.locator('html').get_attribute('data-liquid-speed')=='50'
            assert page.locator('html').get_attribute('data-liquid-glow')=='48'
            expect(page.get_by_role('checkbox',name='Quiet charts and tables')).to_be_checked()
            toggle.check()
            print('PASS 7.1.3 default edge waves upgrade to full-panel fluid; disabled choice and theme retained',file=out,flush=True)
            # User settings survive every theme selection, not just reload.
            slider=page.get_by_role('slider',name='Water effect intensity')
            slider.fill('65')
            for label,skin in SKINS:
                page.locator('.studio-theme').filter(has_text=label).click()
                assert page.locator('html').get_attribute('data-skin')==skin
                assert page.locator('html').get_attribute('data-liquid-motion')=='true'
                assert page.locator('html').get_attribute('data-liquid-intensity')=='65'
                first=move(page,sample)
                # Compositing glass themes in a headless VM can skip a frame.
                # Sweep to a different interior point and wait for a genuinely
                # changed painted frame; still require geometry + pixel changes.
                r=sample.bounding_box()
                page.mouse.move(r['x']+r['width']*.72,r['y']+r['height']*.72,steps=6)
                page.wait_for_timeout(230)
                second=inspect(page)
                for _ in range(4):
                    if first['hash']!=second['hash']:break
                    page.wait_for_timeout(100);second=inspect(page)
                assert first['hash']!=second['hash'],(skin,first,second,errors)
                assert first["top"]>100 and second["top"]>100,(skin,first,second)
                assert first['geometry'] and second['geometry'],(skin,first,second)
                assert first['geometry']['scale']!='none' and first['geometry']['radius']!=second['geometry']['radius'],(skin,first,second)
                print('  actual elastic DOM geometry and full height wave',first['geometry']['translate'],first['geometry']['scale'],file=out,flush=True)
                print('PASS full-panel changing surface and geometry',skin,'theme',page.locator('html').get_attribute('data-theme'),file=out,flush=True)
                if skin in ('lavender-3d','classic','clean'):
                    page.screenshot(path=str(outdir/('liquid-'+skin+'.png')))
            # Verify selectable styles and quiet data-surface option.
            select=page.get_by_role('combobox',name='Water effect style')
            select.select_option('waves');assert move(page,sample)['top']==0
            select.select_option('shimmer');assert move(page,sample)['top']==0
            select.select_option('ripple');assert move(page,sample)['top']>0
            page.reload();page.get_by_role('heading',name='Liquid Glass effects',exact=True).wait_for()
            expect(select).to_have_value('ripple')
            select.select_option('fluid')
            # Verify actual geometry follows cursor on both axes and settles exactly.
            sample.scroll_into_view_if_needed();page.wait_for_timeout(120)
            page.evaluate("window.dispatchEvent(new Event('blur'))")
            rest=sample.evaluate("e=>({style:e.getAttribute('style'),width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height,radius:getComputedStyle(e).borderRadius})")
            r=sample.bounding_box()
            page.mouse.move(r['x']+r['width']*.18,r['y']+r['height']*.25)
            page.wait_for_timeout(400);left=inspect(page)['geometry']
            page.mouse.move(r['x']+r['width']*.82,r['y']+r['height']*.75,steps=15)
            page.wait_for_timeout(400);right=inspect(page)['geometry']
            assert left and right and left['left']<right['left'] and left['top']<right['top'],(left,right)
            assert right['radius']!=rest['radius'] and right['width']!=rest['width'],(right,rest)
            page.wait_for_timeout(1850)
            settled=sample.evaluate("e=>({style:e.getAttribute('style'),width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height,radius:getComputedStyle(e).borderRadius})")
            assert not sample.get_attribute('data-fluid-active') and settled['radius']==rest['radius'] and abs(settled['width']-rest['width'])<.2,(rest,settled)
            print('PASS true panel geometry follows pointer on X and Y and restores after idle',file=out,flush=True)
            # Test-only DOM fixture, not financial data.
            sample.evaluate('(e)=>{const t=document.createElement("table");t.id="quiet-test-table";t.style.cssText="width:100%;height:35px";t.innerHTML="<tbody><tr><td>Test data surface</td></tr></tbody>";e.append(t)}')
            t=page.locator('#quiet-test-table')
            t.scroll_into_view_if_needed();t.hover();page.wait_for_timeout(350)
            assert page.evaluate(SAMPLE) is None
            quiet=page.get_by_role('checkbox',name='Quiet charts and tables')
            quiet.uncheck();move(page,t)
            quiet.check()
            t.evaluate('e=>e.remove()')
            sample.scroll_into_view_if_needed()
            res=sample.evaluate("""async e=>{window.dispatchEvent(new Event('blur'));const r=e.getBoundingClientRect();e.dispatchEvent(new PointerEvent('pointermove',{bubbles:true,clientX:r.left+30,clientY:r.top+20,pointerType:'mouse'}));const now=document.querySelector('#fx-liquid-water');const immediate=!now||now.style.display==='none';await new Promise(r=>setTimeout(r,25));const c=document.querySelector('#fx-liquid-water');const before=!c||c.style.display==='none';window.dispatchEvent(new Event('blur'));return immediate&&before}""")
            assert res
            print('PASS optional styles, saved style, quiet table, and short-hover delay',file=out,flush=True)
            # Both disabling and reduced motion completely suppress rendering.
            toggle.uncheck();movebox=sample.bounding_box()
            sample.scroll_into_view_if_needed();sample.hover();page.wait_for_timeout(240)
            assert page.locator('#fx-liquid-water').evaluate("e=>e.style.display")=='none'
            page.reload();page.get_by_role('heading',name='Liquid Glass effects',exact=True).wait_for()
            expect(toggle).not_to_be_checked();expect(slider).to_have_value('65')
            toggle.check();page.emulate_media(reduced_motion='reduce')
            sample.hover();page.wait_for_timeout(240);assert page.locator('#fx-liquid-water').count()==0 or page.locator('#fx-liquid-water').evaluate("e=>e.style.display")=='none'
            page.emulate_media(reduced_motion='no-preference')
            page.get_by_role('checkbox',name='Liquid performance mode').check()
            first=move(page,sample)
            assert first['width']*first['height']<225000
            # On nav / whole new page the common delegated engine remains active.
            page.evaluate("location.hash='/'")
            page.locator('.hud-dashboard .hud-metric').first.wait_for()
            metric=page.locator('.hud-dashboard .hud-metric').first
            move(page,metric)
            page.locator('.app-sidebar .nav-link').first.hover()
            page.wait_for_timeout(370);inspect(page)
            page.evaluate("location.hash='/workspace'")
            page.get_by_role('heading',name='Trading Workspace',exact=True).wait_for()
            move(page,page.locator('.broker-setup').first)
            page.wait_for_timeout(2050);assert page.locator('#fx-liquid-water').evaluate("e=>e.style.display")=='none'
            assert not errors,errors
            print('PASS persistent controls, actual disable, reduced motion, performance pixel cap, dashboard/sidebar/workspace, idle suspension and no JS errors',file=out,flush=True)
            phone=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
            phone_errors=[];phone.on('pageerror',lambda e:phone_errors.append(str(e)))
            phone.goto(urls[0]);phone.locator('.hud-dashboard').wait_for()
            phone.evaluate("location.hash='/appearance'");phone.get_by_role('heading',name='Liquid Glass effects',exact=True).wait_for()
            assert move(phone,phone.locator('[data-liquid-surface]').first,touch=True)['geometry']
            assert phone.locator('.app-main').evaluate('e=>e.scrollWidth<=e.clientWidth+2')
            assert not phone_errors,phone_errors
            print('PASS mobile touch wave and no horizontal overflow (browser emulation)',file=out,flush=True)
            # Android native standalone appearance uses its actual generated bundle.
            android=Path('stage/android/assets/appearance.html').resolve()
            standalone=b.new_page(viewport={'width':390,'height':844},has_touch=True)
            standalone.goto(android.as_uri())
            standalone.get_by_role('heading',name='Liquid Glass effects',exact=True).wait_for()
            assert move(standalone,standalone.locator('[data-liquid-surface]').first,touch=True)['geometry']
            print('PASS generated Android appearance standalone tap and visible effect in Chromium',file=out,flush=True)
            b.close()
        website.stop.touch()
    except BaseException:
        import traceback;traceback.print_exc(file=sys.__stderr__);sys.__stderr__.flush();os._exit(1)
    os._exit(0)
