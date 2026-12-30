from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..database import get_db
from .. import matchtrader_service as svc, matchtrader_statement as stmt, models, config, auth

def local_write(request:Request):
    from ..phone_access import is_local_host, hosted_write_allowed
    if request.method in ("GET","HEAD","OPTIONS"): return
    if config.HOSTED:
        import os
        origin=os.environ.get("FXJ_PUBLIC_ORIGIN","").rstrip("/")
        if not hosted_write_allowed(request):
            raise HTTPException(403,"Hosted account administration requires an authenticated HTTPS session from the configured origin.")
        return
    if not is_local_host(request.client.host if request.client else None):
        raise HTTPException(403,"Manage Match-Trader credentials on the desktop or authenticated hosted journal.")
router=APIRouter(prefix="/api/matchtrader",dependencies=[Depends(local_write)])

@router.get("/status")
def status(db:Session=Depends(get_db)): return svc.status(db)

@router.get("/mode")
def mode(request:Request):
    from ..phone_access import is_local_host, hosted_write_allowed
    return {"hosted":config.HOSTED,"can_manage":config.HOSTED or is_local_host(request.client.host if request.client else None)}

def action(fn,db):
    try: return fn()
    except svc.Error as e:
        db.rollback()
        raise HTTPException(400,str(e)) from None
    except Exception:
        db.rollback()
        raise HTTPException(500,"Match-Trader operation failed. No partial trade import was committed.") from None

def params(body):
    if body.get("read_only") is not True: raise HTTPException(400,"Confirm that your token has read-only permissions.")
    days=body.get("days",30)
    if days not in (7,30,90,365): raise HTTPException(400,"Invalid history period.")
    return days

@router.post("/test")
def test(body:dict,db:Session=Depends(get_db)):
    params(body)
    def run():
        data=svc.read(body.get("token"),30,test_only=True)
        svc.verify_expected(data,body.get("expected_login"),body.get("expected_broker"))
        return {k:v for k,v in data.items() if k!="identity"}
    return action(run,db)

@router.post("/connect")
def connect(body:dict,db:Session=Depends(get_db)):
    days=params(body)
    return action(lambda: {"imported":svc.connect(db,body.get("token"),days,body.get("expected_login"),body.get("expected_broker"))},db)

@router.post("/{id}/reconnect")
def reconnect(id:int,body:dict,db:Session=Depends(get_db)):
    days=params(body)
    return action(lambda: {"imported":svc.connect(db,body.get("token"),days,body.get("expected_login"),body.get("expected_broker"),id)},db)

@router.post("/{id}/sync")
def sync(id:int,body:dict,db:Session=Depends(get_db)):
    days=body.get("days")
    if days not in (None,7,30,90,365): raise HTTPException(400,"Invalid history period.")
    return action(lambda: {"imported":svc.sync(db,id,days)},db)

@router.post("/{id}/disconnect")
def disconnect(id:int,db:Session=Depends(get_db)):
    return action(lambda: (svc.disconnect(db,id),{"ok":True})[1],db)

@router.get("/{id}/ledger")
def ledger(id:int,db:Session=Depends(get_db)):
    import json
    a=db.get(models.Account,id)
    if not a or a.provider!="matchtrader": raise HTTPException(404,"Account not found")
    rows=db.scalars(select(models.ProviderLedger).where(models.ProviderLedger.account_id==id)).all()
    return {"available":svc.meta(a).get("ledger_available",False),"rows":[json.loads(r.payload) for r in rows]}

@router.post("/statement/preview")
def preview(body:dict,db:Session=Depends(get_db)): return action(lambda:stmt.run(db,body,True),db)

@router.post("/statement/import")
def import_statement(body:dict,db:Session=Depends(get_db)): return action(lambda:stmt.run(db,body),db)

@router.get("/risk")
def risk(db:Session=Depends(get_db)):
    from ..matchtrader_risk import report
    return [report(db,a) for a in db.scalars(select(models.Account).where(models.Account.provider=="matchtrader",models.Account.archived==False))]

@router.post("/{id}/alerts")
def alerts(id:int,body:dict,db:Session=Depends(get_db)):
    import json
    from ..matchtrader_risk import THRESHOLDS
    a=db.get(models.Account,id)
    values=body.get("thresholds")
    if not a or a.provider!="matchtrader": raise HTTPException(404,"Account not found")
    if not isinstance(values,list) or any(type(v)!=int or v not in THRESHOLDS for v in values): raise HTTPException(400,"Choose thresholds from 50, 75, 90 and 100")
    k=f"match.alerts.{id}";existing=db.get(models.AppSetting,k)
    v=json.dumps(sorted(set(values)))
    if existing: existing.value=v
    else: db.add(models.AppSetting(key=k,value=v))
    db.commit();return {"ok":True}
