/** Liquid panel response: one damped elastic surface with a continuous,
 * pointer-centred light/pressure field. No sampling of financial data. */
import type {WaterColor} from "./calmWater";
const clamp=(v:number,lo:number,hi:number)=>Math.max(lo,Math.min(hi,v));
const rgba=(c:WaterColor,a:number)=>"rgba("+c.join(",")+","+clamp(a,0,1).toFixed(3)+")";
const mix=(a:WaterColor,b:WaterColor,t:number)=>a.map((v,i)=>Math.round(v+(b[i]-v)*t)) as WaterColor;
type Property={name:string;value:string;priority:string};
export type ElasticPanel={el:HTMLElement;original:Property[];base:number[];w:number;h:number;px:number;py:number;vx:number;vy:number;wave:number;wv:number;canTransform:boolean};
const properties=["translate","scale","rotate","border-radius","border-top-left-radius","border-top-right-radius","border-bottom-right-radius","border-bottom-left-radius"];
// The actual card changes silhouette and position. Existing layout, transforms,
// borders, text styles and hit-testing remain the browser's own.
export function createElasticPanel(el:HTMLElement):ElasticPanel{
 const css=getComputedStyle(el),w=el.offsetWidth,h=el.offsetHeight;
 const radius=(v:string)=>{const [a,b=a]=v.split(/\s+/);const resolve=(s:string,size:number)=>s.endsWith("%")?parseFloat(s)*size/100:parseFloat(s)||0;return [resolve(a,w),resolve(b,h)]};
 return {el,original:properties.map(name=>({name,value:el.style.getPropertyValue(name),priority:el.style.getPropertyPriority(name)})),
  base:[css.borderTopLeftRadius,css.borderTopRightRadius,css.borderBottomRightRadius,css.borderBottomLeftRadius].flatMap(radius),
  w,h,px:0,py:0,vx:0,vy:0,wave:0,wv:0,
  canTransform:css.translate==="none"&&css.scale==="none"&&css.rotate==="none"};
}
export function restoreElasticPanel(p:ElasticPanel|null){
 if(!p)return;
 // Restore only owned inline properties; don't overwrite the rest of a card's style.
 for(const name of properties)p.el.style.removeProperty(name);
 for(const {name,value,priority} of p.original)if(value)p.el.style.setProperty(name,value,priority);
 p.el.removeAttribute("data-fluid-active");
}
type Motion={x:number;y:number;velocity:number;time:number;elapsed:number;strength:number;speed:number;fade:number;economy:boolean};
export function deformElasticPanel(p:ElasticPanel,m:Motion){
 const {el,w,h}=p;
 if(!el.isConnected)return null;
 const nx=clamp(m.x*2-1,-1,1),ny=clamp(m.y*2-1,-1,1);
 // Stable semi-implicit spring with bounded substeps. Pointer velocity excites
 // a second spring so a fast sweep leaves a soft wake rather than a rigid tilt.
 const step=Math.min(.09,m.elapsed/1000),steps=Math.max(1,Math.ceil(step/.012)),dt=step/steps;
 const drive=m.fade,stiffness=94+65*m.speed,damping=17+5*m.speed;
 for(let i=0;i<steps;i++){
  p.vx+=(stiffness*(nx*drive-p.px)-damping*p.vx)*dt;p.px+=p.vx*dt;
  p.vy+=(stiffness*(ny*drive-p.py)-damping*p.vy)*dt;p.py+=p.vy*dt;
  p.wv+=(92*(Math.min(1,m.velocity)*drive-p.wave)-13*p.wv)*dt;p.wave+=p.wv*dt;
 }
 const s=m.strength*(m.economy?.68:1),small=Math.min(1,h/80,w/120);
 const phase=m.time*.004*(.6+m.speed*.55);
 const beat=Math.sin(phase)*(.28+.72*Math.min(1,p.wave))*drive;
 const dx=clamp(p.px*6.2*s*small,-6,6),dy=clamp(p.py*5.2*s*small,-5,5);
 const stretch=drive*s*small;
 const sx=1+clamp((.010+.010*Math.abs(p.px)+.007*beat)*stretch,0,Math.min(.023,10/w));
 const sy=1+clamp((.011+.009*Math.abs(p.py)-.007*beat)*stretch,0,Math.min(.024,8/h));
 const radiusMax=Math.min(17,h*.18,w*.12);
 const corners=[[-1,-1],[1,-1],[1,1],[-1,1]];
 const rs=corners.map(([cx,cy],i)=>{
  const pull=cx*p.px+cy*p.py;
  const swirl=Math.sin(phase+i*1.7)*drive*(.33+.67*p.wave);
  const change=radiusMax*s*small*(.46*pull+.46*swirl);
  const rx=clamp(p.base[i*2]+change,Math.min(p.base[i*2],4),w*.48);
  const ry=clamp(p.base[i*2+1]+change*.78,Math.min(p.base[i*2+1],4),h*.48);
  return [rx.toFixed(2)+"px",ry.toFixed(2)+"px"];
 });
 const roll=p.px*.36*s*small;
 if(p.canTransform){
  el.style.setProperty("translate",dx.toFixed(2)+"px "+dy.toFixed(2)+"px","important");
  el.style.setProperty("scale",sx.toFixed(5)+" "+sy.toFixed(5),"important");
  // A tiny roll follows momentum, but no perspective or large tilt.
  el.style.setProperty("rotate",roll.toFixed(3)+"deg","important");
 }
 const radius=rs.map(v=>v[0]).join(" ")+" / "+rs.map(v=>v[1]).join(" ");
 el.style.setProperty("border-radius",radius,"important");
 if(el.dataset.fluidActive!=="true")el.setAttribute("data-fluid-active","true");
 // Return the applied transform so the companion optical canvas can follow
 // without forcing a synchronous layout/read after updating the DOM.
 return {dx:p.canTransform?dx:0,dy:p.canTransform?dy:0,sx:p.canTransform?sx:1,sy:p.canTransform?sy:1,roll:p.canTransform?roll:0,radius};
}
type FluidFrame={width:number;height:number;pointerX:number;pointerY:number;time:number;speed:number;intensity:number;reflection:number;dark:boolean;accent:WaterColor;background:boolean;economy:boolean;velocity:number};
/** A broad, layered free-form water surface, not bottom strips or concentric
 * ripple rings. A soft wake spans the whole panel and bends toward the mouse. */
export function paintFluidSurface(c:CanvasRenderingContext2D,f:FluidFrame){
 const {width:w,height:h,dark,accent}=f;if(w<8||h<8||f.intensity<=0)return;
 const a=f.intensity*(f.background?.58:1);
 const px=clamp(f.pointerX,0,w),py=clamp(f.pointerY,0,h);
 const phase=f.time*.0028*(.8+f.speed*.65);
 const ink=mix(accent,dark?[133,202,249]:[76,91,155],.28);
 const light:WaterColor=dark?[213,244,255]:[255,255,255];
 const teal=mix(ink,dark?[101,224,226]:[100,169,184],.48);
 // Broad pressure lens follows both pointer axes; spans upper and lower surface.
 const radius=Math.max(48,Math.min(420,Math.hypot(w,h)*.49));
 const lens=c.createRadialGradient(px,py,0,px,py,radius);
 lens.addColorStop(0,rgba(light,a*f.reflection*(dark?.24:.37)));
 lens.addColorStop(.25,rgba(teal,a*.13));lens.addColorStop(.57,rgba(ink,a*(dark?.16:.15)));
 lens.addColorStop(1,rgba(ink,0));c.fillStyle=lens;c.fillRect(0,0,w,h);
 const length=Math.max(90,Math.min(360,w*.7));
 const amp=Math.min(h*.18,22)*(0.8+f.velocity*.26);
 const samples=f.economy?22:42;
 const layers=f.economy?2:3;
 for(let j=0;j<layers;j++){
  // Curves drift across the whole glass panel. Moving vertically changes their
  // centre; travelling horizontally bends the crest through a smooth envelope.
  const base=h*(.22+j*.29)+(py-h*.5)*.27+Math.sin(phase+j*1.6)*h*.045;
  const bend=(xx:number)=>{const d=(xx-px)/length;
   return base+amp*(.62*Math.sin(d*3.8-phase+j*1.8)+.30*Math.cos(d*2.1+phase*.65+j))*(.55+.45*Math.exp(-d*d))};
  const thickness=Math.max(7,Math.min(44,h*.17))*(1+j*.13);
  const g=c.createLinearGradient(0,Math.max(0,base-thickness-amp),0,Math.min(h,base+thickness+amp));
  g.addColorStop(0,rgba(ink,0));g.addColorStop(.36,rgba(j===1?teal:ink,a*(dark?.16:.13)));
  g.addColorStop(.54,rgba(light,a*f.reflection*(dark?.20:.37)));g.addColorStop(.78,rgba(ink,a*.075));g.addColorStop(1,rgba(ink,0));
  c.beginPath();c.moveTo(0,bend(0)-thickness);
  for(let i=1;i<=samples;i++){const xx=i*w/samples;c.lineTo(xx,bend(xx)-thickness)}
  for(let i=samples;i>=0;i--){const xx=i*w/samples;c.lineTo(xx,bend(xx)+thickness)}
  c.closePath();c.fillStyle=g;c.fill();
 }
}
