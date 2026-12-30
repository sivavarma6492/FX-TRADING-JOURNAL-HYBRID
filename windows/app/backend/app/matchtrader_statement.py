"""Strict import of a user-exported closed-position statement mapped to a journal CSV.
No API login, no network requests, no inferred balance or live status.
"""
import csv
import hashlib
import io
import json
from datetime import datetime, timezone
from sqlalchemy import select
from . import models, matchtrader_service as svc

REQUIRED = ("trade_id","symbol","direction","lot_size","entry_price","exit_price","entry_time","exit_time","net_pl","commission","swap")
OPTIONAL = ("stop_loss","take_profit","gross_pl")

def parse_time(v):
    try:
        d=datetime.fromisoformat(v.replace("Z","+00:00"))
        if d.tzinfo is None: raise ValueError()
        return d.astimezone(timezone.utc)
    except (ValueError, AttributeError): raise svc.Error("Use ISO timestamps with an explicit UTC offset (e.g. 2026-12-28T10:15:00Z).") from None

def parse(body):
    raw=body.get("csv")
    if not isinstance(raw,str) or not raw.strip() or len(raw.encode("utf-8"))>5_000_000: raise svc.Error("Choose a mapped CSV file up to 5 MB.")
    reader=csv.DictReader(io.StringIO(raw.lstrip("\ufeff"),newline=""))
    if not reader.fieldnames or len(reader.fieldnames)!=len(set(reader.fieldnames)) or not set(REQUIRED)<=set(reader.fieldnames):
        raise svc.Error("Missing or duplicate CSV headers. Use the provided template.")
    results={}
    for i,r in enumerate(reader,2):
        if i>10002: raise svc.Error("Maximum 10,000 rows per import.")
        try:
            if None in r or any(not isinstance(r.get(k),str) or not r[k].strip() for k in REQUIRED): raise svc.Error("Missing data")
            uid=r["trade_id"].strip()
            symbol=r["symbol"].strip()
            direction=r["direction"].strip().upper()
            if not uid or len(uid)>200 or not symbol or len(symbol)>30 or direction not in ("BUY","SELL"): raise svc.Error("Invalid ID, symbol or side")
            fields={"symbol":symbol,"direction":direction}
            for k in ("lot_size","entry_price","exit_price","net_pl","commission","swap"): fields[k]=svc.number(r[k])
            if any(fields[k]<=0 for k in ("lot_size","entry_price","exit_price")): raise svc.Error("Volume and prices must be positive")
            for k in OPTIONAL: fields[k]=svc.number(r[k]) if r.get(k) and r[k].strip() else None
            fields["entry_time"]=parse_time(r["entry_time"])
            fields["exit_time"]=parse_time(r["exit_time"])
            if fields["exit_time"]<fields["entry_time"]: raise svc.Error("Exit precedes entry")
            digest=hashlib.sha256(("statement:"+uid).encode()).hexdigest()
            if digest in results and results[digest]!=fields: raise svc.Error("Conflicting duplicate trade ID; use unique closed-execution identifiers")
            results[digest]=fields
        except svc.Error as e: raise svc.Error(f"Row {i}: {e}") from None
    if not results: raise svc.Error("No closed trades in the statement.")
    return results

def info(body):
    fields={}
    for k,limit in (("broker",120),("login",120),("name",100)):
        s=body.get(k)
        if not isinstance(s,str) or not s.strip() or len(s)>limit: raise svc.Error(f"Enter the {k} from your actual account.")
        fields[k]=s.strip()
    if body.get("currency")!="USD": raise svc.Error("Only USD is supported by the current journal money displays.")
    balance=svc.number(body.get("starting_balance"))
    if balance<=0: raise svc.Error("Enter the actual positive starting allocation from your broker.")
    fields["starting_balance"]=balance
    fields["identity"]="matchtrader-statement|"+hashlib.sha256(json.dumps([fields["broker"].casefold(),fields["login"]]).encode()).hexdigest()
    return fields

def run(db,body,preview=False):
    fields=info(body)
    rows=parse(body)
    with svc.lock:
        a=db.scalar(select(models.Account).where(models.Account.identity_key==fields["identity"]))
        # Account number alone is not a globally unique identity. Refuse overlapping
        # broker/login imports when an API account is already known.
        for existing in db.scalars(select(models.Account).where(models.Account.provider=="matchtrader")):
            if str(svc.meta(existing).get("login",""))==fields["login"] and existing.broker.casefold()==fields["broker"].casefold():
                raise svc.Error("This account already has an API connection. Do not import the same history into a second account.")
        if a and a.starting_balance!=fields["starting_balance"]: raise svc.Error("Starting allocation differs from the existing statement account. Check the account details.")
        existing={}
        if a:
            existing={t.external_id:t for t in db.scalars(select(models.Trade).where(models.Trade.account_id==a.id,models.Trade.source=="match_statement"))}
        for key,values in rows.items():
            if key in existing:
                t=existing[key]
                for k,v in values.items():
                    old=getattr(t,k)
                    if isinstance(v,datetime): old=svc.utc(old)
                    if old!=v: raise svc.Error("An existing trade ID has different values. No changes were made. Check the statement.")
        new=sum(k not in existing for k in rows)
        result=dict(rows=len(rows),imported=new,duplicate=len(rows)-new,net_pl=round(sum(r["net_pl"] for r in rows.values()),2),broker=fields["broker"],login=fields["login"])
        if preview: return result
        if body.get("confirm") is not True: raise svc.Error("Confirm the account and statement before importing.")
        if a is None:
            a=models.Account(name=fields["name"]+" · "+fields["identity"][-6:], broker=fields["broker"],platform="Match-Trader",provider="manual",identity_key=fields["identity"],currency="USD",account_type="Statement",starting_balance=fields["starting_balance"],balance_calibrated=True,connection_status="statement_only",provider_meta=json.dumps({"login":fields["login"],"source":"user-exported statement"}))
            db.add(a); db.flush()
        for key,values in rows.items():
            if key not in existing: db.add(models.Trade(account_id=a.id,source="match_statement",external_id=key,**values))
        svc.event(db,a,"statement","User-confirmed statement import; not a live connection",new)
        a.last_sync_at=datetime.now(timezone.utc)
        db.commit()
        return {**result,"account_id":a.id}
