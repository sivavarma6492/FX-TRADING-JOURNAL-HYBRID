import {Link as WorkspaceLink} from "react-router-dom";
import BrokerReturn from "../funded/BrokerReturn";
import { useEffect, useState } from "react";
import {scopeStore} from "../../store/scopeStore";
import { Link2, ShieldCheck, Wallet, Activity, TrendingUp, Briefcase, FileDown, RefreshCw, Cloud } from "lucide-react";
import PageHeader from "../../components/PageHeader";
import StatCard from "../../components/ui/StatCard";
import { Section, inputCls } from "../../components/Field";
import { request } from "../../lib/api";

type Position={uid:string;symbol:string;direction:string;lot_size:number;entry_price:number;current_price:number;net_pl:number;stop_loss:number|null;take_profit:number|null};
type Account={id:number;name:string;broker:string;login:string;server:string;currency:string;status:string;error?:string;at?:string;summary?:{balance:number;equity:number;profit:number;margin:number;freeFunds:number};positions?:Position[];pending?:Record<string,unknown>[]|null;symbols?:Record<string,unknown>[]|null;ledger_available?:boolean;events?:{action:string;message:string;at:string;imported:number}[];access_right?:string;retry_at?:number;history_at?:string;section_errors?:Record<string,string>};
type Preview={rows:number;imported:number;duplicate:number;net_pl:number;broker:string;login:string};
type TestReading={broker:string;server:string;login:string;currency:string;account_type:string;summary:{balance:number;equity:number;profit?:number;margin?:number;freeFunds?:number};at?:string};
const money=(n:number|undefined|null)=>n==null?"—":new Intl.NumberFormat(undefined,{style:"currency",currency:"USD"}).format(n);
const native=()=>Boolean((window as any).JournalFiles);
const FTM="https://platform.fundedtradermarkets.com/";
const DIRECTORY="https://match-trader.com/brokers/";
function openPlatform(url:string){
 const w=window as any;
 if(w.__fxjNativeShell&&w.chrome?.webview){w.chrome.webview.postMessage({action:"open",platform:"matchtrader",url});return}
 if(w.JournalNews?.openMatchTerminal){w.JournalNews.openMatchTerminal(url,"light");return}
 window.open(url,"_blank","noopener,noreferrer")
}
const btn="inline-flex items-center justify-center gap-2 rounded-xl bg-accent px-4 py-2.5 text-sm font-extrabold text-white shadow-lg shadow-accent/30 hover:brightness-110 disabled:opacity-60";
const template="trade_id,symbol,direction,lot_size,entry_price,exit_price,entry_time,exit_time,net_pl,commission,swap,stop_loss,take_profit,gross_pl\r\n";
const pretty=(s:string)=>s.replace(/_/g," ");
function time(v?:string){return v?new Date(v.endsWith("Z")||v.includes("+")?v:v+"Z").toLocaleString():"—"}
function downloadTemplate(){const link=document.createElement("a");const url=URL.createObjectURL(new Blob([template],{type:"text/csv;charset=utf-8"}));link.href=url;link.download="match-trader-statement-template.csv";link.click();setTimeout(()=>URL.revokeObjectURL(url),5000)}
export default function MatchTraderPage(){
 const [cloudUrl,setCloudUrl]=useState(()=>{try{return localStorage.getItem("fxj.hosted-url")??""}catch{return ""}});
 const [accounts,setAccounts]=useState<Account[]>([]),[token,setToken]=useState(""),[days,setDays]=useState(30),[consent,setConsent]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState(""),[message,setMessage]=useState("");
 const [mode,setMode]=useState({hosted:false,can_manage:false}),[tab,setTab]=useState<"api"|"statement">("api"),[login,setLogin]=useState(""),[broker,setBroker]=useState(""),[reconnect,setReconnect]=useState<number|null>(null),[reading,setReading]=useState<TestReading|null>(null);
 const [stmtName,setStmtName]=useState(""),[stmtBroker,setStmtBroker]=useState(""),[stmtLogin,setStmtLogin]=useState(""),[allocation,setAllocation]=useState(""),[csv,setCsv]=useState(""),[preview,setPreview]=useState<Preview|null>(null),[file,setFile]=useState(""),[ledger,setLedger]=useState<{id:number;rows:Record<string,unknown>[];available:boolean}|null>(null);
 const load=async()=>{try{setAccounts(await request<Account[]>("/api/matchtrader/status"));}catch(e){setError((e as Error).message)}};
 useEffect(()=>{void load();request<typeof mode>("/api/matchtrader/mode").then(setMode).catch(()=>{});const i=setInterval(load,30000);return()=>clearInterval(i)},[]);
 const credentials=()=>({token:token.trim(),days,read_only:consent,expected_login:login.trim(),expected_broker:broker.trim()});
 async function call(path:string,body:object){
  setBusy(true);setError("");setMessage("");
  try{const result=await request<{imported?:number}>("/api/matchtrader/"+path,{method:"POST",body:JSON.stringify(body)});
   setMessage(result.imported===undefined?"Disconnected. Imported journal data retained.":`Account reading saved · ${result.imported} new closed trades imported. See account cards for any unavailable sections.`);
   setToken("");setReading(null);setConsent(false);setReconnect(null); await load();window.dispatchEvent(new Event("focus"));
  }catch(e){setError((e as Error).message);await load()}finally{setBusy(false)}
 }
 async function test(){setBusy(true);setError("");setReading(null);try{setReading(await request<TestReading>("/api/matchtrader/test",{method:"POST",body:JSON.stringify(credentials())}));}catch(e){setError((e as Error).message)}finally{setBusy(false)}}
 const stmt=()=>({name:stmtName,broker:stmtBroker,login:stmtLogin,starting_balance:Number(allocation),currency:"USD",csv});
 async function statement(commit:boolean){setBusy(true);setError("");setMessage("");try{const r=await request<Preview>("/api/matchtrader/statement/"+(commit?"import":"preview"),{method:"POST",body:JSON.stringify({...stmt(),confirm:commit})});if(commit){setMessage(`Imported ${r.imported} new statement trades; skipped ${r.duplicate} identical records. Find the account under Trading Accounts and Funded Account. Not a live connection.`);setPreview(null);await load();window.dispatchEvent(new Event("focus"))}else setPreview(r)}catch(e){setError((e as Error).message)}finally{setBusy(false)}}
 const can=mode.can_manage && !native();
 return <div className="page-enter space-y-5">
 <PageHeader title="Match-Trader" subtitle="Multi-platform integration · official read-only Trader API or statement import" icon={Link2} bare/>
 <Section title="Connect your real trading account">
 <div className="grid gap-3 md:grid-cols-2">
 <div className="rounded-xl border border-emerald-400/30 p-4 space-y-2"><h3 className="font-bold">Funded Trader Markets (FTM)</h3><p className="text-sm">Sign in on the official FTM terminal with your existing account or its supported QR login.</p><button className={btn} onClick={()=>openPlatform(FTM)}>Open FTM terminal</button></div>
 <div className="rounded-xl border border-accent/30 p-4 space-y-2"><h3 className="font-bold">Other Match-Trader brokers</h3><p className="text-sm">Find your broker's own platform. No need to manually enter its URL for journal sync.</p><button className={btn} onClick={()=>openPlatform(DIRECTORY)}>Find my broker</button></div></div>
 <p className="text-sm mt-3"><b>1. Sign in on the provider</b> · <b>2. Select your trading account and create a read-only API token</b> · <b>3. Verify and connect below.</b> Repeat for each account. Account balances are fetched directly from the authenticated API; signing in to a terminal alone does not authorize journal sync.</p>
 </Section>
 <BrokerReturn/>
 <div className="flex flex-wrap gap-2"><WorkspaceLink className="live-chart-button" to="/workspace?platform=matchtrader">Open official trading terminal ↗</WorkspaceLink><WorkspaceLink className="live-chart-button" to="/mt5">MetaTrader 5</WorkspaceLink><WorkspaceLink className="live-chart-button" to="/accounts">Trading accounts / manual</WorkspaceLink></div>
 <div className="flex items-start gap-3 rounded-xl border border-emerald-400/30 bg-emerald-400/10 p-3 text-sm"><ShieldCheck className="h-5 w-5 shrink-0 text-emerald-500"/>Read-only journal. Match-Trader website login is separate from Trader API access. No orders are sent.</div>
 <details className="glass-panel rounded-xl p-4"><summary className="cursor-pointer font-bold">{mode.hosted?"Cloud journal":"Optional cloud synchronization"}</summary><div className="mt-3"><div className="flex gap-3 items-start"><Cloud className="h-5 w-5 shrink-0 text-accent"/><div className="text-sm">{mode.hosted?"This is your hosted journal. Desktop and phone can sign in to this same HTTPS address; syncing continues while this server is running.":"Local sync requires the journal service to run. To sync while your laptop is off, deploy the included private cloud backend and sign in at its HTTPS address on both devices. Hosting is not automatically activated."}</div></div>{!mode.hosted&&<div className="flex flex-wrap gap-2 mt-3"><input type="url" className={inputCls+" flex-1 min-w-0"} aria-label="Your hosted journal HTTPS address" placeholder="https://your-journal-domain" value={cloudUrl} onChange={e=>setCloudUrl(e.target.value)}/><button className="pill" onClick={()=>{try{const u=new URL(cloudUrl.trim());if(u.protocol!=="https:"||u.username||u.password||u.search||u.hash)throw Error();localStorage.setItem("fxj.hosted-url",u.origin);window.open(u.origin,"_blank","noopener,noreferrer")}catch{setError("Enter your deployed journal HTTPS address without credentials or query parameters.")}}}>Open hosted journal ↗</button></div>}</div></details>
 {native()&&<Section title="Android direct mode"><p className="text-sm">Use the existing separate direct mode with an authorized token, or open your hosted journal in the phone browser. Direct mode does not share desktop notes.</p><button className={btn+" mt-3"} onClick={()=> (window as any).JournalFiles.openMatch()}>Open Match-Trader direct mode</button></Section>}
 {can&&<Section title={reconnect!=null?"Reconnect your trading account":"Link account and verify balance"}>
 <div className="flex flex-wrap gap-2 mb-4"><button className={tab==="api"?btn:"pill"} onClick={()=>setTab("api")}>API connection</button><button className={tab==="statement"?btn:"pill"} onClick={()=>{setTab("statement");setToken("");setReading(null)}}>Import statement (no API)</button></div>
 {tab==="api"?<form className="space-y-3" onSubmit={e=>{e.preventDefault();void call(reconnect?reconnect+"/reconnect":"connect",credentials())}}>
 <p className="text-sm">Open <b>API Access</b> in your broker's Match-Trader platform and generate a read-only token for the account. If it is missing, request access from your broker or use the statement option. The official Trader API uses a separate account token, not your web login password. USD accounts only.</p>
 <details><summary className="cursor-pointer text-sm font-bold">Optional account verification fields</summary><div className="grid gap-3 sm:grid-cols-2 mt-2"><label className="block text-sm">Expected trading account ID (optional)<input className={inputCls+" mt-1 w-full"} value={login} onChange={e=>{setLogin(e.target.value);setReading(null)}} placeholder="Your account number"/></label><label className="block text-sm">Expected broker (optional)<input className={inputCls+" mt-1 w-full"} value={broker} onChange={e=>{setBroker(e.target.value);setReading(null)}} placeholder="Exact broker display name"/></label></div></details>
 {reconnect!=null&&<p className="text-sm">Replacing token for connection #{reconnect}. A token for another account is rejected. <button type="button" className="pill" onClick={()=>{setReconnect(null);setToken("");setBroker("");setLogin("");setReading(null)}}>Cancel</button></p>}
 <label className="block text-sm">Read-only API token<input className={inputCls+" mt-1 w-full"} type="password" autoComplete="off" spellCheck={false} value={token} onChange={e=>{setToken(e.target.value);setReading(null)}} required placeholder="Paste account API token"/></label>
 <p className="text-xs break-all">Official endpoint: https://trader-api.match-trader.com/v1. Broker URL is detected from the token; it is never used as a credential destination.</p>
 <label className="block text-sm">Initial trade history<select className={inputCls+" mt-1"} value={days} onChange={e=>setDays(Number(e.target.value))}>{[7,30,90,365].map(n=><option key={n} value={n}>{n} days</option>)}</select></label>
 <label className="flex items-start gap-2 text-sm"><input type="checkbox" checked={consent} onChange={e=>setConsent(e.target.checked)}/>I generated a read-only token. Store it securely in {mode.hosted?"the encrypted server vault":"Windows Credential Manager"}.</label>
 {reading&&<div className="rounded-xl border border-emerald-500/40 p-3 text-sm"><b>Identity verified through the API</b><p>{reading.broker} · {reading.login} · {reading.account_type} · {reading.currency}</p><p className="break-all">{reading.server}</p><div className="grid grid-cols-2 gap-2 mt-2">{[["Balance",reading.summary.balance],["Equity",reading.summary.equity],["Floating P/L",reading.summary.profit],["Free margin",reading.summary.freeFunds]].map(([label,n])=><div key={String(label)} className="rounded-lg bg-emerald-500/10 p-2"><span>{label}</span><b className="block">{money(n as number|undefined)}</b></div>)}</div><p>Verified at {time(reading.at)}</p><p>History permissions are checked during import. No token was saved by this test.</p></div>}
 <div className="flex flex-wrap gap-2"><button type="button" className="pill" disabled={busy||!token.trim()||!consent} onClick={()=>void test()}>Test connection</button><button className={btn} disabled={busy||!token.trim()||!consent}>{busy?"Working…":reconnect?"Reconnect account":"Connect and save balance"}</button></div>
 </form>:<div className="space-y-3"><p className="text-sm">Export your actual closed positions from your broker's platform. Map the exported columns to the template; use unique closed-execution IDs, UTC or explicit timezone offsets, lot sizes and actual signed commission/swap and net P/L. This creates a separate statement-only account and does not connect live.</p>
 <button className="pill" onClick={downloadTemplate}><FileDown size={16}/> Download CSV template</button>
 <div className="grid gap-3 sm:grid-cols-2">{[["Account name",stmtName,setStmtName],["Broker or prop firm",stmtBroker,setStmtBroker],["Trading account ID",stmtLogin,setStmtLogin],["Actual starting allocation (USD)",allocation,setAllocation]].map(([label,value,setter])=><label key={label as string} className="block text-sm">{label as string}<input className={inputCls+" w-full mt-1"} type={label==="Actual starting allocation (USD)"?"number":"text"} value={value as string} disabled={busy} onChange={e=>{(setter as (s:string)=>void)(e.target.value);setPreview(null)}}/></label>)}</div>
 <label className="block text-sm">Mapped CSV file<input className={inputCls+" w-full mt-1"} type="file" accept=".csv,text/csv" disabled={busy} onChange={async e=>{setPreview(null);setCsv("");setFile("");const f=e.target.files?.[0];if(!f)return;if(f.size>5_000_000){setError("CSV exceeds 5 MB");return}setFile(f.name);setCsv(await f.text())}}/></label>
 {native()&&<label className="block text-sm">Or paste mapped CSV<textarea className={inputCls+" w-full mt-1"} value={csv} onChange={e=>{setCsv(e.target.value);setPreview(null)}}/></label>}
 <button className="pill" disabled={busy||!csv||!stmtName.trim()||!stmtBroker.trim()||!stmtLogin.trim()||!(Number(allocation)>0)} onClick={()=>void statement(false)}>Validate and preview {file}</button>
 {preview&&<div className="rounded-xl border p-3 text-sm space-y-2"><b>{preview.broker} · {preview.login}</b><p>{preview.rows} unique records · {preview.imported} new · {preview.duplicate} already saved · Statement net P/L {money(preview.net_pl)}</p><p>Confirm that this statement is for the entered account. Do not import the same history into a separate API-connected account.</p><button className={btn} disabled={busy} onClick={()=>void statement(true)}>Confirm import</button></div>}
 </div>}
 </Section>}
 {!can&&!native()&&<p className="text-sm">Read-only phone view. Manage the connection on your desktop or hosted journal.</p>}
 {error&&<div role="alert" className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 break-words">{error}</div>}
 {message&&<div role="status" className="rounded-xl border border-emerald-500/40 p-3">{message}</div>}
 {!accounts.length&&<Section title="API accounts"><p className="text-sm">No linked Match-Trader API accounts yet. If your broker has not enabled API Access, import a statement instead.</p></Section>}
 {accounts.map(a=><Section key={a.id} title={a.name}>
 <div className="flex flex-wrap items-center gap-2 text-sm"><b>{a.broker} · Account {a.login??"—"} · {a.currency}</b><span className={a.status==="connected"?"text-emerald-500":"text-amber-500"}>{a.status==="connected"?"Auto-sync enabled":a.status==="retrying"?"Retry scheduled":a.status==="auth_required"?"New token required":a.status==="permission_required"?"Permission required":pretty(a.status)}</span><span>Balance updated: {time(a.at)}</span></div>
 {a.error&&<p className="text-sm text-rose-500">{a.error}</p>}
 <p className="text-xs">Closed trade history: {time(a.history_at)}{a.retry_at&&a.retry_at>Date.now()/1000?" · Retry scheduled":""}</p>
 {Object.keys(a.section_errors??{}).length>0&&<div className="rounded-xl border border-amber-400/40 bg-amber-400/10 p-3 text-sm"><b>Balance verified · partial data access</b>{Object.entries(a.section_errors??{}).map(([section,why])=><p key={section}>{pretty(section)}: {why}</p>)}<p>Saved trades are retained. Retry after checking API permissions or connectivity.</p></div>}
 <div className="flex flex-wrap gap-2 mt-2"><WorkspaceLink className="pill" to="/" onClick={()=>scopeStore.set(a.id)}>View this account on Dashboard</WorkspaceLink></div>
 <div className="grid grid-cols-2 gap-3 xl:grid-cols-4">
 <StatCard tone="green" icon={Wallet} label="Balance" value={money(a.summary?.balance)} sub="Last broker reading"/>
 <StatCard tone="cyan" icon={Activity} label="Equity" value={money(a.summary?.equity)} sub="Last broker reading"/>
 <StatCard tone="purple" icon={TrendingUp} label="Floating P/L" value={money(a.summary?.profit)} sub="Last broker reading"/>
 <StatCard tone="amber" icon={Briefcase} label="Open positions" value={a.positions==null?"—":String(a.positions.length)} sub="Last broker reading"/>
 </div>
 <div className="flex flex-wrap gap-4 text-sm mt-3"><span>Used margin: {money(a.summary?.margin)}</span><span>Free margin: {money(a.summary?.freeFunds)}</span><span>Symbols: {a.symbols?.length??"Unavailable"}</span><span>Account permission: {a.access_right??"Unknown"}</span></div>
 {can&&<div className="flex flex-wrap gap-2 mt-3">{!["disconnected","auth_required","permission_required"].includes(a.status)&&<><button className={btn} disabled={busy} onClick={()=>void call(a.id+"/sync",{})}><RefreshCw size={15}/> Sync now</button><button className="pill" disabled={busy} onClick={()=>void call(a.id+"/sync",{days})}>Import {days} days</button></>}<button className="pill" disabled={busy} onClick={()=>{setTab("api");setReconnect(a.id);setToken("");setConsent(false);setLogin(a.login??"");setBroker("");setReading(null);window.scrollTo({top:0,behavior:"smooth"})}}>Replace token / reconnect</button>{a.status!=="disconnected"&&<button className="pill" disabled={busy} onClick={()=>{if(confirm("Remove the saved token? Imported trades remain."))void call(a.id+"/disconnect",{})}}>Disconnect</button>}<WorkspaceLink className="pill" to="/accounts">Manage or delete journal account</WorkspaceLink></div>}
 <h3 className="mt-4 text-sm font-bold">Open positions (last reading)</h3>
 {(a.positions??[]).map(p=><div key={p.uid} className="flex flex-wrap justify-between gap-2 py-2 border-b border-white/10 text-sm"><b>{p.symbol}</b><span>{p.direction} · {p.lot_size} lots</span><span>SL {p.stop_loss??"—"} / TP {p.take_profit??"—"}</span><span className={p.net_pl>=0?"text-emerald-500":"text-rose-500"}>{money(p.net_pl)}</span></div>)}
 {!a.positions?.length&&<p className="text-sm">{a.positions?"No open positions in the last reading.":"No position reading available."}</p>}
 <h3 className="mt-3 text-sm font-bold">Pending orders</h3>{a.pending==null?<p className="text-sm">Not available or permission not granted.</p>:a.pending.length===0?<p className="text-sm">No pending orders in last reading.</p>:a.pending.map((p,i)=><div key={String(p.id??i)} className="text-sm border-b py-2">{String(p.symbol??"—")} · {String(p.side??p.type??"—")} · {String(p.volume??"—")} lots</div>)}
 <div className="flex flex-wrap gap-2 mt-3"><button className="pill" onClick={async()=>{try{const r=await request<{available:boolean;rows:Record<string,unknown>[]}>(`/api/matchtrader/${a.id}/ledger`);setLedger({...r,id:a.id})}catch(e){setError((e as Error).message)}}}>View imported cash ledger</button><WorkspaceLink className="pill" to="/funded">Funded rules & tracker</WorkspaceLink></div>
 {ledger?.id===a.id&&<div className="text-sm max-h-64 overflow-auto mt-2"><p>{ledger.available?"Account ledger records (last imported history).":"Ledger not available on latest reading. Previously imported records retained."}</p>{ledger.rows.filter(r=>["DEPOSIT","WITHDRAWAL"].includes(String(r.type))).map((r,i)=><div key={i} className="flex gap-4 py-2 border-b"><b>{String(r.type)}</b><span>{String(r.amount??r.value??"—")}</span><span>{typeof r.timestamp==="number"?new Date(r.timestamp).toLocaleString():""}</span></div>)}</div>}
 {!!a.events?.length&&<details className="mt-4"><summary className="cursor-pointer font-bold text-sm">Synchronization history</summary>{a.events.map((e,i)=><div key={i} className="flex flex-wrap gap-2 text-sm py-1 border-b"><span>{time(e.at)}</span><b>{pretty(e.action)}</b><span>{e.message}{e.imported?" · "+e.imported+" new trades":""}</span></div>)}</details>}
 </Section>)}
 <p className="text-xs">Starting balance derived from an API history window is an estimate, not the firm's original allocation. Firm rules must be configured from official documentation or your account agreement. Token replacement is manual because the current Trader API does not document a refresh flow.</p>
 </div>
}
