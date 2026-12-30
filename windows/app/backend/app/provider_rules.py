"""Account-specific, source-labelled public-rule monitor. No dashboard scraping or order execution."""
from datetime import datetime, timezone, timedelta, date
from collections import defaultdict
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from urllib.parse import urlsplit
import json
import math
import re

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from typing import Literal
from sqlalchemy import select
from . import models, account_service
from .settings_store import get_setting, set_setting

REVIEWED = "2026-12-28"
FTM = "https://fundedtradermarkets.com/programs"
ATLAS = "https://help.atlasfunded.com/"
NEXT = "https://help.fundednext.com/en/articles/17255124-stellar-2-step-challenge"
ALPHA = "https://help.alphacapitalgroup.uk/en/articles/8420429-alpha-pro-8-10"
FTMO = "https://ftmo.com/en/2-step-challenge/"

class Rules(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    daily_pct: float | None = Field(None, gt=0, le=100)
    overall_pct: float | None = Field(None, gt=0, le=100)
    daily_basis: Literal["initial","reset_balance","reset_equity","reset_higher","unknown"] = "unknown"
    drawdown: Literal["static","trailing_balance","trailing_lock","trailing_equity","unknown"] = "unknown"
    target_pct: float | None = Field(None, gt=0, le=100)
    min_days: int | None = Field(None, ge=0, le=365)
    qualified_pct: float | None = Field(None, gt=0, le=100)
    consistency_pct: float | None = Field(None, gt=0, le=100)
    consistency_basis: Literal["net_profit","nitro_evaluation","lifetime_best_day","unknown"] = "unknown"
    split_display: str = Field("Not confirmed", max_length=200)
    reward_cycle: str = Field("Not confirmed", max_length=200)
    reset_zone: Literal["America/New_York","UTC","Europe/Prague","unknown"] = "unknown"
    reset_hour: int = Field(0, ge=0, le=23)
    min_hold_seconds: int | None = Field(None, ge=1, le=86400)
    notes: list[str] = Field(default_factory=list, max_length=15)

    @field_validator("notes")
    @classmethod
    def notes_limit(cls, notes):
        if any(len(n)>500 for n in notes): raise ValueError("Each rule note must be at most 500 characters.")
        return notes

class RuleFile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    provider: str = Field(min_length=1, max_length=120)
    program: str = Field(min_length=1, max_length=120)
    phase: Literal["phase1","phase2","funded"]
    source_url: str = Field(min_length=9, max_length=500)
    source_date: date
    rules: Rules

    @field_validator("source_url")
    @classmethod
    def url(cls, value):
        u=urlsplit(value)
        if u.scheme!="https" or not u.hostname or u.username or u.password or u.query or u.fragment:
            raise ValueError("Use a public HTTPS source URL without credentials, query parameters or fragments.")
        return value

    @field_validator("source_date")
    @classmethod
    def source_date_valid(cls, value):
        if value > datetime.now(timezone.utc).date(): raise ValueError("Source date cannot be in the future.")
        return value

class Configure(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    plan: str = Field(min_length=1,max_length=80)
    phase: Literal["phase1","phase2","funded"]
    allocation: float = Field(gt=0, le=1e10)
    since: datetime
    confirmed: Literal[True]
    custom: RuleFile | None = None
    # The cycle start is used for P/L only; do not infer a firm's high-water mark.
    @field_validator("since")
    @classmethod
    def date_valid(cls, value):
        if value.tzinfo is None: raise ValueError("Cycle start must contain its timezone.")
        if value > datetime.now(timezone.utc): raise ValueError("Cycle start cannot be in the future.")
        return value.astimezone(timezone.utc)

def phase(**kw):
    return Rules(**kw).model_dump()

CATALOG = {}
def add(key, firm, name, sources, phases):
    CATALOG[key] = {"firm":firm,"name":name,"sources":sources,"reviewed":REVIEWED,"phases":phases}

FTM_COMMON = dict(daily_basis="initial", reset_zone="America/New_York",reset_hour=17,min_hold_seconds=60)
FTM_NOTES = ["Reset: 17:00 US Eastern time. Daily floor uses the higher of reset balance and equity; the allowance is based on initial allocation.",
             "Profitable trades under 60 seconds may be excluded from rewards; evaluation has separate short-trade restrictions.",
             "Overnight and weekend holding permitted in public rules; other restrictions and agreement-specific adjustments are not assessed."]
FTM_SOURCES=[FTM,"https://www.fundedtradermarkets.com/faq/category/1-step-nitro-evaluation","https://intercom.help/fundedtradermarkets/en/articles/9999551-is-there-a-requirement-for-a-minimum-number-of-trading-days","https://www.fundedtradermarkets.com/faq/is-there-a-minimum-trade-holding-time"]
add("ftm-nitro","ftm","1-Step Nitro",FTM_SOURCES,{
    "phase1":phase(**FTM_COMMON,daily_pct=4,overall_pct=6,drawdown="trailing_lock",target_pct=10,min_days=0,consistency_pct=50,consistency_basis="nitro_evaluation",notes=FTM_NOTES+["300K Nitro has a separate 3% daily rule; confirm the signed agreement.","Trailing floor locks at the starting allocation after the 6% peak gain."]),
    "funded":phase(**FTM_COMMON,daily_pct=4,overall_pct=6,drawdown="trailing_lock",min_days=5,qualified_pct=.5,consistency_pct=45,consistency_basis="net_profit",split_display="90% initially; then 80%; exceptions apply",reward_cycle="On demand, subject to conditions",notes=FTM_NOTES+["Trailing floor locks at the original allocation. Withdrawal can reduce remaining drawdown; no automatic eligibility estimate."])})
add("ftm-plus","ftm","2-Step Plus",[FTM,"https://fundedtradermarkets.com/faq/category/2-step-plus-evaluation",FTM_SOURCES[2],FTM_SOURCES[3]],{
    **{p:phase(**FTM_COMMON,daily_pct=4,overall_pct=10,drawdown="static",target_pct=t,min_days=3,notes=FTM_NOTES) for p,t in [("phase1",8),("phase2",5)]},
    "funded":phase(**FTM_COMMON,daily_pct=4,overall_pct=10,drawdown="static",min_days=5,qualified_pct=.5,split_display="70% base; shield adjustments may apply",reward_cycle="On demand, subject to conditions",notes=FTM_NOTES)})
for key,name,dd,draw in [("standard","Instant Standard",5,"trailing_balance"),("pro","Instant Pro",3,"trailing_balance"),("instant-plus","Instant Plus",6,"trailing_lock")]:
    add("ftm-"+key,"ftm",name,[FTM,FTM_SOURCES[2],FTM_SOURCES[3]],{"funded":phase(**FTM_COMMON,daily_pct=3,overall_pct=dd,drawdown=draw,min_days=5,qualified_pct=.5,consistency_pct=15,consistency_basis="net_profit",split_display="Up to 80%",reward_cycle="On demand, subject to conditions",notes=FTM_NOTES+["Additional program-specific floating-loss or payout restrictions may apply."])})
ATLAS_NOTES=["Funded: separate 2% floating-loss, news-window, 80% margin and short-trade deductions apply. Inactivity limit: 30 days.",
             "Add-ons, legacy purchases, deductions and signed agreements may change reward requirements."]
for key,name,dd,dy,targets in [("one-step","1-Step",7,4,[10]),("two-step","2-Step",10,5,[8,5])]:
    add("atlas-"+key,"atlas",name,[ATLAS+key,ATLAS+"daily-loss",ATLAS+"max-drawdown"],{
        **{f"phase{i+1}":phase(daily_pct=dy,daily_basis="initial",overall_pct=dd,drawdown="static",target_pct=t,min_days=3,qualified_pct=.5,reset_zone="UTC",notes=ATLAS_NOTES) for i,t in enumerate(targets)},
        "funded":phase(daily_pct=dy,daily_basis="initial",overall_pct=dd,drawdown="static",min_days=5,qualified_pct=.5,split_display="90% base",reward_cycle="14 days; $100 profit minimum (base)",reset_zone="UTC",min_hold_seconds=180,notes=ATLAS_NOTES)})
add("atlas-access","atlas","Access",[ATLAS+"access",ATLAS+"daily-loss",ATLAS+"max-drawdown"],{
    "phase1":phase(daily_pct=5,daily_basis="reset_equity",overall_pct=10,drawdown="trailing_equity",target_pct=3,min_days=0,reset_zone="UTC",notes=ATLAS_NOTES),
    "funded":phase(daily_pct=3,daily_basis="reset_equity",overall_pct=6,drawdown="trailing_equity",min_days=3,qualified_pct=.5,consistency_pct=20,consistency_basis="lifetime_best_day",split_display="90% base",reward_cycle="28 days first; then 14 days; $100 profit minimum",min_hold_seconds=180,reset_zone="UTC",notes=ATLAS_NOTES+["Best day can be from lifetime history after first payout; exact calculation unavailable without official cycle state.","Older funded accounts may retain different signed consistency limits."])})
add("fundednext-stellar2","fundednext","Stellar 2-Step",[NEXT,"https://help.fundednext.com/en/articles/9941519-daily-loss-limit-vs-maximum-loss-limit"],{
    **{f"phase{i+1}":phase(daily_pct=5,daily_basis="initial",overall_pct=10,drawdown="static",target_pct=t,min_days=5,notes=["Reset at broker-server midnight (GMT+2/+3); exact server offset not supplied by the connector.","Quick Strike and additional trading restrictions apply."]) for i,t in enumerate([8,5])},
    "funded":phase(daily_pct=5,daily_basis="initial",overall_pct=10,drawdown="static",min_days=0,split_display="80% base; account terms may vary",reward_cycle="Selected reward option; additional conditions",notes=["Server midnight reset; additional funded risk, Quick Strike and payout-option restrictions apply."])})
for key,dd,dy in [("alpha-pro8",8,4),("alpha-pro10",10,5)]:
    # Public evaluation rules; qualified-account payout conditions are not assumed.
    add(key,"alpha",f"Alpha Pro {dd}%",[ALPHA,"https://help.alphacapitalgroup.uk/en/articles/6934210-what-are-the-daily-risk-limits-and-how-do-they-work","https://help.alphacapitalgroup.uk/en/articles/6934220-what-is-the-maximum-total-loss"],
        {f"phase{i+1}":phase(daily_pct=dy,daily_basis="reset_balance",overall_pct=dd,drawdown="static",target_pct=t,min_days=3,notes=["Daily allowance depends on day-start balance (not initial allocation). Server reset time and qualified-account conditions require confirmation."]) for i,t in enumerate([dd,5])})
add("ftmo-2step","ftmo","FTMO 2-Step",[FTMO],{
    **{f"phase{i+1}":phase(daily_pct=5,daily_basis="initial",overall_pct=10,drawdown="static",target_pct=t,min_days=4,reset_zone="Europe/Prague",notes=["Trading days count opened trades. Standard and Swing restrictions differ; no official rule-status checks."]) for i,t in enumerate([10,5])},
    "funded":phase(daily_pct=5,daily_basis="initial",overall_pct=10,drawdown="static",reset_zone="Europe/Prague",split_display="Up to 90%",notes=["Standard and Swing news and holding restrictions differ; contract and reward eligibility not verified."])})

# Explicit 8% and 10% variants; the selected reward cycle is not inferred.
for goal in (8,10):
    add(f"fundingpips-2step{goal}","fundingpips",f"2-Step Standard ({goal}% target)",["https://assets.fundingpips.com/trading-rules/two_step.pdf","https://fundingpips.com/hi/2-step-standard"],{
        **{f"phase{i+1}":phase(daily_pct=5,daily_basis="reset_higher",overall_pct=10,drawdown="static",target_pct=t,min_days=3,notes=["Daily loss is calculated using the higher of equity and balance at server reset. Server timezone and other rules require confirmation."]) for i,t in enumerate([goal,5])},
        "funded":phase(daily_pct=5,daily_basis="reset_higher",overall_pct=10,drawdown="static",split_display="Depends on selected reward cycle",reward_cycle="Selected reward cycle; additional conditions",notes=["Daily loss uses higher reset balance/equity. Confirm Master agreement and restrictions."])})
FIRM_LABELS={"fundingpips":"FundingPips","ftm":"Funded Trader Markets","atlas":"Atlas Funded","fundednext":"FundedNext","alpha":"Alpha Capital","ftmo":"FTMO"}
def identify(account, profile):
    detected=account_service.detect_firm(account.broker or "", account.server or "")
    if detected: return detected[0], detected[1], "broker/server name (suggestion)"
    claimed=account_service.detect_firm(profile.firm_name or "", "")
    if claimed: return claimed[0], claimed[1], "profile label (user supplied)"
    return None, profile.firm_name, "Unrecognized firm"

def binding(account, profile):
    return [account.id,account.identity_key,account.provider,account.platform,account.server,account.mt5_login,account.currency,profile.firm_name,profile.account_type,profile.created_at.isoformat()]

def key(profile): return f"funded.provider-rules.{profile.id}"

def stored(db,account,profile):
    try: val=json.loads(get_setting(db,key(profile)) or "{}")
    except (TypeError,ValueError): return None
    return val.get("config") if isinstance(val,dict) and val.get("binding")==binding(account,profile) else None

def configured_rules(conf):
    if conf["plan"]=="custom":
        c=RuleFile.model_validate(conf["custom"])
        return c.rules.model_dump(), [c.source_url], c.source_date.isoformat(), c.program, c.provider
    p=CATALOG[conf["plan"]]
    # Public 100K comparison has a documented exception for 300K Nitro.
    rules=dict(p["phases"][conf["phase"]])
    if conf["plan"]=="ftm-nitro" and conf["allocation"]==300000 and conf["phase"]=="phase1":
        rules["daily_pct"]=3
    return rules,p["sources"],p["reviewed"],p["name"],FIRM_LABELS[p["firm"]]

def configure(db,account,profile,payload):
    firm, _, _=identify(account,profile)
    if payload.plan=="custom":
        if payload.custom is None or payload.custom.phase!=payload.phase:
            raise ValueError("Import a valid rules file for the selected account phase.")
    else:
        plan=CATALOG.get(payload.plan)
        if not plan or plan["firm"]!=firm or payload.phase not in plan["phases"] or payload.custom is not None:
            raise ValueError("Choose a supported plan and phase for the detected firm.")
        if firm=="ftm" and account.currency.upper()!="USD":
            raise ValueError("FTM public comparison uses USD allocations. Import your exact contract instead.")
        if firm=="ftm" and payload.allocation>=300000 and not (payload.plan=="ftm-nitro" and payload.phase=="phase1" and payload.allocation==300000):
            raise ValueError("Large account exceptions require an exact contract rule file.")
    conf=payload.model_dump(mode="json")
    set_setting(db,key(profile),json.dumps({"binding":binding(account,profile),"config":conf},allow_nan=False))

def aware(value):
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)

def trading_day(dt,zone,hour):
    local=aware(dt).astimezone(zone)
    return (local-timedelta(days=1)).date() if local.hour<hour else local.date()

def calculate(r,conf,trades,summary,now=None):
    now=now or datetime.now(timezone.utc)
    since=aware(datetime.fromisoformat(conf["since"]))
    alloc=conf["allocation"]
    trades=[t for t in trades if t.exit_time and t.net_pl is not None and since<=aware(t.exit_time)<=now and math.isfinite(t.net_pl)]
    net=sum(t.net_pl for t in trades)
    # Allowance estimates deliberately do not rely on a reconstructed reset equity.
    daily=alloc*r["daily_pct"]/100 if r["daily_pct"] is not None and r["daily_basis"]=="initial" else None
    overall=alloc*r["overall_pct"]/100 if r["overall_pct"] is not None else None
    floor=alloc-overall if overall is not None and r["drawdown"]=="static" else None
    balance=summary.get("current_balance")
    equity=summary.get("current_equity")
    fresh=summary.get("balance_status")=="recent" and summary.get("balance_source")!="journal"
    remaining=min(balance,equity)-floor if fresh and balance is not None and equity is not None and floor is not None else None
    groups=defaultdict(float)
    zone=None
    if r["reset_zone"]!="unknown":
        try: zone=ZoneInfo(r["reset_zone"])
        except ZoneInfoNotFoundError: pass
    if zone:
        for t in trades: groups[trading_day(t.exit_time,zone,r["reset_hour"])]+=t.net_pl
    best=max(0,max(groups.values(),default=0)) if zone and trades else None
    today=groups.get(trading_day(now,zone,r["reset_hour"]),0) if zone else None
    qualifying=sum(v>=alloc*r["qualified_pct"]/100-1e-9 for v in groups.values()) if zone and r["qualified_pct"] is not None else None
    target=alloc*r["target_pct"]/100 if r["target_pct"] is not None else None
    share=100*best/net if best is not None and net>0 and r["consistency_basis"] in ("net_profit","nitro_evaluation") else None
    # Nitro evaluation target can increase after a large day; display the candidate target, not a verdict.
    goal=max(target or 0,best*100/r["consistency_pct"]) if best is not None and r["consistency_pct"] and r["consistency_basis"]=="nitro_evaluation" else target
    short=[t for t in trades if r["min_hold_seconds"] and t.entry_time and 0 <= (aware(t.exit_time)-aware(t.entry_time)).total_seconds()<r["min_hold_seconds"] and t.net_pl>0]
    def rounded(n): return round(n,2) if n is not None else None
    return {"trade_count":len(trades),"cycle_profit":rounded(net),"today_realized":rounded(today),"recorded_days":len(groups) if zone else None,
            "qualifying_days":qualifying,"best_day":rounded(best),"best_day_share":rounded(share),"daily_allowance":rounded(daily),
            "overall_allowance":rounded(overall),"static_floor":rounded(floor),"static_remaining":rounded(remaining),
            "target_amount":rounded(target),"adjusted_target":rounded(goal),"short_profit_at_risk":rounded(sum(t.net_pl for t in short)) if r["min_hold_seconds"] else None,
            "short_trade_count":len(short) if r["min_hold_seconds"] else None,
            "daily_remaining":None,"official_status":"Not available","as_of":now.isoformat()}

def monitor(db,profile,summary):
    account=db.get(models.Account,profile.account_id)
    firm,label,detection=identify(account,profile)
    options=[{"id":k,"name":p["name"],"phases":list(p["phases"]),"preview":p["phases"],"source_urls":p["sources"]} for k,p in CATALOG.items() if p["firm"]==firm]
    name=" ".join((profile.profile_name,account.name,account.account_type or "")).lower()
    # Suggest only explicit distinctive plan names. Never infer a generic 1-Step/2-Step variant.
    aliases={"ftm-nitro":r"\bnitro\b","ftm-plus":r"\b2[ -]step plus\b","ftm-standard":r"\binstant standard\b","ftm-pro":r"\binstant pro\b","ftm-instant-plus":r"\binstant plus\b","atlas-access":r"\baccess\b","fundednext-stellar2":r"\bstellar 2[ -]step\b","alpha-pro8":r"\bpro\s*8%","alpha-pro10":r"\bpro\s*10%","ftmo-2step":r"\bftmo 2[ -]step\b"}
    matches=[o["id"] for o in options if o["id"] in aliases and re.search(aliases[o["id"]],name)]
    out={"firm":label,"detection":detection,"options":options,"suggested_plan":matches[0] if len(matches)==1 else None,"active":False,"config":None,"rules":None,"analysis":None,"source_urls":[],"reviewed":None,"program":None}
    conf=stored(db,account,profile)
    if conf:
        try:
            validated=Configure.model_validate(conf)
            conf=validated.model_dump(mode="json")
            if conf["plan"]!="custom" and CATALOG[conf["plan"]]["firm"]!=firm: return out
            r,urls,reviewed,program,provider=configured_rules(conf)
        except (KeyError,ValueError,TypeError): return out
        since=aware(datetime.fromisoformat(conf["since"]))
        trades=db.scalars(select(models.Trade).where(models.Trade.account_id==account.id,models.Trade.exit_time>=since.replace(tzinfo=None))).all()
        out.update(active=True,config=conf,rules=r,source_urls=urls,reviewed=reviewed,program=program,firm=provider,analysis=calculate(r,conf,trades,summary))
    return out
