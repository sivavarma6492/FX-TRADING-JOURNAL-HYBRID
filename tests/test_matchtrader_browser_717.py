"""Run against isolated local backend, real built UI, no broker/API credentials.
Usage: python tests/test_matchtrader_browser_717.py /path/to/chromium
Requires playwright and installed backend dependencies.
"""
import os,sys,tempfile,subprocess,socket,time,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    sock=socket.socket();sock.bind(("127.0.0.1",0));port=sock.getsockname()[1];sock.close()
    env={**os.environ,"SIVAAHO_DATA_DIR":tmp,"SIVAAHO_SERVE_UI":"1","SIVAAHO_LAN":"0","FXJ_HOSTED":"0","SIVAAHO_MT5_SIMULATOR":"0"}
    log=Path(tmp)/"server.log"
    with log.open("w") as out:
        proc=subprocess.Popen([sys.executable,"-m","uvicorn","app.main:app","--host","127.0.0.1","--port",str(port)],cwd=root/"windows/app/backend",env=env,stdout=out,stderr=out)
        try:
            url=f"http://127.0.0.1:{port}"
            for i in range(100):
                try:
                    urllib.request.urlopen(url+"/api/auth/state",timeout=1);break
                except Exception:time.sleep(.15)
            else:raise RuntimeError(log.read_text())
            with sync_playwright() as p:
                browser=p.chromium.launch(executable_path=sys.argv[1],args=["--no-sandbox","--disable-dev-shm-usage"])
                page=browser.new_page(viewport={"width":1440,"height":900})
                errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                page.goto(url+"/#/matchtrader")
                page.get_by_role("button",name="Test connection").wait_for(timeout=20000)
                assert page.get_by_role("button",name="Test connection").is_disabled()
                page.get_by_role("button",name="Import statement (no API)").click()
                page.get_by_role("button",name="Download CSV template").wait_for()
                # No fake account or live reading on a brand-new database.
                assert page.get_by_text("No linked Match-Trader API accounts yet.",exact=False).count()==1
                assert page.get_by_role("button",name="Validate and preview").is_disabled()
                # Wide and phone-sized viewports do not overflow the page.
                page.set_viewport_size({"width":390,"height":844})
                page.wait_for_timeout(400)
                assert page.locator("body").evaluate("(e)=>e.scrollWidth<=window.innerWidth+2")
                page.get_by_role("button",name="API connection").click()
                assert page.get_by_role("button",name="Connect and import").is_disabled()
                assert not errors,errors
                browser.close()
            print("PASS: actual built desktop frontend, blank real database, statement/API tabs, disabled connect/preview until inputs, 390px viewport, no page errors")
        finally:
            proc.terminate();proc.wait(timeout=15)
