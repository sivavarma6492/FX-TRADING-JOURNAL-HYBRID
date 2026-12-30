"""Opt-in native Windows shell setup. Downloads official WebView2 SDK only after user consent.
No broker passwords/API tokens. Native broker profiles and existing journal DB are separate."""
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.request
import zipfile
from pathlib import Path
from broker_workspace import validate_terminal_url

VERSION = "1.0.3800.47"
PACKAGE = "https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/"+VERSION+"/microsoft.web.webview2."+VERSION+".nupkg"
PLATFORMS = ("mt5", "matchtrader")
MATCH_HOME = "https://match-trader.com/brokers/"
PREFS = {"sivaaho.appearance":3500000,"sivaaho.wallpaper.v1":2200000,"fxj.official-terminals.v1":4096,"fxj.sidebar.sections":4096,"fxj.workspace.last":32}
_LOCK = threading.Lock()
_STATUS = {"state":"idle","message":""}

def paths(state):
    return state/"native-7.1.1", state/"native-workspace.json"

def settings(state):
    try:
        raw=json.loads(paths(state)[1].read_text(encoding="utf-8"))
        return normalize(raw)
    except (OSError,ValueError,TypeError):
        return {"urls":{"mt5":"","matchtrader":""},"preferences":{},"platform":"mt5","enabled":False}

def normalize(raw):
    if not isinstance(raw,dict):raise ValueError("Invalid workspace configuration.")
    urls={}
    given=raw.get("urls",{})
    if not isinstance(given,dict):raise ValueError("Invalid terminal URLs.")
    for p in PLATFORMS:
        v=given.get(p,"")
        urls[p]=validate_terminal_url(v)[0] if v else ""
    prefs={}
    given=raw.get("preferences",{})
    if isinstance(given,dict):
        for k,limit in PREFS.items():
            value=given.get(k)
            if isinstance(value,str) and len(value)<=limit:prefs[k]=value
    # Terminal addresses in the transferred preference are always validated, never arbitrary raw text.
    prefs["fxj.official-terminals.v1"]=json.dumps(urls)
    p=raw.get("platform","mt5")
    return {"urls":urls,"preferences":prefs,"platform":p if p in PLATFORMS else "mt5","enabled":raw.get("enabled") is True}

def save(state, value):
    p=paths(state)[1]; tmp=p.with_name(p.name+"."+secrets.token_hex(6)+".tmp")
    try:
        tmp.write_text(json.dumps(value,ensure_ascii=True),encoding="utf-8")
        tmp.replace(p)
    finally:tmp.unlink(missing_ok=True)

def sdk_present(state):
    folder,_=paths(state)
    return all((folder/f).is_file() for f in ("JournalHost.exe","Microsoft.Web.WebView2.Core.dll","Microsoft.Web.WebView2.WinForms.dll","WebView2Loader.dll"))

def revision():
    return hashlib.sha256((Path(__file__).parent/"native_shell"/"JournalHost.cs").read_bytes()).hexdigest()
def ready(state):
    try:return sdk_present(state) and (paths(state)[0]/"host-source.sha256").read_text().strip()==revision()
    except OSError:return False
def mark_current(folder):
    temp=folder/"host-source.next";temp.write_text(revision());temp.replace(folder/"host-source.sha256")

def status(state):
    conf=settings(state)
    if sys.platform!="win32":return {"state":"unsupported","message":"Native terminal is available on Windows only.","enabled":False,"urls":conf["urls"]}
    mode=_STATUS.copy()
    if (state/"native-disabled").exists():
        if mode["state"]!="error":mode={"state":"error","message":"WebView2 could not initialize. Repair Microsoft Edge WebView2 Runtime, then retry setup."}
    elif ready(state) and mode["state"]!="setting-up":mode={"state":"ready","message":"Permanent Windows terminal tabs are installed."}
    return {**mode,"enabled":conf["enabled"],"urls":conf["urls"]}

def update(state, raw):
    with _LOCK:
        conf=settings(state)
        normalized=normalize({**conf,**raw,"enabled":conf["enabled"]})
        save(state,normalized)
        return normalized

def launch(state, url, config=None,start_view=""):
    if sys.platform!="win32" or (state/"native-disabled").exists():return False
    conf=config or settings(state)
    if not conf["enabled"]:return False
    if not ready(state):
        if not sdk_present(state):return False
        try:upgrade_cached_host(state)
        except Exception:return False
    folder,_=paths(state)
    # One-time startup ticket in user-local state, not broker URL, logs or command arguments.
    ticket=state/("native-launch-"+secrets.token_hex(12)+".json")
    try:
        ticket.write_text(json.dumps({"launch_url":url, "urls":conf["urls"], "preferences":conf["preferences"],"platform":conf["platform"],"start_view":start_view}),encoding="utf-8")
        subprocess.Popen([str(folder/"JournalHost.exe"),str(ticket)],cwd=folder,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        return True
    except OSError:
        ticket.unlink(missing_ok=True);return False

def install_sdk(state):
    folder,_=paths(state)
    compiler=Path(os.environ.get("WINDIR","C:/Windows"))/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    if not compiler.is_file():raise RuntimeError("Windows .NET Framework 4.8 compiler is missing. Repair .NET Framework.")
    with tempfile.TemporaryDirectory(prefix="fxj-native-",dir=state) as temp:
        temp=Path(temp);package=temp/"webview2.nupkg"
        # TLS-validated fixed official NuGet package URL. Only named DLLs are extracted.
        with urllib.request.urlopen(PACKAGE,timeout=60) as response,package.open("wb") as dst:
            from urllib.parse import urlsplit
            final=urlsplit(response.geturl())
            if final.scheme!="https" or final.hostname not in ("api.nuget.org","globalcdn.nuget.org"):raise RuntimeError("Unexpected SDK download origin.")
            total=0
            while True:
                chunk=response.read(1024*1024)
                if not chunk:break
                total+=len(chunk)
                if total>100_000_000:raise RuntimeError("WebView2 SDK download exceeds limit.")
                dst.write(chunk)
        with zipfile.ZipFile(package) as z:
            names=set(z.namelist())
            files={
              "Microsoft.Web.WebView2.Core.dll":["lib/net462/Microsoft.Web.WebView2.Core.dll","lib/net45/Microsoft.Web.WebView2.Core.dll"],
              "Microsoft.Web.WebView2.WinForms.dll":["lib/net462/Microsoft.Web.WebView2.WinForms.dll","lib/net45/Microsoft.Web.WebView2.WinForms.dll"],
              "WebView2Loader.dll":["runtimes/win-x64/native/WebView2Loader.dll","build/native/x64/WebView2Loader.dll"]
            }
            for dest,options in files.items():
                member=next((name for name in options if name in names),None)
                if not member:raise RuntimeError("Official SDK layout was not recognized.")
                (temp/dest).write_bytes(z.read(member))
        compile_host(state,temp)
        folder.mkdir(exist_ok=True)
        for f in (*files.keys(),"JournalHost.exe"):
            shutil.copyfile(temp/f,folder/f)
        mark_current(folder)

def compile_host(state,temp):
    compiler=Path(os.environ.get("WINDIR","C:/Windows"))/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    if not compiler.is_file():raise RuntimeError("Windows .NET Framework compiler unavailable.")
    # Do not load an unverified native DLL. Windows validates the Microsoft signature.
    env={**os.environ,"FXJ_WV2_LOADER":str(temp/"WebView2Loader.dll")}
    ps=Path(os.environ.get("WINDIR","C:/Windows"))/"System32/WindowsPowerShell/v1.0/powershell.exe"
    command="$s=Get-AuthenticodeSignature -LiteralPath $env:FXJ_WV2_LOADER; if($s.Status -ne 'Valid' -or $s.SignerCertificate.Subject -notmatch 'Microsoft Corporation'){exit 1}"
    subprocess.run([str(ps),"-NoLogo","-NoProfile","-NonInteractive","-Command",command],env=env,check=True,timeout=60,creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    source=Path(__file__).parent/"native_shell"/"JournalHost.cs"
    args=[str(compiler),"/nologo","/target:winexe","/platform:x64","/optimize+","/out:"+str(temp/"JournalHost.exe"),
          "/reference:System.dll","/reference:System.Core.dll","/reference:System.Drawing.dll","/reference:System.Windows.Forms.dll","/reference:System.Web.Extensions.dll",
          "/reference:"+str(temp/"Microsoft.Web.WebView2.Core.dll"),"/reference:"+str(temp/"Microsoft.Web.WebView2.WinForms.dll"),str(source)]
    result=subprocess.run(args,capture_output=True,timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode!=0:
        (state/"native-build.log").write_bytes(result.stdout+result.stderr)
        raise RuntimeError("Native host compilation failed. See native-build.log in the journal's local app folder.")

def upgrade_cached_host(state):
    folder,_=paths(state)
    with tempfile.TemporaryDirectory(prefix="fxj-native-update-",dir=state) as t:
        temp=Path(t)
        for name in ("Microsoft.Web.WebView2.Core.dll","Microsoft.Web.WebView2.WinForms.dll","WebView2Loader.dll"):shutil.copyfile(folder/name,temp/name)
        compile_host(state,temp)
        dest=folder/"JournalHost.next.exe"
        try:
            shutil.copyfile(temp/"JournalHost.exe",dest);dest.replace(folder/"JournalHost.exe");mark_current(folder)
        finally:dest.unlink(missing_ok=True)

def enable(state, raw, launch_url):
    if sys.platform!="win32":raise RuntimeError("Native terminals need Windows 10/11 with WebView2.")
    with _LOCK:
        if _STATUS["state"]=="setting-up":return
        is_news=raw.get("purpose")=="news"
        is_match=raw.get("purpose")=="matchtrader"
        prior=settings(state)
        if is_news or is_match:
            urls=raw.get("urls",{});prefs=raw.get("preferences",{})
            if not isinstance(urls,dict) or not isinstance(prefs,dict):raise ValueError("Invalid news setup.")
            conf=normalize({**prior,**raw,"urls":{**prior["urls"],**urls},"preferences":{**prior["preferences"],**prefs},"enabled":True})
        else:conf=normalize({**raw,"enabled":True})
        if not (is_news or is_match) and not any(conf["urls"].values()):raise ValueError("Save at least one verified terminal address first.")
        save(state,conf)
        (state/"native-disabled").unlink(missing_ok=True)
        _STATUS.update(state="setting-up",message="Preparing Microsoft WebView2 native terminal tabs...")
    def job():
        try:
            if not ready(state):
                if sdk_present(state):upgrade_cached_host(state)
                else:install_sdk(state)
            if not launch(state,launch_url,start_view="forex" if is_news else "matchtrader" if is_match else ""):raise RuntimeError("Unable to start native journal window.")
            _STATUS.update(state="ready",message="Native journal started. You can close the old browser journal window.")
        except Exception as exc:
            _STATUS.update(state="error",message=str(exc)[:350] if isinstance(exc,RuntimeError) else "Microsoft SDK setup failed. Check connectivity and Windows prerequisites, then retry.")
            try:
                (state/"native-disabled").write_text("Native setup failed",encoding="utf-8")
            except OSError:pass
    threading.Thread(target=job,daemon=True).start()


def prepare_source_native(state):
    """Explicit first-run setup, with no dependency on an installed FX Journal.

    The caller has obtained consent for the official SDK download. Never clear
    broker URLs, profiles, or preferences. Mark enabled only after compilation.
    """
    if sys.platform != "win32":
        raise RuntimeError("Native terminals require 64-bit Windows and the Edge WebView2 Runtime.")
    with _LOCK:
        conf = settings(state)
        if not ready(state):
            if sdk_present(state):
                upgrade_cached_host(state)
            else:
                install_sdk(state)
        if not ready(state):
            raise RuntimeError("Native host setup could not be verified.")
        save(state, normalize({**conf, "enabled": True}))
        (state / "native-disabled").unlink(missing_ok=True)
        _STATUS.update(state="ready", message="Permanent Windows terminal tabs are installed.")
