import {useEffect,useState} from "react";
import {Link} from "react-router-dom";
import {ShieldCheck} from "lucide-react";
import {request} from "../../lib/api";
type Rule={key:string;label:string;unit:string;current:number|null;limit:number|null;used_pct:number|null};
type Report={id:number;name:string;at:string|null;fresh:boolean;status:string;realized:number|null;floating:number|null;daily_remaining:number|null;overall_remaining:number|null;margin_utilization:number|null;risk_amount:number|null;average_rr:number|null;thresholds:number[];rules:Rule[]};
const fmt=(n:number|null,unit="")=>n==null?"—":n.toLocaleString(undefined,{maximumFractionDigits:2})+unit;
export default function MatchTraderRisk(){
 const [rows,setRows]=useState<Report[]>([]),[id,setId]=useState<number|null>(null),[error,setError]=useState(""),[manage,setManage]=useState(false);
 async function load(){try{setRows(await request<Report[]>("/api/matchtrader/risk"))}catch(e){setError((e as Error).message)}}
 useEffect(()=>{void load();request<{can_manage:boolean}>("/api/matchtrader/mode").then(r=>setManage(r.can_manage)).catch(()=>{});const t=setInterval(load,30000);return()=>clearInterval(t)},[]);
 if(!rows.length)return null;
 const r=rows.find(a=>a.id===id)??rows[0];
 async function change(v:number){try{await request("/api/matchtrader/"+r.id+"/alerts",{method:"POST",body:JSON.stringify({thresholds:r.thresholds.includes(v)?r.thresholds.filter(i=>i!==v):[...r.thresholds,v]})});await load()}catch(e){setError((e as Error).message)}}
 return <section className="ref-panel space-y-3"><div className="flex flex-wrap items-center gap-3"><ShieldCheck size={24}/><h2 className="text-lg font-bold">Match-Trader risk monitoring</h2><select aria-label="Match-Trader account" className="ref-select" style={{width:"auto"}} value={r.id} onChange={e=>setId(Number(e.target.value))}>{rows.map(a=><option key={a.id} value={a.id}>{a.name}</option>)}</select></div>
 <p className="ref-note">{r.fresh?"Recent broker snapshot":"Saved or disconnected reading — not current"} · {r.at?new Date(r.at).toLocaleString():"No reading"}. Daily estimates reset at UTC midnight; firm-specific rules may differ. No position is blocked or closed.</p>
 <div className="grid grid-cols-2 md:grid-cols-3 gap-3">{[["Realized P/L today",r.realized," USD"],["Floating P/L",r.floating," USD"],["Daily allowance estimate",r.daily_remaining," USD"],["Drawdown allowance estimate",r.overall_remaining," USD"],["Margin utilization",r.margin_utilization,"%"],["Open stop risk estimate",r.risk_amount," USD"]].map(([label,value,unit])=><div className="ref-callout" key={String(label)}><span className="ref-note">{String(label)}</span><div className="text-xl font-bold">{fmt(value as number|null,unit as string)}</div></div>)}</div>
 <p className="ref-note">Stop risk is only estimated for supported USD-quoted forex contracts with a known stop and contract size; other instruments are unknown. R:R (eligible positions): {fmt(r.average_rr,":1")}.</p>
 <div className="grid sm:grid-cols-2 gap-3">{r.rules.map(v=><div className="ref-list" key={v.key}><div><span>{v.label}</span><b>{fmt(v.current,v.unit)} / {fmt(v.limit,v.unit)}</b></div><div className="h-2 rounded-full overflow-hidden bg-zinc-500/20"><div className="h-full rounded-full transition-all duration-500" style={{width:Math.max(0,Math.min(100,v.used_pct??0))+"%",background:(v.used_pct??0)>=100?"var(--ref-red)":(v.used_pct??0)>=75?"#d68d26":"var(--ref-green)"}}/></div><span className="text-xs">{v.used_pct==null?"Unknown or not configured":fmt(v.used_pct,"%")+" of configured limit"}</span></div>)}</div>
 <div className="flex flex-wrap items-center gap-3 text-sm"><b>Risk alert thresholds</b>{[50,75,90,100].map(n=><label key={n} className="flex items-center gap-1"><input type="checkbox" disabled={!manage} checked={r.thresholds.includes(n)} onChange={()=>void change(n)}/>{n}%</label>)}<Link className="ref-btn" to="/funded">Funded account rules →</Link></div>
 {error&&<p role="alert" className="ref-note">{error}</p>}</section>
}
