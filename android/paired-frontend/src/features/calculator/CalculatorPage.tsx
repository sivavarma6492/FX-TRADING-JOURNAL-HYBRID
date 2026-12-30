import {useState,type FormEvent} from "react";
import {Calculator,History,Delete,ShieldAlert} from "lucide-react";
import {Link} from "react-router-dom";
import {CategoryHeader,CategorySection} from "../../components/CategoryWorkspace";
import {calculate} from "./arithmetic";
import "../habits/habit-tools.css";

const keys=["AC","(",")","⌫","7","8","9","÷","4","5","6","×","1","2","3","−","0",".","%","+","="];
export default function CalculatorPage(){
 const [expression,setExpression]=useState(""),[result,setResult]=useState(""),[error,setError]=useState(""),[history,setHistory]=useState<{expression:string;result:string}[]>([]),[evaluated,setEvaluated]=useState(false);
 function solve(e?:FormEvent){e?.preventDefault();try{const value=String(calculate(expression));setResult(value);setHistory(h=>[{expression,result:value},...h].slice(0,20));setExpression(value);setEvaluated(true);setError("")}catch(e){setResult("");setError(e instanceof Error?e.message:"Invalid calculation")}}
 function key(k:string){setError("");if(k==="AC"){setExpression("");setResult("");setEvaluated(false);return}if(k==="="){solve();return}if(k==="⌫"){setExpression(s=>s.slice(0,-1));setEvaluated(false);setResult("");return}setExpression(s=>(evaluated&&/^[0-9.(]$/.test(k)?k:s+k).slice(0,180));setEvaluated(false);setResult("")}
 return <div className="category-workspace calc-workspace page-enter">
  <CategoryHeader title="Calculator" subtitle="Quick calculations for your journal, without opening another application." icon={Calculator}/>
  <div className="calc-layout">
   <CategorySection title="Calculator" icon={Calculator}>
    <form onSubmit={solve} className="calc-display"><input aria-label="Arithmetic expression" value={expression} maxLength={180} onChange={e=>{setExpression(e.target.value);setResult("");setError("");setEvaluated(false)}} placeholder="0" autoComplete="off" inputMode="text"/><output aria-live="polite">{result||"—"}</output>{error&&<p role="alert" className="pro-error">{error}</p>}</form>
    <div className="calc-keypad">{keys.map(k=><button key={k} type="button" aria-label={k==="⌫"?"Delete last character":k==="AC"?"Clear":k==="="?"Calculate":k} className={k==="="?"calc-equals":""} style={k==="="?{gridColumn:"1/-1"}:undefined} onClick={()=>key(k)}>{k==="⌫"?<Delete size={19} style={{margin:"auto"}}/>:k}</button>)}</div>
    <p className="habit-muted" style={{marginTop:12}}>Type expressions or use the keypad. Percent means divide by 100: 5000 × 1% = 50.</p>
   </CategorySection>
   <CategorySection title="Calculation history" icon={History} action={<button className="pro-btn" disabled={!history.length} onClick={()=>setHistory([])}>Clear</button>}>
    <div className="calc-history">{history.length?history.map((h,i)=><button key={i} title="Use result" onClick={()=>{setExpression(h.result);setResult(h.result);setEvaluated(true);setError("")}}><small>{h.expression} =</small><strong>{h.result}</strong></button>):<p className="habit-muted">Your calculations will appear here during this session.</p>}</div>
    <div className="habit-toolbar" style={{marginTop:20}}><Link to="/risk" className="pro-btn"><ShieldAlert size={16}/>Position size and risk calculator</Link></div>
   </CategorySection>
  </div>
 </div>
}
