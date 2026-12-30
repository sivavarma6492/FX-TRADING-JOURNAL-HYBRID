import {useEffect,useMemo,useState} from "react";
import {CalendarClock, RefreshCw, FileUp, Newspaper, Globe2, Monitor} from "lucide-react";
import {useRemote} from "../../lib/remote";
import PageHeader from "../../components/PageHeader";
import {parseCalendar,filterCalendar,type CalendarEvent} from "./calendar";
import "../../workspace-panels.css";
const CALENDAR="https://www.forexfactory.com/calendar";
const NEWS="https://www.forexfactory.com/news";
const EMBED=CALENDAR+"?embed=true";
const impacts=[["all","All impact levels"],["high","High impact"],["medium","Medium impact"],["low","Low impact"],["holiday","Holiday"],["non-economic","Non-economic"]];
type Section="calendar"|"news";
type Host={__fxjNativeForex?:boolean;JournalFiles?:unknown;JournalNews?:{open:(section:Section,theme:string)=>void};chrome?:{webview?:{postMessage:(message:object)=>void}}};
const host=()=>window as unknown as Host;
export default function NewsPage(){
 const mobile=Boolean(host().JournalFiles),phone=Boolean(host().JournalNews?.open),shell=Boolean(host().__fxjNativeForex&&host().chrome?.webview),remote=useRemote(),setup=!remote&&!mobile&&location.hostname==="127.0.1.1";
 const [mode,setMode]=useState<"official"|"file">("official"),[revision,setRevision]=useState(0),[section,setSection]=useState<Section>("calendar"),[embed,setEmbed]=useState(false),[consent,setConsent]=useState(false),[status,setStatus]=useState(""),[busy,setBusy]=useState(false),[events,setEvents]=useState<CalendarEvent[]|null>(null),[filename,setFilename]=useState(""),[loadedAt,setLoadedAt]=useState(0),[notice,setNotice]=useState(""),[currency,setCurrency]=useState("all"),[impact,setImpact]=useState("all"),[upcoming,setUpcoming]=useState(false),[zone,setZone]=useState("Asia/Kolkata"),[now,setNow]=useState(Date.now());
 useEffect(()=>{const timer=setInterval(()=>setNow(Date.now()),30000);return()=>clearInterval(timer)},[]);
 useEffect(()=>{if(!setup||shell)return;const check=()=>fetch("/native-workspace/status",{cache:"no-store"}).then(r=>r.json()).then(s=>{setStatus(s.message||"");setBusy(s.state==="setting-up")}).catch(()=>{});const timer=setInterval(check,2000);void check();return()=>clearInterval(timer)},[setup,shell]);
 function open(section:Section){if(shell){host().chrome?.webview?.postMessage({action:"open-forex",section});return}if(phone){host().JournalNews?.open(section,document.documentElement.dataset.theme==="dark"?"dark":"light");return}setSection(section);setEmbed(true);setRevision(v=>v+1)}
 async function enable(){if(!consent||busy)return;setBusy(true);try{
 const preferences:Record<string,string>={},urls:Record<string,string>={};
 for(const k of ["sivaaho.appearance","sivaaho.wallpaper.v1","fxj.sidebar.sections","fxj.workspace.last"]){const v=localStorage.getItem(k);if(v!==null)preferences[k]=v}
 try{const v=JSON.parse(localStorage.getItem("fxj.official-terminals.v1")||"{}");for(const k of ["mt5","matchtrader"])if(typeof v[k]==="string"&&v[k])urls[k]=v[k]}catch{}
 const r=await fetch("/native-workspace/enable",{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json","X-Journal-Native":"1"},body:JSON.stringify({purpose:"news",consent:true,preferences,urls})});const data=await r.json();setStatus(data.message||"");setBusy(data.state==="setting-up")
 }catch(e){setStatus((e as Error).message);setBusy(false)}}
 const currencies=useMemo(()=>Array.from(new Set((events??[]).map(e=>e.currency))).sort(),[events]);
 const shown=useMemo(()=>filterCalendar(events??[],currency,impact,upcoming,now),[events,currency,impact,upcoming,now]);
 const date=new Intl.DateTimeFormat(undefined,{timeZone:zone==="local"?undefined:zone,weekday:"short",month:"short",day:"numeric",hour:"2-digit",minute:"2-digit",timeZoneName:"short"});
 async function load(file:File|undefined){if(!file)return;setNotice("");try{if(file.size>4_000_000)throw Error("Choose a weekly JSON file under 4 MB.");const items=parseCalendar(await file.text());setEvents(items);setFilename(file.name);setLoadedAt(Date.now());setCurrency("all");setImpact("all");setMode("file")}catch(e){setNotice((e as Error).message)}}
 return <div className="page-enter workspace-page">
   <PageHeader title="Forex Factory News" subtitle="Economic releases, event impact and market headlines" icon={CalendarClock} bare/>
   <div className="workspace-banner glass"><div><h2>Economic calendar</h2><p>See scheduled releases and their impact. Release times, forecasts and figures can change. Verify the official release and your funded firm's news restrictions.</p></div><span className="workspace-chip"><Globe2 size={16}/> Forex Factory</span></div>
   <div className="workspace-tabs" role="group" aria-label="Calendar source"><button type="button" aria-pressed={mode==="official"} onClick={()=>setMode("official")}><CalendarClock size={17}/> Official Forex Factory</button><button type="button" aria-pressed={mode==="file"} onClick={()=>setMode("file")}><FileUp size={17}/> Weekly JSON export</button></div>
   {mode==="official"&&<section className="glass workspace-card space-y-3">
   <div className="workspace-spread"><div><h2>Calendar &amp; market news</h2><p>Official Forex Factory pages in your journal. Internet required.</p></div><span className="workspace-chip"><Monitor size={16}/> In-app news</span></div>
   {(shell||phone)&&<div className="workspace-actions"><button className="pro-btn" onClick={()=>open("calendar")}><CalendarClock size={16}/> Open calendar in app</button><button className="pro-btn" onClick={()=>open("news")}><Newspaper size={16}/> Open market news in app</button></div>}
   {!shell&&!phone&&setup&&<div className="space-y-3"><h3>Enable permanent Forex Factory tab</h3><label className="news-check"><input type="checkbox" checked={consent} onChange={e=>setConsent(e.target.checked)}/> Allow one-time Microsoft WebView2 setup</label><button className="pro-btn" disabled={!consent||busy} onClick={()=>void enable()}>Enable in-app Forex Factory</button>{status&&<p role="status" className="workspace-note">{status}</p>}</div>}
   {!shell&&!phone&&!mobile&&<div className="workspace-actions"><button className="pro-btn" onClick={()=>open("calendar")}>Try embedded calendar</button><button className="pro-btn" onClick={()=>open("news")}>Try embedded news</button>{embed&&<button className="pro-btn" onClick={()=>setRevision(v=>v+1)}><RefreshCw size={15}/> Reload</button>}</div>}
   {embed&&!shell&&!phone&&!mobile&&<iframe key={revision} src={section==="calendar"?EMBED:NEWS} title="Official Forex Factory" className="news-calendar-frame" sandbox="allow-scripts allow-same-origin allow-forms" referrerPolicy="no-referrer"/>}
   {mobile&&!phone&&<p className="workspace-note">Update to the new Android app for in-app news, or import a weekly export.</p>}
   <p className="workspace-note">The official website controls availability. Native view avoids iframe restrictions; external publishers are blocked. No fake news or prices.</p>
   </section>}
   {mode==="file"&&<section className="glass workspace-card space-y-4">
      <div className="workspace-spread"><div><h2>View your downloaded calendar</h2><p>Open Forex Factory's calendar, choose Weekly Export → JSON, then select the downloaded file. Data stays in this view; no upload or automatic scraping.</p></div><div className="workspace-actions"><label className="pro-btn cursor-pointer"><FileUp size={16}/> Select JSON <input className="sr-only" type="file" accept=".json,application/json" onChange={e=>{void load(e.currentTarget.files?.[0]);e.currentTarget.value=""}}/></label></div></div>
      {notice&&<p role="status" className="workspace-note">{notice}</p>}
      {events!==null&&<><div className="workspace-spread"><p className="workspace-note">Imported {filename} · {new Date(loadedAt).toLocaleString()} · saved export only, not live data</p><button className="pro-btn" onClick={()=>{setEvents(null);setFilename("");setNotice("")}}>Clear export</button></div>
      <div className="workspace-actions news-filters"><label>Currency<select value={currency} onChange={e=>setCurrency(e.target.value)}><option value="all">All currencies</option>{currencies.map(c=><option key={c}>{c}</option>)}</select></label><label>Impact<select value={impact} onChange={e=>setImpact(e.target.value)}>{[...impacts,...Array.from(new Set(events.map(e=>e.impact.toLowerCase()))).filter(i=>!impacts.some(([k])=>k===i)).map(i=>[i,i])].map(([v,l])=><option value={v} key={v}>{l}</option>)}</select></label><label>Timezone<select value={zone} onChange={e=>setZone(e.target.value)}><option value="Asia/Kolkata">India (IST)</option><option value="local">Device local</option><option value="UTC">UTC</option></select></label><label className="news-check"><input type="checkbox" checked={upcoming} onChange={e=>setUpcoming(e.target.checked)}/> Upcoming only</label></div>
      <p className="workspace-note">{shown.length} of {events.length} events · blank figures were not included in the export.</p><div className="pro-table"><table><thead><tr><th>Date / time</th><th>Currency</th><th>Impact</th><th>Event</th><th>Actual</th><th>Forecast</th><th>Previous</th></tr></thead><tbody>{shown.map((e,i)=><tr key={e.date+"-"+i}><td>{date.format(e.date)}</td><td>{e.currency}</td><td><span className={"news-impact "+e.impact.toLowerCase()}>{e.impact}</span></td><td>{e.title}</td><td>{e.actual||"—"}</td><td>{e.forecast||"—"}</td><td>{e.previous||"—"}</td></tr>)}</tbody></table>{!shown.length&&<p className="workspace-note">No events match these filters.</p>}</div></>}
      {events===null&&<p className="workspace-empty">No calendar file selected. Import an official weekly export to see its events, currencies and impact ratings.</p>}
   </section>}
 </div>;
}
