"""Read-only risk indicators, based on actual account snapshots and journal history.
They are estimates, not prop firm enforcement. Unknown inputs remain unknown.
"""
import json
from datetime import datetime,timezone
from sqlalchemy import select
from . import models, risk_service
from .matchtrader_service import utc,meta
THRESHOLDS=(50,75,90,100)

def config(db,a):
    row=db.get(models.AppSetting,f"match.alerts.{a.id}")
    try: return [v for v in json.loads(row.value) if v in THRESHOLDS] if row else list(THRESHOLDS)
    except Exception: return list(THRESHOLDS)

def report(db,a):
    m=meta(a); summary=m.get("summary") or {}; positions=m.get("positions")
    now=datetime.now(timezone.utc)
    at=utc(a.last_sync_at) if a.last_sync_at else None
    fresh=a.connection_status=="connected" and at is not None and 0<=(now-at).total_seconds()<=180
    # A UTC day is an explicit journal convention, not a broker's reset timezone.
    day=(at or now).replace(hour=0,minute=0,second=0,microsecond=0)
    history_from=m.get("history_from")
    try: covered=bool(history_from and datetime.fromisoformat(history_from)<=day and not (m.get("section_errors") or {}).get("history"))
    except Exception: covered=False
    rows=db.scalars(select(models.Trade).where(models.Trade.account_id==a.id,models.Trade.exit_time.is_not(None),models.Trade.net_pl.is_not(None)).order_by(models.Trade.exit_time,models.Trade.id)).all()
    realized=sum(t.net_pl for t in rows if utc(t.exit_time)>=day and (at is None or utc(t.exit_time)<=at)) if covered else None
    bal=summary.get("balance"); eq=summary.get("equity"); floating=summary.get("profit"); margin=summary.get("margin")
    start=bal-realized if bal is not None and realized is not None else None
    used=max(0,-(realized+floating)) if realized is not None and floating is not None else None
    dp=used/start*100 if used is not None and start and start>0 else None
    limits=risk_service.get_limits(db,a.id)
    limit=limits.get("daily_loss_limit_pct")
    daily_remaining=max(0,start*limit/100-used) if limit and start and start>0 and used is not None else None
    # Overall drawdown is only a recorded-history approximation, not a funded breach.
    peak=risk_service._journal_facts(db,a)["peak"]
    peak=max(peak,eq or 0)
    draw=max(0,peak-eq) if eq is not None and peak>0 else None
    dd=draw/peak*100 if draw is not None and peak else None
    ddlimit=limits.get("max_drawdown_pct")
    overall_remaining=max(0,peak*ddlimit/100-draw) if ddlimit and draw is not None else None
    # A USD quoted plain forex/CFD contract can be estimated without fabricating a tick value.
    specs={s.get("symbol"):s for s in (m.get("symbols") or [])}
    risks=[]; ratios=[]
    for p in positions or []:
        s=specs.get(p.get("symbol"),{})
        entry=p.get("entry_price"); stop=p.get("stop_loss"); tp=p.get("take_profit")
        volume=p.get("lot_size"); contract=s.get("contractSize")
        if s.get("quoteCurrency")=="USD" and s.get("type")=="FOREX" and isinstance(contract,(int,float)) and contract>0 and a.currency=="USD" and entry and stop and volume:
            delta=(entry-stop) if p.get("direction")=="BUY" else (stop-entry)
            risks.append(max(0,delta)*contract*volume)
            if delta>0 and tp: ratios.append(abs(tp-entry)/delta)
        else: risks.append(None)
    total=sum(risks) if positions is not None and all(r is not None for r in risks) else None
    max_risk=max(risks,default=0) if total is not None else None
    currents={"daily_loss_limit_pct":dp,"max_drawdown_pct":dd,"max_risk_per_trade_pct":max_risk/bal*100 if max_risk is not None and bal and bal>0 else None,"max_open_risk_pct":total/bal*100 if total is not None and bal and bal>0 else None,"max_open_positions":len(positions) if positions is not None else None,"max_lot_size":max((p["lot_size"] for p in positions),default=0) if positions is not None else None,"max_consecutive_losses":risk_service._journal_facts(db,a)["streak"],"max_daily_closed_trades":sum(utc(t.exit_time)>=day for t in rows) if covered else None}
    rule_rows=[]
    for key,label,unit,_ in risk_service.LIMITS:
        lim=limits[key];cur=currents[key]
        rule_rows.append(dict(key=key,label=label,unit=unit,current=cur,limit=lim,used_pct=cur/lim*100 if cur is not None and lim else None))
    return {"id":a.id,"name":a.name,"at":at.isoformat() if at else None,"fresh":fresh,"status":a.connection_status,"realized":realized,"floating":floating,"daily_remaining":daily_remaining,"overall_remaining":overall_remaining,"margin_utilization":margin/eq*100 if margin is not None and eq and eq>0 else None,"risk_amount":total,"average_rr":sum(ratios)/len(ratios) if ratios else None,"rules":rule_rows,"thresholds":config(db,a),"history_covers_utc_day":covered}

def check(db,a):
    r=report(db,a)
    if not r["fresh"] or (meta(a).get("section_errors") or {}).get("history"): return
    today=datetime.now(timezone.utc).date().isoformat()
    for rule in r["rules"]:
        used=rule["used_pct"]
        if used is None: continue
        reached=[v for v in r["thresholds"] if used>=v]
        if not reached: continue
        k=f"match.risk.{a.id}.{rule['key']}"
        existing=db.get(models.AppSetting,k)
        try:
            old=json.loads(existing.value) if existing else {}
        except Exception: old={}
        prev=old.get("threshold",0) if old.get("date")==today else 0
        threshold=max(reached)
        if threshold<=prev: continue
        value=json.dumps({"date":today,"threshold":threshold})
        if existing: existing.value=value
        else: db.add(models.AppSetting(key=k,value=value))
        db.add(models.Notification(kind="match_risk",category="risk",level="error" if threshold==100 else "warning",title=f"Match-Trader limit estimate: {rule['label']}",message=f"{a.name}: {threshold}% of configured journal limit reached. Check the broker's official rules."))
