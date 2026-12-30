"""Private, local browser launcher. The system browser is opened after startup."""
import os, sys, secrets, time, socket, threading, traceback, webbrowser, json
import logging, http.client, hmac, subprocess
from pathlib import Path

state = Path(os.environ['LOCALAPPDATA']) / 'FXJournalWeb'
state.mkdir(parents=True, exist_ok=True)
log = state / 'startup.log'
if log.exists() and log.stat().st_size > 2_000_000:
    try:
        log.replace(state / 'previous.log')
    except OSError:
        pass
sys.stdout = sys.stderr = log.open('a', encoding='utf8', buffering=1)
info = state / 'running.json'
stop = state / 'stop'
data = Path(os.environ['APPDATA']) / 'FX-TRADING JOURNAL' / 'data'

def message(s):
    if sys.platform == 'win32':
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, s, 'FX Journal Desktop Link' if 'DESKTOP LINK' in s else 'FX Trading Journal', 0x10040)

def open_page(port, key):
    url = f'http://127.0.1.1:{port}/launch/{key}'
    if sys.platform == 'win32':
        import native_workspace
        if native_workspace.launch(state,url):
            return
        # Launch a dedicated browser app window. No command prompt or browser address bar.
        # Use a separate browser profile for the journal; it does not access the user's normal browser data.
        candidates = []
        import winreg
        for executable in ('msedge.exe', 'chrome.exe'):
            for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
                for view in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
                    try:
                        with winreg.OpenKey(hive, 'SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\App Paths\\' + executable, 0, winreg.KEY_READ | view) as reg:
                            candidates.append(Path(winreg.QueryValueEx(reg, None)[0].strip('"')))
                    except (OSError, TypeError):
                        pass
        for base in ('ProgramFiles(x86)', 'ProgramFiles', 'LOCALAPPDATA'):
            root = os.environ.get(base)
            if root:
                candidates.extend(Path(root) / suffix for suffix in (
                    'Microsoft/Edge/Application/msedge.exe', 'Google/Chrome/Application/chrome.exe'))
        for executable in dict.fromkeys(candidates):
            if executable.is_file():
                try:
                    profile = Path(os.environ['LOCALAPPDATA']) / 'FXJournalWeb' / 'HybridBrowser541'
                    subprocess.Popen([str(executable), '--app=' + url, '--user-data-dir=' + str(profile),
                        '--no-first-run', '--no-default-browser-check', '--disable-background-mode'],
                        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                        creationflags=subprocess.CREATE_NO_WINDOW)
                    return
                except OSError:
                    continue
        # Keep the journal usable on a PC without Edge or Chrome.
        os.startfile(url)
    elif not webbrowser.open(url):
        raise RuntimeError('Could not open default browser')

BUILD = '7.1.11'
SOURCE_RELEASE = '7.2.1-standalone'
UI_DIR = Path(__file__).resolve().parents[1] / 'dist'

def source_revision():
    # Do not reconnect a source checkout to a different installed build that
    # happens to use the same legacy database/runtime version.
    import hashlib
    base = Path(__file__).resolve().parent
    files = [Path(__file__), UI_DIR / 'index.html', base / 'app/main.py',
             base / 'native_workspace.py', base / 'native_shell/JournalHost.cs']
    h = hashlib.sha256()
    for f in files:
        h.update(f.read_bytes())
    return h.hexdigest()

def check_build():
    import hashlib
    ui = UI_DIR
    for name,digest in {'assets/index-C7RLgosQ.css': '2a5628bb9f30531c70c08613b201765606c321afcbb52b349b6d4e0fa6f19617', 'assets/index-YwY2kzAe.js': '50591c8af01609b3fae9a710a57ca95daf1624a2c717f72f0a4563375a154fb0', 'icon-192.png': 'bf772b28308a6ef9fb383051bb79797fcf60be07588931af2b3a2819bbad2ca3', 'icon-512.png': 'db575bebad978ff018bd1c2cfaafecfa293fb1ab7d9b5dc8409d3bbb4f29a41e', 'index.html': 'aa0094e645bba5e44f453d1bc4a691cae5083cbab50116d7091366c5394d5fac', 'manifest.webmanifest': '88ee32e1e1672a42950540cd7f5403e828cbec7e9b4ffebaceaf1245e38f0b9a'}.items():
        f=ui/name
        if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()!=digest:
            raise RuntimeError('Compiled journal files missing or altered: ' + str(f) +
                               '. Extract the complete source ZIP including windows/app/dist.')

def current():
    try:
        meta = json.loads(info.read_text())
        if meta.get('build') != BUILD or meta.get('source_revision') != source_revision():
            return False
        port, key = meta['port'], meta['key']
        nonce = secrets.token_hex(16)
        conn = http.client.HTTPConnection('127.0.1.1', port, timeout=2)
        conn.request('GET', '/ping/' + nonce)
        reply = conn.getresponse()
        result = reply.read(100)
        if reply.getheader('X-FX-Build') != BUILD or reply.getheader('X-FX-Revision') != source_revision():
            conn.close()
            return False
        conn.close()
        if hmac.compare_digest(result, hmac.digest(key.encode(),nonce.encode(),'sha256').hex().encode()):
            open_page(port,key)
            return True
    except Exception:
        pass
    return False

def run():
    print('Starting journal build',BUILD,SOURCE_RELEASE,'from',Path(__file__).resolve(),flush=True)
    if current():
        return
    revision = source_revision()
    if '--setup-native' in sys.argv:
        import native_workspace
        try:
            native_workspace.prepare_source_native(state)
        except Exception as exc:
            print("Native setup failed:", type(exc).__name__, str(exc), flush=True)
            message("Native setup failed. Check WebView2 Runtime, .NET Framework and Internet. See "+str(log)+". No broker data was removed. The journal will open in browser mode if native mode is not available.")
    import uvicorn
    from starlette.staticfiles import StaticFiles
    from starlette.exceptions import HTTPException as StaticHTTPException
    from starlette.responses import PlainTextResponse, RedirectResponse, Response, JSONResponse
    from starlette.requests import Request
    sock = socket.socket()
    if sys.platform == 'win32':
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
    try:
        sock.bind(('127.0.1.1', 38541))
    except OSError:
        sock.bind(('127.0.1.1', 0))
    port = sock.getsockname()[1]
    origin = f'http://127.0.1.1:{port}'
    # Preserve the journal's established browser origin and settings. The
    # chart uses an actual independent IPv4 loopback socket, not localhost.
    chart_sock = socket.socket()
    try:
        if sys.platform == 'win32':
            chart_sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        chart_sock.bind(('127.0.0.1', 0))
        chart_addr = chart_sock.getsockname()
        chart_origin = f'http://127.0.0.1:{chart_addr[1]}'
    except OSError:
        chart_sock.close()
        chart_sock = None
        chart_addr = None
        chart_origin = None
        print('Chart loopback socket unavailable; journal will still start.', flush=True)
    key = secrets.token_hex(32)
    session = secrets.token_hex(32)
    os.environ.update(FXJ_CLOUD_WORKER='1',FXJ_HOSTED='0',FXJ_SYNC_INTERVAL_MINUTES='5',SIVAAHO_PORT=str(port), SIVAAHO_LAN='0', SIVAAHO_DESKTOP='1',
        SIVAAHO_SERVE_UI='1', SIVAAHO_DATA_DIR=str(data), SIVAAHO_MT5_SIMULATOR='0',
        SIVAAHO_UI_DIR=str(UI_DIR))
    os.environ.pop('SIVAAHO_DESKTOP_TOKEN',None)
    from app import config
    config.ALLOWED_ORIGINS[:] = [origin]
    from app.main import app
    # Explicitly serve the actual distribution packaged beside this script.
    # Do not depend on an installed runtime's path or mount fallback for the
    # top-level journal, even if a different ASGI config was imported earlier.
    desktop_ui = StaticFiles(directory=UI_DIR, html=True, check_dir=True)
    activity = [time.monotonic()]
    import pair
    link=pair.Link(port,session,state,host=sock.getsockname()[0])
    outbound=pair.Outbound(link,state)
    link_lock=threading.Lock()
    def show_pairing():
        try:
            link.dialog()
        except Exception:
            traceback.print_exc()
            message('Unable to start phone sharing. Check your private Wi-Fi and restart the app.')
        finally:
            link_lock.release()
    async def private(scope, receive, send):
        if scope['type'] != 'http':
            return await app(scope,receive,send)
        req = Request(scope,receive)
        path = scope['path']
        hdr = req.headers
        response = PlainTextResponse('Start FX Trading Journal from its desktop icon.',403)
        # Enforce the destination socket as well as Host. The isolated listener serves chart assets and the restricted broker wrapper,
        # never private journal routes or credentials.
        destination = scope.get('server')
        if chart_addr is not None and destination == chart_addr:
            chart_files = {"/terminal-chart.html": "text/html", "/terminal-chart.js": "application/javascript"}
            if hdr.get("host") == chart_origin[7:] and scope["method"] == "GET" and path == "/broker-terminal.html":
                from broker_workspace import document
                try:
                    body, headers = document(req.query_params.get("url", ""), origin)
                    response = Response(body, media_type="text/html", headers=headers)
                except ValueError:
                    response = PlainTextResponse("Invalid public HTTPS broker URL.", 400, headers={"Cache-Control":"no-store"})
                return await response(scope,receive,send)
            if hdr.get("host") == chart_origin[7:] and scope["method"] == "GET" and path in chart_files:
                raw = (Path(__file__).resolve().parent / "chart_assets" / path[1:]).read_bytes()
                response = Response(raw, media_type=chart_files[path], headers={
                    "Cache-Control": "no-store",
                    "Referrer-Policy": "no-referrer",
                    "X-Content-Type-Options": "nosniff",
                    "Content-Security-Policy": "frame-ancestors " + origin
                })
            else:
                response = PlainTextResponse("Chart asset only.", 404)
            return await response(scope,receive,send)
        if destination != sock.getsockname():
            return await response(scope,receive,send)
        if hdr.get('host') == origin[7:] and hdr.get('origin',origin) == origin and hdr.get('sec-fetch-site','none') in ('same-origin','none'):
            if path.startswith('/ping/') and len(path) == 38:
                response = PlainTextResponse(hmac.digest(key.encode(),path[6:].encode(),'sha256').hex(),headers={'X-FX-Build':BUILD,'X-FX-Revision':revision})
            elif path == '/launch/' + key:
                activity[0] = time.monotonic()
                response = RedirectResponse('/?build='+BUILD+'#/',303,headers={'Cache-Control':'no-store','Referrer-Policy':'no-referrer'})
                response.set_cookie('fxjournal_web',session,httponly=True,samesite='strict')
            elif hmac.compare_digest(req.cookies.get('fxjournal_web','').encode(),session.encode()):
                activity[0] = time.monotonic()
                if path == '/chart-origin' and scope['method'] == 'GET':
                    if chart_origin is None:
                        response = PlainTextResponse('Chart listener unavailable.',503)
                    else:
                        response = JSONResponse({'origin':chart_origin},headers={'Cache-Control':'no-store'})
                elif path in ('/native-workspace/status','/native-workspace/enable','/native-workspace/save'):
                    import native_workspace
                    from app import auth
                    if auth.enabled() and not auth.session_user(req.cookies.get(auth.COOKIE)):
                        response = PlainTextResponse('Please sign in to the journal first.',401)
                    elif path.endswith('/status') and scope['method']=='GET':
                        response=JSONResponse(native_workspace.status(state),headers={'Cache-Control':'no-store'})
                    elif path.endswith(('/enable','/save')) and scope['method']=='POST' and hdr.get('origin')==origin and hdr.get('x-journal-native')=='1':
                        try:
                            raw=b''
                            async for part in req.stream():
                                raw+=part
                                if len(raw)>8000000:raise ValueError('Native workspace settings too large.')
                            params=json.loads(raw)
                            if path.endswith('/enable'):
                                if params.get('consent') is not True:raise ValueError('Confirm one-time Microsoft WebView2 SDK setup.')
                                native_workspace.enable(state,params, f'http://127.0.1.1:{port}/launch/{key}')
                            else:
                                native_workspace.update(state,params)
                            response=JSONResponse(native_workspace.status(state),headers={'Cache-Control':'no-store'})
                        except (ValueError,RuntimeError) as exc:
                            response=JSONResponse({'message':str(exc)},status_code=400,headers={'Cache-Control':'no-store'})
                        except Exception:
                            response=JSONResponse({'message':'Native workspace settings could not be saved.'},status_code=400)
                    else:
                        response=PlainTextResponse('Open the authenticated desktop journal to manage native terminals.',403)
                elif path == '/paper-terminal-state':
                    from app import auth
                    import paper_store
                    path_paper = data / 'paper-terminal-v1.json'
                    if hdr.get('x-paper-workspace') != '1' or (scope['method'] == 'PUT' and hdr.get('origin') != origin):
                        response = PlainTextResponse('Open the local paper workspace.',403)
                    elif auth.enabled() and not auth.session_user(req.cookies.get(auth.COOKIE)):
                        response = PlainTextResponse('Please sign in to the journal first.',401)
                    else:
                        try:
                            if scope['method']=='GET':
                                response=JSONResponse(paper_store.load(path_paper),headers={'Cache-Control':'no-store'})
                            elif scope['method']=='PUT':
                                raw=b''
                                async for part in req.stream():
                                    raw+=part
                                    if len(raw)>paper_store.MAX_BYTES+128: raise ValueError('Practice ledger too large')
                                params=json.loads(raw)
                                ok=paper_store.save(path_paper,params['expected'],params['state'])
                                response=JSONResponse({'ok':ok},status_code=200 if ok else 409,headers={'Cache-Control':'no-store'})
                            else:
                                response=PlainTextResponse('Method not allowed.',405)
                        except Exception:
                            response=PlainTextResponse('Practice ledger unavailable; no existing file overwritten.',400)
                elif path in ('/android-link','/desktop-pair'):
                    from app import auth
                    if scope['method']!='POST' or hdr.get('origin')!=origin or hdr.get('x-journal-pair')!='start':
                        response=PlainTextResponse('Open the desktop app to pair.',403)
                    elif auth.enabled() and not auth.session_user(req.cookies.get(auth.COOKIE)):
                        response=PlainTextResponse('Please sign in to the journal first.',401)
                    elif path=='/android-link':
                        try:
                            params=await req.json()
                            if params['action']=='connect':
                                outbound.connect(params['host'],params['code'])
                            elif params['action']=='forget':
                                outbound.forget()
                            response=JSONResponse(outbound.status(),headers={'Cache-Control':'no-store'})
                        except Exception:
                            response=PlainTextResponse('Check the phone address and all six groups of the code.',400)
                    elif not link_lock.acquire(False):
                        response=PlainTextResponse('Desktop Link is already open. Use Alt+Tab to find the code window.',409)
                    else:
                        threading.Thread(target=show_pairing,daemon=True).start()
                        response=PlainTextResponse('Started')
                else:
                    # The old profile is retained to preserve appearance/preferences.
                    # Never reuse a cached document from another Hybrid version.
                    async def versioned_send(msg):
                        if msg['type']=='http.response.start' and (path in ('/', '/index.html') or path.startswith('/assets/')):
                            msg['headers']=[(k,v) for k,v in msg.get('headers',[]) if k.lower() not in (b'cache-control',b'x-fx-build')]
                            msg['headers'].extend([(b'cache-control',b'no-store, max-age=0'),(b'x-fx-build',BUILD.encode())])
                        await send(msg)
                    if scope['method'] in ('GET','HEAD') and (
                            path in ('/','/index.html','/manifest.webmanifest','/icon-192.png','/icon-512.png')
                            or path.startswith('/assets/')):
                        try:
                            return await desktop_ui(scope,receive,versioned_send)
                        except StaticHTTPException as exc:
                            return await PlainTextResponse("Journal asset unavailable.",exc.status_code)(scope,receive,versioned_send)
                    return await app(scope,receive,versioned_send)
        await response(scope,receive,send)
    server = uvicorn.Server(uvicorn.Config(private, interface='asgi3', ws='none', proxy_headers=False,
        access_log=False,log_config=None, lifespan='on',timeout_graceful_shutdown=5))
    stop.unlink(missing_ok=True)
    startup_error = []
    def verify_local_ui():
        # Use the authenticated launch path exactly as the native browser does,
        # without logging credentials or accepting an app from another process.
        conn = http.client.HTTPConnection('127.0.1.1', port, timeout=5)
        try:
            conn.request('GET', '/launch/' + key)
            redirect = conn.getresponse()
            cookie = redirect.getheader('Set-Cookie', '').split(';',1)[0]
            redirect.read()
            if redirect.status != 303 or not cookie.startswith('fxjournal_web='):
                raise RuntimeError("Local journal session initialization failed.")
            conn.request('GET', '/', headers={'Cookie':cookie})
            index = conn.getresponse()
            raw = index.read()
            if index.status != 200 or 'text/html' not in index.getheader('Content-Type','') or raw != (UI_DIR / 'index.html').read_bytes():
                raise RuntimeError("Local journal index could not be served.")
            import re
            assets = re.findall(rb'(?:src|href)="\./(assets/[^"]+)"', raw)
            if not assets:
                raise RuntimeError("Compiled journal assets not present.")
            for asset in assets:
                conn.request('GET','/'+asset.decode('ascii'),headers={'Cookie':cookie})
                response=conn.getresponse()
                body=response.read()
                if response.status != 200 or body != (UI_DIR / asset.decode('ascii')).read_bytes():
                    raise RuntimeError("Local journal asset could not be served.")
            print("PASS: authenticated local HTML and compiled assets verified.",flush=True)
        finally:
            conn.close()
    def watch():
        deadline = time.monotonic()+80
        while not server.started:
            if time.monotonic()>deadline:
                message('Startup is taking longer than expected. Check '+str(log))
                server.should_exit=True
                return
            time.sleep(.1)
        try:
            verify_local_ui()
        except Exception as exc:
            startup_error.append(str(exc))
            print("Journal startup verification failed:",str(exc),flush=True)
            message("Journal page could not load. See "+str(log)+". Re-extract all source files and try again.")
            server.should_exit=True
            return
        temp_info = state / 'running.tmp'
        temp_info.write_text(json.dumps(dict(port=port,key=key,build=BUILD,source_revision=revision)))
        temp_info.replace(info)
        try:
            open_page(port,key)
        except Exception:
            traceback.print_exc()
            message('Could not open the journal window. Check that Microsoft Edge or Chrome is installed.')
        check_at=0
        while not server.should_exit:
            if time.monotonic()>check_at:
                check_at=time.monotonic()+20
                try:link.start()
                except Exception:traceback.print_exc()
            if stop.exists() or (not link_lock.locked() and time.monotonic()-activity[0]>1800):
                server.should_exit=True
                break
            time.sleep(1)
    threading.Thread(target=watch,daemon=True).start()
    try:
        server.run(sockets=[sock,chart_sock] if chart_sock is not None else [sock])
        if startup_error or not server.started:
            raise RuntimeError('Journal failed to start: ' + (startup_error[0] if startup_error else 'backend unavailable'))
    finally:
        if info.exists() and key in info.read_text():
            info.unlink()
        sock.close()
        if chart_sock is not None:
            chart_sock.close()

if __name__ == '__main__':
    try:
        check_build()
        if sys.platform=='win32':
            import ctypes
            kernel=ctypes.WinDLL('kernel32',use_last_error=True)
            kernel.CreateMutexW.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_wchar_p]
            kernel.CreateMutexW.restype=ctypes.c_void_p
            kernel.CloseHandle.argtypes=[ctypes.c_void_p]
            kernel.CloseHandle.restype=ctypes.c_int
            handle=kernel.CreateMutexW(None,False,'Local\\FXJournalWeb402')
            err=ctypes.get_last_error()
            if not handle:
                raise OSError('Could not acquire application startup lock')
            if err==183:
                # Close our open reference; otherwise the old mutex cannot disappear.
                kernel.CloseHandle(handle)
                for _ in range(15):
                    if current():
                        sys.exit(0)
                    time.sleep(.5)
                # Do not take over an unknown or still-starting service. User explicitly
                # stops the previous journal with Stop Journal or the upgrade installer.
                message('A different journal version is running or startup is still in progress. Save your work, close the journal and run Stop Journal from Start. Then open FX Journal Hybrid 7.1.11.')
                sys.exit(0)
        run()
    except (Exception,SystemExit) as exc:
        if isinstance(exc,SystemExit) and exc.code == 0:
            raise
        traceback.print_exc()
        message('Could not open the journal. Close the old desktop app and check '+str(log))
        sys.exit(1)
