import {useState, type FormEvent} from "react";
import {ShieldCheck, FileUp, AlertTriangle, Save, Target, Clock3, Activity, Banknote, RefreshCw} from "lucide-react";
import {CategorySection} from "../../components/CategoryWorkspace";
import {RefMetric, RefBar} from "../../components/ReferenceWidgets";
import {Field,inputCls} from "../../components/Field";
import {api,type FundedProfile,type ProviderRules,type RuleFile} from "../../lib/api";
import {useFundedRemote} from "../../lib/remote";

const PHASES={phase1:"Phase 1 / evaluation",phase2:"Phase 2 / verification",funded:"Funded / instant"};
type Phase=keyof typeof PHASES;
const dateLocal=(s:string)=>{const d=new Date(s);return new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,16)};
const pct=(n:number|null)=>n==null?"Not specified":n.toLocaleString()+"%";
const dd={static:"Static",trailing_balance:"Trailing balance",trailing_lock:"Trailing balance · locks at initial allocation",trailing_equity:"Trailing equity",unknown:"Not specified"};
const basis={initial:"Initial allocation",reset_balance:"Balance at daily reset",reset_equity:"Equity at daily reset",reset_higher:"Higher of reset balance and equity",unknown:"Not specified"};
export default function ProviderRuleMonitor({profile,onChange}:{profile:FundedProfile;onChange:(p:FundedProfile)=>void}){
  const remote=useFundedRemote();
  const m=profile.provider_monitor,c=m?.config;
  const [plan,setPlan]=useState(c?.plan??m?.suggested_plan??"");
  const [phase,setPhase]=useState<Phase| "">(c?.phase??"");
  const [allocation,setAllocation]=useState(c?String(c.allocation):"");
  const [since,setSince]=useState(c?dateLocal(c.since):"");
  const [file,setFile]=useState<RuleFile|null>(c?.custom??null);
  const [confirmed,setConfirmed]=useState(false);
  const [edit,setEdit]=useState(!m?.active);
  const [busy,setBusy]=useState(false),[error,setError]=useState("");
  const option=m?.options.find(o=>o.id===plan);
  const phases=plan==="custom"?(file?[file.phase]:[]):option?.phases??[];
  const preview=plan!=="custom"&&phase?option?.preview[phase]:null;
  const cur=profile.currency;
  const money=(v:number|null|undefined)=>v==null?"Unavailable":new Intl.NumberFormat(undefined,{style:"currency",currency:cur,maximumFractionDigits:2}).format(v);
  if(!m)return null;
  const a=m.analysis,r=m.rules;
  async function readFile(f:File|undefined){
    if(!f)return;setError("");setConfirmed(false);
    try{
      if(f.size>32768)throw Error("Rule file exceeds 32 KB.");
      const data=JSON.parse(await f.text()) as RuleFile;
      if(!data?.rules||typeof data.program!=="string"||typeof data.provider!=="string"||typeof data.source_url!=="string"||typeof data.source_date!=="string"||!Object.prototype.hasOwnProperty.call(PHASES,data.phase)) throw Error("Invalid rule file. Use the schema in docs/provider-rule-import.md.");
      setFile(data);setPlan("custom");setPhase(data.phase);
    }catch(e){setError((e as Error).message);setFile(null);setPlan("custom");setPhase("");}
  }
  async function save(e:FormEvent){
    e.preventDefault(); if(!phase||!plan||!allocation||!since||!confirmed)return;
    setBusy(true);setError("");
    try{
      const result=await api.configureProviderRules(profile.profile_id,{plan,phase,allocation:Number(allocation),since:new Date(since).toISOString(),confirmed:true,custom:plan==="custom"?file:null});
      onChange(result);setEdit(false);setConfirmed(false);
    }catch(e){setError((e as Error).message)}finally{setBusy(false)}
  }
  async function clear(){
    if(!window.confirm("Disable this rule monitor? Existing manual rules and trading records stay unchanged."))return;
    setBusy(true);setError("");try{onChange(await api.clearProviderRules(profile.profile_id));setEdit(true)}catch(e){setError((e as Error).message)}finally{setBusy(false)}
  }
  function choose(x:string){setPlan(x);setPhase("");setConfirmed(false)}
  function details(r:ProviderRules){
    return <div className="ref-list">
      <div><span>Daily loss limit</span><b>{pct(r.daily_pct)} · {basis[r.daily_basis]}</b></div>
      <div><span>Maximum drawdown</span><b>{pct(r.overall_pct)} · {dd[r.drawdown]}</b></div>
      <div><span>Profit target</span><b>{pct(r.target_pct)}</b></div>
      <div><span>Minimum trading days</span><b>{r.min_days==null?"Not specified":r.min_days===0?"None":r.min_days+(r.qualified_pct!=null?" · ≥ "+r.qualified_pct+"% each":"")}</b></div>
      <div><span>Consistency cap</span><b>{pct(r.consistency_pct)}</b></div>
      <div><span>Reward share / cycle</span><b>{r.split_display} · {r.reward_cycle}</b></div>
      <div><span>Trading-day reset</span><b>{r.reset_zone==="unknown"?"Not confirmed":String(r.reset_hour).padStart(2,"0")+":00 · "+r.reset_zone}</b></div>
      {r.min_hold_seconds!=null&&<div><span>Short trade restriction</span><b>{r.min_hold_seconds} seconds</b></div>}
    </div>
  }
  return <CategorySection title="Provider Rule Monitor" icon={ShieldCheck} action={<span className="ref-pill">{m.active?"Journal estimate":"Confirm plan"}</span>}>
    <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
      <div><h3 className="text-lg font-semibold text-zinc-100">{m.firm}</h3><p className="ref-note">{m.detection} · {m.program??"Choose your exact program"}{m.reviewed? " · Source date "+m.reviewed:""}</p></div>
      {!remote&&m.active&&<button className="ref-btn" onClick={()=>setEdit(!edit)}>{edit?"Close settings":"Change program / cycle"}</button>}
    </div>
    {!m.active&&<p className="ref-note mb-3">{m.options.length?"Matching program profiles are available. Select your exact plan and phase once, then confirm your allocation and cycle start.":"No matching built-in rule catalog. Import a source-backed rule JSON file or keep the manual tracker."} Trading platform access does not reveal your signed prop-firm contract.</p>}
    {remote&&edit&&<p className="ref-note">Configure on Windows, then refresh the paired journal.</p>}
    {error&&<p role="alert" className="category-status error">{error}</p>}
    {!remote&&edit&&<form onSubmit={save} className="space-y-4">
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Field label="Program"><select className={inputCls} required value={plan} onChange={e=>choose(e.target.value)}><option value="">Select exact plan</option>{m.options.map(o=><option value={o.id} key={o.id}>{o.name}</option>)}<option value="custom">Import own rule file</option></select></Field>
        <Field label="Stage"><select className={inputCls} required value={phase} onChange={e=>{setPhase(e.target.value as Phase);setConfirmed(false)}}><option value="">Select stage</option>{phases.map(p=><option key={p} value={p}>{PHASES[p]}</option>)}</select></Field>
        <Field label={"Original allocation ("+cur+")"} hint="Not current balance"><input className={inputCls} type="number" min="0.01" max="10000000000" step="0.01" required value={allocation} onChange={e=>{setAllocation(e.target.value);setConfirmed(false)}}/></Field>
        <Field label="Phase / payout cycle start" hint="Local date and time"><input className={inputCls} type="datetime-local" required value={since} onChange={e=>{setSince(e.target.value);setConfirmed(false)}}/></Field>
      </div>
      {plan==="custom"&&<div className="space-y-2"><label className="ref-btn cursor-pointer"><FileUp size={16}/> Import authorized plan JSON<input type="file" accept=".json,application/json" className="sr-only" onChange={e=>void readFile(e.target.files?.[0])}/></label>{file&&<span className="ref-note ml-2">{file.provider} · {file.program}</span>}<p className="ref-note">Use docs/provider-rule-import.md in the source ZIP. Import only rule facts from an authorized export or contract; do not include passwords, login IDs, tokens or personal information. Source is user-provided, not authenticated.</p></div>}
      {preview&&<div className="rounded-lg border border-white/10 p-3 space-y-2">{details(preview)}{(plan==="custom"?(file?[file.source_url]:[]):option?.source_urls??[]).map(u=>/^https:\/\//.test(u)&&<a key={u} href={u} target="_blank" rel="noreferrer noopener" className="block break-all text-xs underline">Rule source: {u}</a>)}</div>}
      {plan==="ftm-nitro"&&Number(allocation)===300000&&<p className="ref-note">300K Nitro evaluation has a documented 3% daily limit exception. Funded 300K requires an exact rule-file import.</p>}
      <label className="flex gap-2 items-start text-sm"><input className="mt-1" type="checkbox" checked={confirmed} onChange={e=>setConfirmed(e.target.checked)}/> I confirm the selected plan, allocation, phase and cycle start match my agreement. I understand this is an estimate, not official account status.</label>
      <button className="ref-btn primary" disabled={busy||!confirmed||!phase||!plan||!allocation||!since||(plan==="custom"&&!file)}><Save size={15}/>{busy?"Saving…":"Activate rule monitor"}</button>
      {m.active&&<button type="button" className="ref-btn ml-2" disabled={busy} onClick={()=>void clear()}>Disable monitor</button>}
    </form>}
    {a&&r&&<>
      <div className="ref-metrics mt-4">
        <RefMetric icon={Banknote} label="Cycle net P/L" value={money(a.cycle_profit)} detail={a.trade_count+" recorded closed trades"} tone={a.cycle_profit<0?"red":"green"}/>
        <RefMetric icon={ShieldCheck} label="Daily loss allowance" value={a.daily_allowance==null?pct(r.daily_pct):money(a.daily_allowance)} detail="Remaining limit unavailable without reset data" tone="orange"/>
        <RefMetric icon={Activity} label="Nominal overall loss limit" value={money(a.overall_allowance)} detail={dd[r.drawdown]} tone="blue"/>
        <RefMetric icon={Target} label="Qualifying days" value={a.qualifying_days==null?"—":a.qualifying_days+(r.min_days!=null?" / "+r.min_days:"")} detail="Recorded net P/L · not firm-confirmed" tone="purple"/>
      </div>
      <div className="category-two mt-3">
        <div className="rounded-lg border border-white/10 p-3 space-y-2">
          <h4 className="font-semibold">Rule details</h4>{details(r)}
          {c?.plan==="custom"&&<p className="ref-note">User-supplied rules (not authenticated).</p>}
          {m.source_urls.map((u,i)=><a key={u} href={u} target="_blank" rel="noreferrer noopener" className="block text-xs underline break-all">Source {i+1}: {u}</a>)}
          {r.notes.map((n,i)=><p key={i} className="ref-note">{n}</p>)}
        </div>
        <div className="rounded-lg border border-white/10 p-3 space-y-3">
          <h4 className="font-semibold">Account analysis</h4>
          {a.target_amount!=null&&<RefBar label="Recorded P/L vs target" value={Math.max(0,a.cycle_profit/(a.adjusted_target??a.target_amount)*100)} tone="purple" detail={money(a.adjusted_target??a.target_amount)}/>}
          <div className="ref-list">
            <div><span>Today's recorded realized P/L</span><b>{money(a.today_realized)}</b></div>
            <div><span>Best recorded day</span><b>{money(a.best_day)}</b></div>
            <div><span>Best day / net cycle profit</span><b>{a.best_day_share==null?"Unavailable":pct(a.best_day_share)}</b></div>
            <div><span>Overall static floor (if applicable)</span><b>{money(a.static_floor)}</b></div>
            <div><span>Distance to static floor (recent reading)</span><b>{money(a.static_remaining)}</b></div>
            {a.short_trade_count!=null&&<div><span>Profitable short trades ({a.short_trade_count})</span><b>{money(a.short_profit_at_risk)}</b></div>}
            <div><span>Official payout / violation status</span><b>Not available</b></div>
          </div>
          <p className="ref-note flex gap-2"><Clock3 size={14}/> Calculated {new Date(a.as_of).toLocaleString()} from linked journal records.</p>
          <p className="ref-note flex gap-2"><AlertTriangle size={16}/> Missing reset equity, exact high-water mark, deductions, account add-ons, cash flows and incomplete records can change all results. No official pass, breach or payout approval is inferred.</p>
          <button type="button" className="ref-btn" onClick={async()=>{setBusy(true);setError("");try{const p=(await api.fundedProfiles()).items.find(x=>x.profile_id===profile.profile_id);if(p)onChange(p)}catch(e){setError((e as Error).message)}finally{setBusy(false)}}} disabled={busy}><RefreshCw size={14}/> Refresh account analysis</button>
        </div>
      </div>
    </>}
  </CategorySection>
}
