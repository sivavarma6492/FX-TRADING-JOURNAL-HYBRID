import {useEffect,useState} from "react";
import {ChartCandlestick,ExternalLink,ShieldCheck,Monitor,PlugZap,Link2,AlertTriangle,CheckCircle2,Layers,RefreshCw} from "lucide-react";
import {Link,useSearchParams} from "react-router-dom";
import {useRemote} from "../../lib/remote";
import PageHeader from "../../components/PageHeader";
import "./workspace.css";
import TradingCommandWorkspace from "./TradingCommandWorkspace";
type Platform="mt5"|"matchtrader";
type Urls=Record<Platform,string>;
type NativeStatus={state:"idle"|"setting-up"|"ready"|"error"|"unsupported";message:string;enabled:boolean;urls:Urls};
const FTM_HOME="https://platform.fundedtradermarkets.com/";
const MATCH_HOME="https://match-trader.com/brokers/";
const names={mt5:"MetaTrader 5",matchtrader:"Match-Trader"};
const storage="fxj.official-terminals.v1",last="fxj.workspace.last";
const host=()=>window as unknown as {__fxjNativeShell?:boolean;chrome?:{webview?:{postMessage:(value:object)=>void}};JournalFiles?:unknown;JournalNews?:{openMatchTerminal?:(url:string,theme:string)=>void}};
const inShell=()=>host().__fxjNativeShell===true&&Boolean(host().chrome?.webview);
export function publicTerminalUrl(input:string):string{
 if(!/^https:\/\/[a-zA-Z0-9.-]+(?:\/[a-zA-Z0-9/._~+\-]*)?$/.test(input))throw new Error("Enter the public HTTPS terminal URL without credentials, query strings or tokens.");
 const u=new URL(input);
 if(!/^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$/i.test(u.hostname)||/\.(localhost|local|internal|lan|home|onion)$/i.test(u.hostname))throw new Error("Enter the verified broker's public domain, not an IP or local address.");
 return u.href;
}
function load():Urls {
 const result={mt5:"",matchtrader:""};
 try{const v=JSON.parse(localStorage.getItem(storage)||"{}");for(const p of ["mt5","matchtrader"] as Platform[])try{result[p]=publicTerminalUrl(v[p])}catch{}}catch{}
 return result;
}
function lastPlatform():Platform{try{return localStorage.getItem(last)==="matchtrader"?"matchtrader":"mt5"}catch{return "mt5"}}
function prefs():Record<string,string>{
 const out:Record<string,string>={};
 for(const k of ["sivaaho.appearance","sivaaho.wallpaper.v1",storage,"fxj.sidebar.sections",last])try{const v=localStorage.getItem(k);if(v!==null)out[k]=v}catch{}
 return out;
}
async function call(action:string,body?:object):Promise<NativeStatus>{
 const res=await fetch("/native-workspace/"+action,{credentials:"same-origin",cache:"no-store",...(body?{method:"POST",headers:{"Content-Type":"application/json","X-Journal-Native":"1"},body:JSON.stringify(body)}:{})});
 if(!res.ok){let message="Native workspace unavailable. Use the installed Windows journal.";try{message=(await res.json()).message||message}catch{}throw new Error(message)}
 return res.json();
}
export default function TradingWorkspace(){
 const [params,setParams]=useSearchParams();
 const platform:Platform=params.get("platform")==="matchtrader"?"matchtrader":params.get("platform")==="mt5"?"mt5":lastPlatform();
 if(params.get("platform")==="mt5"||params.get("platform")==="matchtrader"||params.get("view")==="terminals"){
  return <><div className="mb-3"><Link to="/workspace" className="ref-btn">← Trading Command Center</Link></div><PlatformWorkspace key={platform} platform={platform} pick={p=>{try{localStorage.setItem(last,p)}catch{}setParams({view:"terminals",platform:p})}}/></>;
 }
 return <TradingCommandWorkspace/>;
}
function PlatformWorkspace({platform,pick}:{platform:Platform;pick:(p:Platform)=>void}){
 const remote=useRemote(),shell=inShell(),mobile=Boolean(host().JournalFiles);
 const phone=Boolean(host().JournalNews?.openMatchTerminal);
 const available=!remote&&!mobile&&location.hostname==="127.0.1.1";
 const [saved,setSaved]=useState(load),[draft,setDraft]=useState(saved[platform]),[verified,setVerified]=useState(false);
 const [status,setStatus]=useState<NativeStatus|null>(null),[error,setError]=useState(""),[busy,setBusy]=useState(false);
 const [consent,setConsent]=useState(false);
 const url=saved[platform];
 const match=platform==="matchtrader";
 useEffect(()=>{try{localStorage.setItem(last,platform)}catch{}},[platform]);
 useEffect(()=>{if(!available)return;let active=true;const check=()=>call("status").then(s=>{if(active)setStatus(s)}).catch(()=>{});void check();const timer=window.setInterval(check,2000);return()=>{active=false;window.clearInterval(timer)}},[available]);
 async function persist(next:Urls){
  // Public addresses are saved locally; authenticated native settings also persist through restarts.
  if(available&&shell){const s=await call("save",{urls:next,platform});setStatus(s)}
  localStorage.setItem(storage,JSON.stringify(next));setSaved(next);
 }
 async function save(){
  setBusy(true);setError("");
  try{
   if(!verified)throw new Error("Verify the official URL first.");
   const address=publicTerminalUrl(draft.trim()),next={...saved,[platform]:address};
   await persist(next);setDraft(address);setVerified(false);
   if(shell)host().chrome?.webview?.postMessage({action:"configure",platform,url:address});
  }catch(e){setError((e as Error).message)}finally{setBusy(false)}
 }
 async function forget(){
  setBusy(true);setError("");
  try{await persist({...saved,[platform]:""});setDraft("");setVerified(false);if(shell)host().chrome?.webview?.postMessage({action:"forget",platform})}
  catch(e){setError((e as Error).message)}finally{setBusy(false)}
 }
 async function openNative(target?:string){
  if(busy||(!match&&!url))return;
  if(phone&&match){host().JournalNews?.openMatchTerminal?.(target||url||"",document.documentElement.dataset.theme==="dark"?"dark":"light");return}
  if(shell){host().chrome?.webview?.postMessage(match&&!target?{action:"open-match",platform}:{action:"open",platform,url:target||url});return}
  if(!available||!consent)return;
  setBusy(true);setError("");
  try{setStatus(await call("enable",{consent:true,urls:target?{...saved,[platform]:target}:saved,preferences:prefs(),platform,...(match?{purpose:"matchtrader"}:{})}))}
  catch(e){setError((e as Error).message)}finally{setBusy(false)}
 }
 return <section className="page-enter broker-workspace space-y-4" data-clay-category="workspace">
  <PageHeader title="Trading Workspace" subtitle="Permanent MT5 and Match-Trader terminal tabs" icon={ChartCandlestick} bare/>
  <div className="broker-tabs range-switch" role="tablist" aria-label="Trading platform">
   {(["mt5","matchtrader"] as Platform[]).map(p=><button role="tab" aria-selected={p===platform} key={p} className={p===platform?"active":""} onClick={()=>pick(p)}>{names[p]}{saved[p]?" · Saved":""}</button>)}
   <Link to="/terminal" className="broker-chart-link">Live Charts ↗</Link>
  </div>
  <div className="glass-panel rounded-2xl p-5 broker-permanent"><Layers size={30}/><div><h2 className="text-lg font-extrabold text-title">One application. Permanent terminals.</h2><p className="text-sm text-zinc-400">In the native Windows window, use the Journal, MT5 and Match-Trader tabs at the top. Switching views does not reload an opened trading terminal. Broker sign-in expires according to the provider's policy.</p></div>{shell?<span className="pill pill-ok"><CheckCircle2 size={16}/> Native window</span>:<span className="pill">Windows native setup</span>}</div>
  {match&&<div className="glass-panel rounded-2xl p-4 space-y-3">
  <div className="broker-setup-head"><div><h2 className="text-lg font-extrabold text-title">Launch Match-Trader</h2><p className="text-sm text-zinc-400">No URL required for FTM. Use the official broker directory for other providers.</p></div><span className="pill"><ShieldCheck size={15}/> Official platform</span></div>
  {shell||phone?<button className="live-chart-button broker-primary" onClick={()=>void openNative()}><Monitor size={16}/> Open Match-Trader in app</button>:<a className="live-chart-button" href={MATCH_HOME} target="_blank" rel="noopener noreferrer">Official broker directory <ExternalLink size={15}/></a>}
  <div className="flex flex-wrap gap-2">
  {shell||phone||available?<button className="live-chart-button" disabled={busy||(!shell&&!phone&&!consent)} onClick={()=>void openNative(FTM_HOME)}>Sign in to FTM</button>:<a className="live-chart-button" href={FTM_HOME} target="_blank" rel="noopener noreferrer">Sign in to FTM</a>}
  <Link to="/matchtrader" className="live-chart-button broker-primary"><Link2 size={16}/> Connect real account &amp; balance</Link>
  </div>
  <p className="text-xs text-zinc-400">For two accounts at the same broker, sign in and use the broker’s own account selector. Match-Trader does not offer a universal web login for every broker.</p>
 </div>}
 <details open={!match||undefined} className="glass-panel broker-setup rounded-2xl p-4"><summary className="cursor-pointer font-bold text-title">{match?"Advanced: custom broker address (optional)":"Configure MetaTrader 5"}</summary>
   <div className="broker-setup-head"><div><h2 className="text-lg font-extrabold text-title">{names[platform]} Web Terminal</h2><p className="text-sm text-zinc-400">Log in directly to the official platform using your existing account.</p></div><span className="pill"><ShieldCheck size={15}/> Official provider login</span></div>
   <label className="broker-field"><span>Official Web Terminal address</span><input type="url" value={draft} onChange={e=>{setDraft(e.target.value);setVerified(false)}} placeholder="https://your-broker.example.com/" autoComplete="off" spellCheck={false}/></label>
   <label className="broker-confirm"><input type="checkbox" checked={verified} onChange={e=>setVerified(e.target.checked)}/> I verified this public terminal URL with my broker or prop firm. It contains no credentials or tokens.</label>
   <div className="broker-actions"><button className="live-chart-button broker-primary" onClick={()=>void save()} disabled={!verified||!draft.trim()||busy}>Save terminal address</button>{url&&<button className="live-chart-button" onClick={()=>void forget()} disabled={busy}>Forget address</button>}</div>
   {error&&<div className="broker-error" role="alert"><AlertTriangle size={17}/>{error}</div>}
  </details>
  <div className="glass-panel rounded-2xl p-4 broker-window">
   <div className="broker-window-head"><div className="min-w-0"><h3 className="font-bold text-title">{names[platform]} · Native trading terminal</h3><p className="broker-domain">{url||(match?"Official broker directory / saved broker shortcuts":"No terminal configured")}</p></div><div className="broker-actions">
   {url&&!mobile&&<a className="live-chart-button" href={url} target="_blank" rel="noopener noreferrer"><ExternalLink size={16}/> Open official site</a>}
   {shell?<button className="live-chart-button broker-primary" onClick={()=>void openNative()} disabled={(!match&&!url)||busy}><Monitor size={16}/> Open permanent terminal</button>:null}
   </div></div>
   {!shell&&available&&<div className="broker-native-setup"><h3 className="font-bold text-title">Enable permanent Windows terminals</h3><p className="text-sm text-zinc-400">The one-time setup downloads the Microsoft WebView2 SDK and compiles the native host on your PC. It needs Internet access, Windows .NET Framework 4.8 and the installed Microsoft Edge WebView2 Runtime. Your existing browser and data remain intact.</p><label className="broker-confirm"><input type="checkbox" checked={consent} onChange={e=>setConsent(e.target.checked)}/> I approve the one-time Microsoft SDK download and native host setup.</label><button className="live-chart-button broker-primary" disabled={!consent||(!match&&!url)||busy||status?.state==="setting-up"} onClick={()=>void openNative()}>{status?.state==="setting-up"?<RefreshCw size={16} className="animate-spin"/>:<Monitor size={16}/>} {status?.state==="setting-up"?"Preparing native window…":status?.state==="ready"?"Open native journal window":"Enable permanent terminals"}</button>{status?.message&&<p role="status" className="text-sm text-zinc-400">{status.message}</p>}<p className="text-xs text-zinc-400">After setup, use the native window and close this older browser window. The desktop shortcut remembers native mode. If native startup fails, reopen the shortcut for browser mode.</p></div>}
   {shell&&<div className="broker-empty"><Monitor size={42}/><h3>{url||match?"Your terminal is ready to open":"Save your official address"}</h3><p>Open the permanent terminal above, or select its native tab at the top of the window. The Journal remains available in the first tab.</p></div>}
   {!available&&!shell&&(!phone||!match)&&<div className="broker-empty"><Monitor size={38}/><h3>Native terminals are available on Windows</h3><p>Use the verified official platform address in your system browser on this device.</p></div>}
   {phone&&match&&<button className="live-chart-button broker-primary" onClick={()=>void openNative()}><Monitor size={16}/> Launch native platform</button>}
   <footer className="broker-window-foot"><AlertTriangle size={16}/><span>Provider credentials and trade execution stay on the official platform. If WebView2 or sign-in is restricted, use the official site. Journal risk limits do not block broker orders.</span></footer>
  </div>
  <div className="glass-panel rounded-2xl p-4 broker-workspace-status"><div><h3 className="font-bold text-title">Journal synchronization</h3><p className="text-sm text-zinc-400">Trading in the terminal and read-only history sync remain separate. Link the same broker, server and trading account.</p></div><Link className="live-chart-button" to={platform==="mt5"?"/mt5":"/matchtrader"}>{platform==="mt5"?<PlugZap size={16}/>:<Link2 size={16}/>} {platform==="mt5"?"MT5 Connection":"Match-Trader Sync"}</Link></div>
 </section>
}
