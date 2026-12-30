import {useEffect,useState,useRef,type FormEvent} from "react";
import {ListChecks,CalendarDays,CheckCircle2,Flame,Plus,Trash2,Save,TrendingUp} from "lucide-react";
import {CategoryHeader,CategorySection} from "../../components/CategoryWorkspace";
import {request} from "../../lib/api";
import {localDay} from "../../pages/categoryCalendar";
import "./habit-tools.css";

type Habit={label:string;done:boolean};
type Entry={day:string;items:Habit[];notes:string};
type Summary={day:string;complete:number;total:number};
type Tracker={entry:Entry;saved:boolean;history:Summary[];streak:number};
const today=()=>localDay(new Date());
const shift=(day:string,delta:number)=>{const [y,m,d]=day.split("-").map(Number);return localDay(new Date(y,m-1,d+delta))};
const errorMessage=(e:unknown)=>e instanceof Error?e.message:"Could not save habits.";
export default function HabitTracker(){
 const [day,setDay]=useState(today),[data,setData]=useState<Tracker|null>(null),[entry,setEntry]=useState<Entry|null>(null);
 const [custom,setCustom]=useState(""),[busy,setBusy]=useState(true),[saving,setSaving]=useState(false),[dirty,setDirty]=useState(false),[status,setStatus]=useState(""),[error,setError]=useState(""),[retry,setRetry]=useState(0);
 const requestId=useRef(0);
 useEffect(()=>{const id=++requestId.current;setBusy(true);setError("");setStatus("");setData(null);setEntry(null);setDirty(false);setCustom("");
  request<Tracker>("/api/habits/"+day).then(r=>{if(id===requestId.current){setData(r);setEntry(r.entry)}}).catch(e=>{if(id===requestId.current)setError(errorMessage(e))}).finally(()=>{if(id===requestId.current)setBusy(false)});
  return()=>{requestId.current++};
 },[day,retry]);
 useEffect(()=>{if(!dirty)return;const warn=(e:BeforeUnloadEvent)=>{e.preventDefault();e.returnValue=""};window.addEventListener("beforeunload",warn);return()=>window.removeEventListener("beforeunload",warn)},[dirty]);
 function changeDate(v:string){if(!v||v>today()||saving)return;if(dirty&&!window.confirm("Discard unsaved habit changes?"))return;setDay(v)}
 function change(next:Entry){setEntry(next);setDirty(true);setStatus("")}
 function add(e:FormEvent){e.preventDefault();if(!entry)return;const label=custom.trim();if(!label||entry.items.length>=24)return;if(entry.items.some(i=>i.label.toLowerCase()===label.toLowerCase())){setError("That habit is already on the list.");return}change({...entry,items:[...entry.items,{label,done:false}]});setCustom("");setError("")}
 async function save(){if(!entry||saving)return;const id=requestId.current;setSaving(true);setError("");try{const r=await request<Tracker>("/api/habits/"+entry.day,{method:"PUT",body:JSON.stringify({items:entry.items,notes:entry.notes})});if(id===requestId.current){setData(r);setEntry(r.entry);setDirty(false);setStatus("Saved to journal.")}}catch(e){if(id===requestId.current)setError(errorMessage(e))}finally{if(id===requestId.current)setSaving(false)}}
 const completed=entry?.items.filter(i=>i.done).length??0;
 const total=entry?.items.length??0;
 const hist=data?.history??[], done=hist.reduce((s,r)=>s+r.complete,0),items=hist.reduce((s,r)=>s+r.total,0),rate=items?Math.round(done/items*100):null;
 const map=new Map(hist.map(r=>[r.day,r]));
 return <div className="category-workspace habit-workspace page-enter">
  <CategoryHeader title="Daily Habit Tracker" subtitle="Build a consistent trading routine and review your personal progress." icon={ListChecks}/>
  <div className="habit-toolbar glass pro-card"><label><CalendarDays size={17}/> Journal date <input type="date" min="1900-01-01" max={today()} value={day} onChange={e=>changeDate(e.target.value)} disabled={saving}/></label><button className="pro-btn" onClick={()=>changeDate(today())} disabled={saving}>Today</button><span className="habit-muted">Personal routine · all accounts</span></div>
  {error&&<div className="pro-error" role="alert">{error} {!entry&&<button onClick={()=>setRetry(r=>r+1)} className="pro-btn">Retry</button>}</div>}
  {busy&&<p role="status" className="pro-skeleton">Loading your saved habits…</p>}
  {entry&&data&&<><div className="habit-stat-grid">
    <div className="glass pro-stat"><small>Today's checklist {day!==today()?"(selected day)":""}</small><strong>{completed}/{total}</strong><progress max={total} value={completed}/><span>{dirty?"Unsaved changes":data.saved?"Saved daily entry":"Not logged yet"}</span></div>
    <div className="glass pro-stat"><small>30-day completion</small><strong>{rate===null?"—":rate+"%"}</strong><span>Saved habits only · {hist.length} days logged</span></div>
    <div className="glass pro-stat"><small>Full-completion streak</small><strong><Flame size={23}/> {data.streak} days</strong><span>Consecutive fully completed days through selected date</span></div>
  </div>
  <div className="habit-layout">
   <CategorySection title="Daily checklist" icon={CheckCircle2}>
    <div className="habit-list">{entry.items.map((item,i)=><div key={i} className="habit-row"><label><input type="checkbox" checked={item.done} disabled={saving} onChange={e=>change({...entry,items:entry.items.map((h,j)=>j===i?{...h,done:e.target.checked}:h)})}/><span>{item.label}</span></label><button type="button" className="pro-btn habit-remove" aria-label={"Remove "+item.label} title="Remove habit" disabled={saving||total===1} onClick={()=>change({...entry,items:entry.items.filter((_,j)=>i!==j)})}><Trash2 size={16}/></button></div>)}</div>
    <form className="habit-add" onSubmit={add}><input aria-label="Custom habit" placeholder="Add a personal habit" maxLength={120} value={custom} onChange={e=>setCustom(e.target.value)} disabled={saving||total>=24}/><button className="pro-btn" disabled={saving||total>=24||!custom.trim()}><Plus size={16}/> Add</button></form>
    <p className="habit-muted">New dates start with the latest previous saved checklist, unchecked. Edit the list to suit your routine.</p>
    <label className="habit-notes">Daily reflection<textarea rows={4} maxLength={4000} value={entry.notes} disabled={saving} onChange={e=>change({...entry,notes:e.target.value})} placeholder="What went well? What will I improve tomorrow?"/></label>
    <div className="habit-toolbar"><button className="pro-btn primary" disabled={saving||(!dirty&&data.saved)} onClick={save}><Save size={16}/>{saving?"Saving…":"Save daily entry"}</button><span role="status">{status|| (dirty?"Remember to save before leaving this panel.":"")}</span></div>
   </CategorySection>
   <CategorySection title="30-day progress" icon={TrendingUp}>
    <div className="habit-calendar" aria-label="Habit completion by day">{Array.from({length:30},(_,i)=>shift(day,i-29)).map(d=>{const r=map.get(d),percentage=r?Math.round(r.complete/r.total*100):null;return <button key={d} className={"habit-day"+(d===day?" selected":"")} aria-label={d+": "+(r?r.complete+" of "+r.total+" habits":"not logged")} title={d+": "+(percentage===null?"Not logged":percentage+"%")} disabled={saving} onClick={()=>changeDate(d)}><span>{d.slice(-2)}</span><div className="habit-day-track"><i style={{height:(percentage??0)+"%"}}/></div><small>{percentage===null?"—":percentage+"%"}</small></button>})}</div>
    <p className="habit-muted">Unlogged days are shown as —, not as failures. Completion reflects your own checked-off habits; it is not a trading profit score.</p>
    <h3 className="habit-subheading">Recent saved days</h3>{hist.length===0?<p className="habit-muted">Save your first checklist to see progress here.</p>:hist.slice().reverse().slice(0,7).map(r=><button key={r.day} className="habit-history" onClick={()=>changeDate(r.day)} disabled={saving}><span>{r.day}</span><progress max={r.total} value={r.complete}/><strong>{r.complete}/{r.total}</strong></button>)}
   </CategorySection>
  </div></>}
 </div>
}
