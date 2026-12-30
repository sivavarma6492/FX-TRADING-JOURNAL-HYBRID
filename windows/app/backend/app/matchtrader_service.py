"""Read-only official Match-Trader Trader API. Credentials stay in the OS keyring."""
import hashlib
import json
import math
import re
import threading
import random
import logging
from email.utils import parsedate_to_datetime
from datetime import datetime, timedelta, timezone
import httpx
from sqlalchemy import select
from . import database, models
from .providers import credential_manager as creds

BASE = "https://trader-api.match-trader.com"
lock = threading.RLock()
stop_event = threading.Event()
worker = None

log = logging.getLogger(__name__)

class Error(Exception):
    def __init__(self, message, code="validation", retry_after=0):
        super().__init__(message)
        self.code, self.retry_after = code, retry_after

def delay_for(failures, retry_after=0):
    return max(retry_after, min(3600, 120 * 2 ** min(max(failures-1,0),5)) + random.randint(0,15))

def utc(v):
    return v.replace(tzinfo=timezone.utc) if v.tzinfo is None else v.astimezone(timezone.utc)

def meta(a):
    try: return json.loads(a.provider_meta or "{}")
    except (ValueError, TypeError): return {}

def event(db, a, action, message, imported=0):
    db.add(models.ProviderSyncEvent(account_id=a.id, action=action, message=message, imported=imported))

def verify_expected(data, login=None, broker=None):
    if login and str(login).strip() != data["login"]: raise Error("Token account number does not match the account you entered.")
    if broker and str(broker).strip().casefold() != data["broker"].strip().casefold(): raise Error("Token broker differs from the name returned by Match-Trader. Check the account.")


def number(v):
    if isinstance(v, bool): raise Error("Invalid numeric value from broker.")
    try: n = float(v)
    except (ValueError, TypeError): raise Error("Missing numeric value from broker.") from None
    if not math.isfinite(n): raise Error("Invalid numeric value from broker.")
    return n

def stamp(v):
    try: return datetime.fromtimestamp(number(v)/1000, timezone.utc)
    except (ValueError, OverflowError, OSError): raise Error("Invalid broker timestamp.") from None

def ident(profile, platform):
    login = str(profile.get("login") or "")
    url = platform.get("platformUrl")
    created = profile.get("createTime")
    if not login or not created:
        raise Error("The API did not return the account number and creation time needed to safely link this account.")
    # Keep the legacy URL-based identity where available. When the official API
    # omits its nullable platform URL, use authenticated broker identity instead.
    if isinstance(url,str) and url.startswith("https://"):
        scope=url.rstrip("/").lower()
    elif isinstance(platform.get("brokerName"),str) and platform["brokerName"].strip():
        scope="broker:"+platform["brokerName"].strip().casefold()
    else:
        raise Error("API has not supplied a broker name or platform URL. Ask your broker to confirm account metadata.")
    return "matchtrader|" + hashlib.sha256(json.dumps([scope, login, int(number(created))]).encode()).hexdigest()

def key(a): return "match-" + a.identity_key.split("|",1)[1]

def normalize_token(token):
    if isinstance(token,str):
        token=token.strip()
        if token.lower().startswith("bearer "): token=token[7:].strip()
    return token

def validate_token(token):
    if not isinstance(token,str) or not 20 <= len(token) <= 16000 or not re.fullmatch(r"[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+",token):
        raise Error("Enter the account Trader API JWT token, not your password.")

def read(token, days, since=None, *, test_only=False, transport=None):
    token=normalize_token(token)
    validate_token(token)
    deadline = datetime.now(timezone.utc)
    start = deadline - timedelta(days=days) if since is None else min(deadline, since - timedelta(days=1))
    budget = 40
    section_errors={}
    retry_after=0
    blocked=False
    with httpx.Client(base_url=BASE, headers={"Authorization":"Bearer "+token, "Accept":"application/json"}, timeout=15, follow_redirects=False, trust_env=False, transport=transport) as c:
        def get(path, params=None, optional=False):
            nonlocal budget
            budget -= 1
            if budget < 0: raise Error("History is very large. Select a shorter import period.")
            try: r=c.get("/v1/"+path,params=params)
            except httpx.HTTPError: raise Error("Cannot reach Match-Trader. Check internet and retry.", "temporary") from None
            if r.status_code==401: raise Error(f"Token expired, revoked or invalid ({path}, HTTP 401). Create a new account token.", "auth")
            if r.status_code==403:
                raise Error(f"Read permission unavailable for {path} (HTTP 403).", "permission")
            if r.status_code==429:
                try: retry=max(0, int(r.headers.get("Retry-After","60")))
                except ValueError:
                    try: retry=max(0, int((parsedate_to_datetime(r.headers["Retry-After"])-datetime.now(timezone.utc)).total_seconds()))
                    except Exception: retry=60
                raise Error("Broker rate limit reached. Wait before retrying.", "temporary", retry)
            if r.status_code>=500: raise Error("Match-Trader is temporarily unavailable.", "temporary")
            if r.status_code!=200: raise Error(f"Match-Trader returned HTTP {r.status_code} for {path}.", "provider")
            try:
                data=r.json()
                if not isinstance(data,dict): raise ValueError()
                return data
            except ValueError: raise Error("Unexpected response from Match-Trader.") from None
        p=get("account"); platform=get("platform-details")
        identity=ident(p,platform)
        if p.get("currency")!="USD": raise Error("This journal currently imports USD accounts only.")
        identity_data=dict(identity=identity,login=str(p["login"]),broker=str(platform.get("brokerName") or "Unknown broker")[:120],server=str(platform.get("platformUrl") or "")[:120],created=int(number(p["createTime"])),account_type=str(p.get("accountType") or "Unknown"),currency=p["currency"],access_right=p.get("accessRight"),leverage=p.get("leverage"))
        raw=get("account-summary")
        summary={k:number(raw.get(k)) for k in ("balance","equity")}
        for k in ("profit","margin","freeFunds","credit","marginLevel"):
            try: summary[k]=number(raw[k]) if raw.get(k) is not None else None
            except Error: summary[k]=None
        observed=datetime.now(timezone.utc)
        if test_only: return {**identity_data,"summary":summary,"at":observed.isoformat()}
        def section(name, run):
            nonlocal retry_after, blocked
            if blocked:
                section_errors[name]="Deferred until the provider rate limit resets."
                return None
            try: return run()
            except Error as e:
                if e.code=="auth": raise
                section_errors[name]=str(e)
                if e.retry_after:
                    retry_after=max(retry_after,e.retry_after)
                    blocked=True
                return None
        def rows(path,k,params=None,optional=False):
            result=get(path,params,optional)
            if result is None: return None
            data=result.get(k)
            if not isinstance(data,list) or any(not isinstance(t,dict) for t in data): raise Error("Incomplete broker position data.")
            return data
        def convert(t,closed):
            side=str(t.get("side","")).upper()
            symbol=str(t.get("symbol") or "")
            uid=str(t.get("uid" if closed else "id") or "")
            if not uid or not symbol or len(symbol)>30 or side not in ("BUY","SELL"): raise Error("Incomplete broker position identity.")
            out=dict(uid=uid,symbol=symbol,direction=side,lot_size=number(t.get("volume")),entry_price=number(t.get("openPrice")),entry_time=stamp(t.get("openTime")).isoformat(),net_pl=number(t.get("netProfit")),gross_pl=number(t.get("profit")),commission=number(t.get("commission")),swap=number(t.get("swap")))
            for field,remote in (("stop_loss","slPrice"),("take_profit","tpPrice")):
                out[field]=number(t[remote]) if t.get(remote) not in (None,0) else None
            if closed: out.update(exit_time=stamp(t.get("closeTime")).isoformat(),exit_price=number(t.get("closePrice")))
            else: out["current_price"]=number(t.get("currentPrice"))
            return out
        positions=section("positions",lambda:[convert(t,False) for t in rows("positions","positions")])
        def history(lo,hi,path="closed-positions",field="closedPositions",optional=False):
            batch=rows(path,field,{"from":lo,"to":hi,"limit":500},optional)
            if batch is None: return None
            if len(batch)>=500:
                if lo>=hi: raise Error("Too many trades in one instant; cannot safely import.")
                mid=(lo+hi)//2
                left=history(lo,mid,path,field,optional)
                right=history(mid+1,hi,path,field,optional)
                if left is None or right is None: return None
                return left+right
            return batch
        lo,hi=int(start.timestamp()*1000),int(deadline.timestamp()*1000)
        closed=section("history",lambda:list({t["uid"]:t for t in map(lambda r:convert(r,True),history(lo,hi))}.values()))
        pending=section("pending",lambda:rows("pending-orders","pendingOrders",optional=True))
        symbols=section("symbols",lambda:rows("symbols","symbols",optional=True))
        ledgers=section("ledger",lambda:history(lo,hi,"ledgers","ledgers",True))
        def safe(records, fields):
            if records is None: return None
            return [{k:v for k,v in item.items() if k in fields and (v is None or isinstance(v,(str,int,float,bool)))} for item in records]
        pending=safe(pending, {"id","symbol","side","type","orderType","volume","price","openPrice","triggerPrice","slPrice","tpPrice","createTime","expirationTime"})
        symbols=safe(symbols, {"symbol","alias","baseCurrency","quoteCurrency","pricePrecision","volumePrecision","volumeMin","volumeMax","volumeStep","contractSize","sizeOfOnePoint","type"})
        ledgers=safe(ledgers, {"id","uid","type","amount","value","timestamp","time","createTime","positionId","symbol","balance","currency"})
    return {**identity_data,"summary":summary,"positions":positions,"closed":closed,"pending":pending,"symbols":symbols,"ledgers":ledgers,"at":observed.isoformat(),"history_from":start.isoformat(),"history_to":deadline.isoformat(),"history_days":days,"section_errors":section_errors,"retry_after":retry_after}

def status(db):
    out=[]
    for a in db.scalars(select(models.Account).where(models.Account.provider=="matchtrader")).all():
        m=meta(a)
        recent=db.scalars(select(models.ProviderSyncEvent).where(models.ProviderSyncEvent.account_id==a.id).order_by(models.ProviderSyncEvent.id.desc()).limit(10)).all()
        out.append(dict(id=a.id,name=a.name,broker=a.broker,server=a.server,currency=a.currency,status=a.connection_status,error=a.sync_error,at=utc(a.last_sync_at).isoformat() if a.last_sync_at else None,events=[dict(action=e.action,message=e.message,at=utc(e.created_at).isoformat(),imported=e.imported) for e in recent],**{k:v for k,v in m.items() if k not in ("currency",)}))
    return out

def apply(db,a,data):
    if a.identity_key!=data["identity"]: raise Error("Token belongs to a different account.")
    at=datetime.fromisoformat(data["at"])
    existing={t.external_id:t for t in db.scalars(select(models.Trade).where(models.Trade.account_id==a.id,models.Trade.source=="matchtrader")).all()}
    imported=0
    for row in data["closed"] or []:
        uid=hashlib.sha256(row["uid"].encode()).hexdigest()
        t=existing.get(uid)
        if t is None:
            t=models.Trade(account_id=a.id,source="matchtrader",external_id=uid)
            db.add(t); imported+=1
        for k,v in row.items():
            if k=="uid": continue
            setattr(t,k,datetime.fromisoformat(v) if k in ("entry_time","exit_time") else v)
    if not a.balance_calibrated:
        a.starting_balance=data["summary"]["balance"]-sum(t["net_pl"] for t in (data["closed"] or []))
        a.balance_calibrated=data["closed"] is not None
    a.connection_status="connected"; a.last_sync_at=at; a.sync_error=None; a.sync_failures=0
    if data["closed"] is not None:
        end=datetime.fromisoformat(data.get("history_to",data["at"]))
        a.sync_checkpoint=max(utc(a.sync_checkpoint),end) if a.sync_checkpoint else end
    a.broker=data["broker"]; a.account_type=data["account_type"]; a.leverage=data.get("leverage")
    previous=meta(a)
    # Historical raw cash entries are keyed by documented broker ID when present;
    # if a payload has no ID, preserve it as an unverified reading, not a wallet transaction.
    ledgers=data.get("ledgers")
    if ledgers is not None:
        for row in {str(row.get("id") or row.get("uid")):row for row in ledgers}.values():
            rid=row.get("id") or row.get("uid")
            if rid is None: continue
            ext=hashlib.sha256(str(rid).encode()).hexdigest()
            item=db.get(models.ProviderLedger,(a.id,ext))
            if item is None:
                item=models.ProviderLedger(account_id=a.id,external_id=ext,payload="{}"); db.add(item)
            item.payload=json.dumps(row)
    warnings=data.get("section_errors",{})
    history_from=previous.get("history_from")
    if data["closed"] is not None:
        history_from=min(history_from or data["history_from"],data["history_from"])
    retry=data.get("retry_after",0)
    a.provider_meta=json.dumps({k:data.get(k) for k in ("login","summary","positions","pending","symbols","access_right","created")} | {
        "history_from":history_from,"history_at":utc(a.sync_checkpoint).isoformat() if a.sync_checkpoint else None,
        "history_days":data.get("history_days",previous.get("history_days",30)) if not a.sync_checkpoint else previous.get("history_days",30),
        "section_errors":warnings,"retry_at":datetime.now(timezone.utc).timestamp()+retry if retry else 0,
        "ledger_available":ledgers is not None,"initial_balance_source":previous.get("initial_balance_source","estimated")})
    event(db,a,"partial" if warnings else "sync","Balance and equity verified; some data unavailable." if warnings else "Broker reading imported",imported)
    def setting(k,v):
        s=db.get(models.AppSetting,k)
        if s: s.value=v
        else: db.add(models.AppSetting(key=k,value=v))
    s=data["summary"]
    setting(f"snapshot.{a.id}",json.dumps(dict(balance=s["balance"],equity=s["equity"],floating=s["profit"],open_positions=len(data["positions"]) if data["positions"] is not None else None,source="matchtrader",available_margin=s["freeFunds"],without_sl=sum(p["stop_loss"] is None for p in data["positions"]) if data["positions"] is not None else None,at=data["at"])))
    from .mt5_settings import last_sync_key
    if data["closed"] is not None: setting(last_sync_key(a.id),data["at"])
    db.flush()
    from .matchtrader_risk import check
    check(db,a)
    db.commit()
    return imported

def connect(db, token, days, expected_login=None, expected_broker=None, account_id=None):
    with lock:
        token=normalize_token(token)
        data=read(token,days)
        verify_expected(data, expected_login, expected_broker)
        a=db.scalar(select(models.Account).where(models.Account.identity_key==data["identity"]))
        if a is None and data.get("created") and data["broker"]!="Unknown broker":
            candidates=[c for c in db.scalars(select(models.Account).where(models.Account.provider=="matchtrader"))
                        if c.broker.casefold()==data["broker"].casefold() and str(meta(c).get("login"))==data["login"]
                        and (not c.server or not data["server"]) and meta(c).get("created")==data["created"]]
            if len(candidates)==1:
                a=candidates[0]; data["identity"]=a.identity_key
            elif len(candidates)>1: raise Error("Ambiguous broker account identity. Contact support before linking it.")
        if account_id is not None and (a is None or a.id!=account_id): raise Error("Replacement token belongs to a different account.")
        if a is None:
            for candidate in db.scalars(select(models.Account).where(models.Account.platform=="Match-Trader",models.Account.provider=="manual")):
                if candidate.broker.casefold()==data["broker"].casefold() and str(meta(candidate).get("login",""))==data["login"]:
                    raise Error("A statement-only account already uses this broker/login. Avoid duplicate history: back up, reconcile or remove that account before API import.")
            name=(data["broker"]+" · "+data["login"])[:105]+" · "+data["identity"][-6:]
            a=models.Account(name=name,broker=data["broker"],server=data["server"],account_type=data["account_type"],platform="Match-Trader",provider="matchtrader",identity_key=data["identity"],currency="USD",auto_created=True)
            db.add(a); db.flush()
        try:
            if not creds.store.available(): raise Error("Secure credential storage is unavailable.")
            secret_key=key(a)
            old=creds.store.get(secret_key)
            creds.store.set(secret_key,token)
        except Exception: raise Error("Could not save token securely.") from None
        try: return apply(db,a,data)
        except Exception:
            db.rollback()
            if old: creds.store.set(secret_key,old)
            else: creds.store.delete(secret_key)
            raise

def sync(db,id,days=None):
    with lock:
        a=db.get(models.Account,id)
        if not a or a.provider!="matchtrader": raise Error("Account not found.")
        if a.connection_status in ("disconnected","auth_required","permission_required"): raise Error("Reconnect with a new authorized Trader API token first.")
        m=meta(a)
        if float(m.get("retry_at",0))>datetime.now(timezone.utc).timestamp(): raise Error("Retry is delayed to respect the broker rate limit or network backoff.")
        token=creds.get_secret(key(a))
        try:
            if not token: raise Error("Saved token unavailable. Reconnect.", "auth")
            since=a.sync_checkpoint
            if since and since.tzinfo is None: since=since.replace(tzinfo=timezone.utc)
            data=read(token,days or int(m.get("history_days",30)),None if days else since)
            if data["identity"]!=a.identity_key and data.get("created") and m.get("created")==data["created"] and data["login"]==m.get("login") and data["broker"].casefold()==a.broker.casefold() and (not a.server or not data["server"]):
                data["identity"]=a.identity_key
            return apply(db,a,data)
        except Error as e:
            db.rollback()
            a=db.get(models.Account,id)
            a.connection_status={"auth":"auth_required","permission":"permission_required"}.get(e.code,"retrying" if e.code=="temporary" else "error")
            a.sync_error=str(e); a.sync_failures+=1
            m=meta(a); m["retry_at"]=datetime.now(timezone.utc).timestamp()+delay_for(a.sync_failures,e.retry_after); a.provider_meta=json.dumps(m)
            event(db,a,"failed",str(e))
            db.commit()
            raise

def disconnect(db,id):
    with lock:
        a=db.get(models.Account,id)
        if not a or a.provider!="matchtrader": raise Error("Account not found.")
        try:
            if not creds.store.available(): raise Error("Secure credential storage unavailable.")
            creds.store.delete(key(a))
            if creds.store.get(key(a)): raise Error("Could not remove saved credential.")
        except Exception: raise Error("Could not remove saved credential.") from None
        a.connection_status="disconnected"; a.sync_error=None
        event(db,a,"disconnect","Credential removed; records retained")
        db.commit()

def start():
    global worker
    if worker and worker.is_alive(): return
    stop_event.clear()
    def run():
        while not stop_event.wait(90):
            try:
                with database.SessionLocal() as db:
                    ids=list(db.scalars(select(models.Account.id).where(models.Account.provider=="matchtrader",models.Account.connection_status.in_(("connected","retrying")), models.Account.archived==False)))
                for id in ids:
                    if stop_event.is_set(): return
                    try:
                        with database.SessionLocal() as db:
                            a=db.get(models.Account,id)
                            if a and float(meta(a).get("retry_at",0))<=datetime.now(timezone.utc).timestamp(): sync(db,id)
                    except Error: pass
                    except Exception: log.error("Match-Trader background sync failed for account %s",id)
            except Exception: log.error("Match-Trader background worker could not read accounts")
    worker=threading.Thread(target=run,daemon=True,name="matchtrader-sync"); worker.start()

def stop(): stop_event.set()
