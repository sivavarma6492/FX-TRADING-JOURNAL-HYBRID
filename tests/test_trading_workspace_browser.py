"""Isolated browser tests: fixtures never touch a real broker/account."""
import json, threading, time, os
from datetime import datetime, timezone
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'desktop/frontend/dist'
def test_workspace():
    http=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(DIST)))
    threading.Thread(target=http.serve_forever,daemon=True).start()
    try:
      with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('FXJ_CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':1440,'height':950})
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        now=datetime.now(timezone.utc).isoformat()
        def row(id,name,currency,provider):
            return dict(account=dict(id=id,name=name,currency=currency),status='live',live=True,provider=provider,last_live_at=now,balance=5000 if id==1 else 7000,equity=4990 if id==1 else 7010,floating_profit=-10 if id==1 else 10,open_positions=1,open_positions_source='broker',age_seconds=1,balance_source='live',today_pl=-10,today_trades=2)
        rows=[row(1,'Test MT5','USD','mt5'),row(2,'Test Match','EUR','matchtrader')]
        account=dict(id=1,name='Test MT5',login=101,server='Test-Server',broker='Test',platform='MT5',currency='USD',account_type='demo',starting_balance=5000)
        position=dict(ticket=19,symbol='EURUSD.TEST',direction='BUY',volume=.1,price_open=1.123456,price_current=1.12345,sl=1.12,tp=1.13,profit=-10,opened_at=now,risk_amount=15)
        state={'offline':False,'match_offline':False}
        calls=[]
        def route(r):
            from urllib.parse import urlsplit
            path=urlsplit(r.request.url).path
            if path=='/api/phone/session': v=dict(local=True,lan_mode=False,authenticated=True)
            elif path=='/api/auth/state': v=dict(enabled=False,authenticated=True,local=True)
            elif path=='/api/preferences/brand': v=dict(name='SAAHO',tagline='Trading Journal')
            elif path=='/api/preferences': v=dict(scope='all')
            elif path=='/api/accounts/snapshot':
                v=dict(found=True,accounts=[dict(x,status='saved',live=False) if state['offline'] else x for x in rows],totals=None)
            elif path=='/api/mt5/live':
                v=dict(simulated=False,connected=not state['offline'],active_account=account,account=dict(login=101,server='Test-Server'),positions=[position],server_time=datetime.now(timezone.utc).isoformat(),metrics=dict(balance=5000,equity=4990,floating_profit=-10,open_positions=1,open_risk_pct=1,daily_dd_pct=.2,start_of_day_balance=5000,today_series=[]),risk=[dict(key='daily_loss_limit_pct',label='Daily',unit='%',current=.2,limit=3,state='ok',detail=''),dict(key='max_drawdown_pct',label='Drawdown',unit='%',current=1,limit=5,state='ok',detail='')],auto_sync=True,synced_now=True,last_sync_at=now,unread_notifications=0)
            elif path=='/api/matchtrader/status': v=[dict(id=2,status='connected',at=now,positions=[dict(uid='test2',symbol='GOLD.TEST',direction='SELL',lot_size=.2,entry_price=2000,stop_loss=2010,take_profit=1980,net_pl=10)])]
            elif path=='/api/matchtrader/risk': v=[dict(id=2,fresh=True,at=now,daily_remaining=90,overall_remaining=200,rules=[dict(key='daily_loss_limit_pct',limit=3,current=1,unit='%')])]
            elif path=='/api/accounts': v=[dict(id=1,name='Test MT5',currency='USD',broker='Test'),dict(id=2,name='Test Match',currency='EUR',broker='Test')]
            elif path=='/api/risk/calc':
                calls.append(r.request.post_data_json);v=dict(lots=.12,can_trade=True,within_limit=True,actual_risk_amount=50,reward_risk=2,spec_source='mt5')
            elif path.startswith('/api/notifications'): v=dict(items=[],unread=0)
            elif path=='/api/health': v=dict(status='ok',version='7.1.11',database=dict(accounts=2,trades=0))
            else: v={}
            r.fulfill(status=200,content_type='application/json',body=json.dumps(v))
        page.route('**/api/**',route)
        page.add_init_script('window.__fxjNativeShell=true; window.__fxjNativeForex=true; window.__messages=[]; window.chrome={webview:{postMessage:m=>window.__messages.push(m)}}')
        page.goto(f'http://127.0.0.1:{http.server_port}/#/workspace')
        page.get_by_text('EURUSD.TEST',exact=True).wait_for()
        page.get_by_text('MT5 profiles',exact=True).click()
        assert page.evaluate('window.__messages.at(-1)')=={'action':'show-brokers','platform':'mt5'}
        page.get_by_label('Workspace account').select_option('2')
        page.get_by_text('GOLD.TEST',exact=True).wait_for()
        assert page.get_by_text('EURUSD.TEST',exact=True).count()==0
        page.get_by_label('Market structure and planned setup reviewed').check()
        page.get_by_label('Workspace account').select_option('1')
        assert not page.get_by_label('Market structure and planned setup reviewed').is_checked()
        page.get_by_label('Workspace account').select_option('2')
        assert page.get_by_label('Market structure and planned setup reviewed').is_checked()
        page.get_by_label('Workspace account').select_option('1')
        page.get_by_label('Symbol',exact=True).fill('EURUSD.TEST')
        page.get_by_label('Entry',exact=True).fill('1.12')
        page.get_by_label('Stop loss',exact=True).fill('1.11')
        page.get_by_label('Risk %',exact=True).fill('1')
        page.get_by_role('button',name='Calculate position size').click()
        page.get_by_text('0.12 lots',exact=True).wait_for()
        assert calls[-1]['account_id']==1
        future=datetime.fromtimestamp(time.time()+3600,timezone.utc).isoformat()
        page.locator('input[type=file]').set_input_files({'name':'test-fixture-calendar.json','mimeType':'application/json','buffer':json.dumps([dict(title='TEST Upcoming release',country='USD',date=future,impact='High')]).encode()})
        page.get_by_text('TEST Upcoming release',exact=True).wait_for()
        page.get_by_text('Terminal setup',exact=True).click()
        page.get_by_text('Trading Command Center',exact=False).first.click()
        page.get_by_text('TEST Upcoming release',exact=True).wait_for()
        page.set_viewport_size({'width':390,'height':844})
        page.wait_for_timeout(300)
        assert page.locator('.tw').evaluate('(el)=>el.scrollWidth<=el.clientWidth+2'), 'mobile content overflows'
        page.get_by_role('button',name='Clear',exact=True).click()
        state['offline']=True
        page.get_by_role('button',name='Refresh',exact=True).click()
        page.get_by_text('Current position details unavailable.',exact=False).wait_for(timeout=15000)
        assert not errors,errors
        browser.close()
        print('PASS: workspace account isolation, native broker message, per-account checklist, calculator request, calendar import, route persistence, mobile width, offline readings.')
    finally:http.shutdown()
if __name__=='__main__':test_workspace()
