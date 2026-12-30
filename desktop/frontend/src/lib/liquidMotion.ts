import {paintCalmWater} from "./calmWater";
import {createElasticPanel,deformElasticPanel,restoreElasticPanel,paintFluidSurface,type ElasticPanel} from "./fluidPanel";
/**
 * One non-interactive, bounded canvas for the whole journal.
 * Theme-adaptive caustics and travelling ripples, never data distortion.
 * Draws only following interaction; no API calls or permanent loop.
 */
const SURFACES = [
  ".glass-panel",".glass",".metric-tile",".hud-metric",".hud-stage",
  ".studio-group",".studio-previewcard",".studio-theme",".category-card",
  ".pro-card",".pro-panel",".workspace-card",".ref-panel",".welcome-card",".wallpaper-panel",".side-card",".broker-window",".broker-setup",".app-topbar",
  ".app-sidebar",".app-statusbar",".recharts-wrapper",
  ".native-glass section",".native-glass .card",".native-glass .panel",".native-glass .stat-card",".native-glass article",
  "[data-liquid-surface]"
].join(",");
const CONTROLS = "button:not(:disabled),a[href],[role=button],[role=tab]";
const FORM = "input,textarea,select,[contenteditable=true],iframe";
const QUIET = "table,[role=grid],.recharts-wrapper,.recharts-surface,canvas,[data-no-liquid],.terminal-chart,.chart-frame";
const BACKGROUND = ".app-main,.app-workspace,.app-shell,.native-glass main,.native-glass #root";
type Ripple={x:number;y:number;start:number;strength:number};
type Color=[number,number,number];
const lerp=(a:number,b:number,t:number)=>a+(b-a)*t;
const rgba=(c:Color,a:number)=>"rgba("+c.join(",")+","+Math.max(0,Math.min(1,a)).toFixed(3)+")";
let installed=false;
export function installLiquidMotion(){
 if(installed||typeof document==="undefined")return;
 installed=true;
 const root=document.documentElement;
 const reduced=window.matchMedia("(prefers-reduced-motion: reduce)");
 let canvas:HTMLCanvasElement|null=null,ctx:CanvasRenderingContext2D|null=null;
 let target:HTMLElement|null=null,box:DOMRect|null=null;
 let frame=0,points:Ripple[]=[],lastPulse=0,lastDraw=0,until=0,entered=0;
 let pending:{el:HTMLElement;x:number;y:number}|null=null,wait=0;
 let style:"fluid"|"waves"|"shimmer"|"ripple"="fluid";
 let elastic:ElasticPanel|null=null,velocity=0,lastMove=0,initialRect:DOMRect|null=null;
 let aimX=0,aimY=0,x=0,y=0,scale=1;
 let accent:Color=[78,113,190],dark=false,intensity=.42,speed=.35,glow=.36,eco=false,background=false;
 const enabled=()=>root.dataset.liquidMotion==="true"&&!reduced.matches&&!document.hidden;
 function ensure(){
  if(canvas&&ctx)return true;
  canvas=document.createElement("canvas");canvas.id="fx-liquid-water";
  canvas.setAttribute("aria-hidden","true");canvas.setAttribute("role","presentation");
  canvas.style.cssText="position:fixed;display:none;pointer-events:none!important;z-index:2147483000;contain:strict;user-select:none;-webkit-user-select:none;background:transparent;box-shadow:none;border:0;margin:0;padding:0;";
  ctx=canvas.getContext("2d",{alpha:true});if(!ctx){canvas=null;return false}
  document.body.appendChild(canvas);return true;
 }
 function cancelPending(){if(wait)window.clearTimeout(wait);wait=0;pending=null;}
 function clearLayer(){
  if(frame)cancelAnimationFrame(frame);frame=0;points=[];restoreElasticPanel(elastic);elastic=null;initialRect=null;target=null;box=null;until=0;velocity=0;
  if(canvas){canvas.style.display="none";ctx?.clearRect(0,0,canvas.width,canvas.height)}
 }
 function hide(){cancelPending();clearLayer();}
 function prefs(){
  const cs=getComputedStyle(root);
  const channels=cs.getPropertyValue("--accent").trim().split(/\s+/).map(Number);
  accent=channels.length===3&&channels.every(n=>Number.isFinite(n)&&n>=0&&n<=255)?channels as Color:[78,113,190];
  dark=root.dataset.theme==="dark";
  style=root.dataset.liquidStyle==="ripple"?"ripple":root.dataset.liquidStyle==="shimmer"?"shimmer":root.dataset.liquidStyle==="waves"?"waves":"fluid";
  intensity=Math.max(0,Math.min(1,Number(root.dataset.liquidIntensity||65)/100));
  speed=Math.max(.15,Math.min(1,Number(root.dataset.liquidSpeed||50)/100));
  glow=Math.max(0,Math.min(1,Number(root.dataset.liquidGlow||48)/100));
  eco=root.dataset.liquidPerformance==="true";
 }
 function focus(el:HTMLElement,px:number,py:number){
  restoreElasticPanel(elastic);elastic=null;initialRect=null;
  const rect=el.getBoundingClientRect();
  if(rect.width<8||rect.height<8||rect.bottom<=0||rect.top>=innerHeight||rect.left>=innerWidth||rect.right<=0)return false;
  if(!ensure()||!canvas||!ctx)return false;
  prefs();if(intensity===0)return false;
  background=el.matches(BACKGROUND)&&!el.matches(SURFACES);
  // Never create a large, unbounded canvas when a scrollable panel extends off screen.
  let left=Math.max(0,rect.left),top=Math.max(0,rect.top),right=Math.min(innerWidth,rect.right),bottom=Math.min(innerHeight,rect.bottom);
  // Honour clipping ancestors (scrolling sidebar, tables, mobile navigation).
  for(let ancestor=el.parentElement;ancestor&&ancestor!==document.body;ancestor=ancestor.parentElement){
   const astyle=getComputedStyle(ancestor);
   if(/auto|scroll|hidden|clip/.test(astyle.overflowX+" "+astyle.overflowY)){
    const r=ancestor.getBoundingClientRect();
    if(/auto|scroll|hidden|clip/.test(astyle.overflowX)){left=Math.max(left,r.left);right=Math.min(right,r.right)}
    if(/auto|scroll|hidden|clip/.test(astyle.overflowY)){top=Math.max(top,r.top);bottom=Math.min(bottom,r.bottom)}
   }
  }
  box=new DOMRect(left,top,right-left,bottom-top);
  if(box.width<8||box.height<8)return false;
  const cap=style==="ripple"?(eco?280_000:650_000):(eco?220_000:460_000);
  scale=Math.min(eco?1:Math.min(1.4,window.devicePixelRatio||1),Math.sqrt(cap/(box.width*box.height)));
  canvas.style.left=box.left+"px";canvas.style.top=box.top+"px";
  canvas.style.width=box.width+"px";canvas.style.height=box.height+"px";
  const css=getComputedStyle(el);
  canvas.style.borderRadius=css.borderRadius;canvas.style.rotate="none";
  canvas.width=Math.max(1,Math.round(box.width*scale));canvas.height=Math.max(1,Math.round(box.height*scale));
  canvas.style.display="block";
  target=el;points=[];x=aimX=px-left;y=aimY=py-top;lastPulse=-Infinity;lastDraw=0;entered=performance.now();lastMove=entered;velocity=0;
  // Only deform a fully visible local surface, never an entire page, scroll
  // container, embedded terminal, SVG/chart or sticky top/bottom bar.
  if(style==="fluid"&&!background&&el.offsetWidth>=28&&el.offsetHeight>=20&&
    !el.matches(".app-topbar,.app-sidebar,.app-statusbar,.mobile-bottom-nav,.broker-window,.recharts-wrapper")&&
    !el.querySelector("iframe")&&
    (root.dataset.liquidQuiet==="false"||!el.querySelector(QUIET))&&
    Math.abs(box.width-rect.width)<2&&Math.abs(box.height-rect.height)<2){
    elastic=createElasticPanel(el);initialRect=rect;
  }
  return true;
 }
 function pulse(t:number,strength:number){
  points.push({x:aimX,y:aimY,start:t,strength});
  if(points.length>(eco?2:4))points.shift();
  lastPulse=t;
 }
 function draw(ts:number){
  frame=0;
  if(!enabled()||!canvas||!ctx||!target||!box||!target.isConnected||ts>until){clearLayer();return}
  const calm=style!=="ripple";
  const minFrame=calm?(style==="fluid"?(eco?1000/30:1000/45):(eco?1000/24:1000/30)):(eco?1000/24:1000/48);
  if(lastDraw&&ts-lastDraw<minFrame-3){frame=requestAnimationFrame(draw);return}
  const elapsed=lastDraw?Math.min(90,ts-lastDraw):33;lastDraw=ts;
  const c=ctx,w=box.width,h=box.height;
  const smoothing=calm?1-Math.exp(-elapsed/(230-speed*95)):.19+speed*.24;
  x=lerp(x,aimX,smoothing);y=lerp(y,aimY,smoothing);
  c.setTransform(scale,0,0,scale,0,0);c.clearRect(0,0,w,h);
  if(style==="fluid"){
   const fade=Math.min(1,(ts-entered)/145)*Math.min(1,Math.max(0,(until-ts)/540));
   velocity*=Math.exp(-elapsed/220);
   if(elastic&&initialRect){
    const d=deformElasticPanel(elastic,{x:x/w,y:y/h,velocity,time:ts-entered,elapsed,strength:intensity,speed,fade,economy:eco});
    // The canvas follows exactly the bounded transform of the panel, without
    // synchronously measuring the DOM on every animation frame.
    if(d){
     const rw=initialRect.width*d.sx,rh=initialRect.height*d.sy;
     canvas.style.left=(initialRect.left+d.dx+(initialRect.width-rw)/2)+"px";
     canvas.style.top=(initialRect.top+d.dy+(initialRect.height-rh)/2)+"px";
     canvas.style.width=rw+"px";canvas.style.height=rh+"px";
     canvas.style.rotate=d.roll.toFixed(3)+"deg";canvas.style.borderRadius=d.radius;
    }
   }
   paintFluidSurface(c,{width:w,height:h,pointerX:x,pointerY:y,time:ts-entered,speed,intensity:intensity*fade,reflection:glow,dark,accent,background,economy:eco,velocity});
   frame=requestAnimationFrame(draw);return;
  }
  if(calm){
   // Slow fade-in and dissipation; no flash or sharp circles.
   const Fade=Math.min(1,(ts-entered)/190)*Math.min(1,Math.max(0,(until-ts)/650));
   paintCalmWater(c,{width:w,height:h,pointerX:x,pointerY:y,time:Math.max(0,ts-entered),speed,intensity:intensity*Math.max(0,Fade),reflection:glow,dark,accent,background,economy:eco,style:style as "waves"|"shimmer"});
   frame=requestAnimationFrame(draw);return;
  }
  const f=Math.min(1,Math.max(0,(until-ts)/330));
  const a=intensity*f*(background?.5:1);
  const white:Color=dark?[222,246,255]:[255,255,255];
  // Saturate the color toward the chosen theme accent. The darker pigment remains
  // visible on ivory/white themes while the specular white is legible on dark ones.
  const pigment:Color=dark?accent:accent.map(n=>Math.round(n*.72)) as Color;
  const radius=Math.max(40,Math.min(205,Math.min(w,h)*.72+34));
  const wave=Math.sin(ts*.0032*(.5+speed));
  if(glow>0&&a>0){
   const g=c.createRadialGradient(x+wave*9,y-6,0,x+wave*9,y-6,radius);
   g.addColorStop(0,rgba(white,a*glow*(dark?.24:.4)));
   g.addColorStop(.34,rgba(pigment,a*glow*(dark?.19:.16)));
   g.addColorStop(.72,rgba(pigment,a*glow*.075));g.addColorStop(1,rgba(pigment,0));
   c.fillStyle=g;c.fillRect(0,0,w,h);
   if(!eco&&!background){
    c.save();c.translate(x,y);c.rotate(wave*.16);
    const rx=Math.min(100,radius*.72),ry=Math.min(42,radius*.36);
    const lens=c.createLinearGradient(-rx,-ry,rx,ry);
    lens.addColorStop(0,rgba(pigment,0));lens.addColorStop(.30,rgba(pigment,a*glow*.19));lens.addColorStop(.53,rgba(white,a*glow*.27));lens.addColorStop(.78,rgba(pigment,a*glow*.09));lens.addColorStop(1,rgba(white,0));
    c.beginPath();c.moveTo(-rx,0);c.bezierCurveTo(-rx*.7,-ry*1.25,rx*.32,-ry*.7,rx,0);
    c.bezierCurveTo(rx*.65,ry*.8,-rx*.35,ry*.9,-rx,0);c.closePath();c.fillStyle=lens;c.fill();c.restore();
   }
  }
  // Multiple travelling, slightly irregular wave fronts resemble fluid caustics.
  // No scene pixels are sampled: text, trading values and chart geometry stay fixed.
  const duration=1400-speed*640;
  points=points.filter(p=>ts-p.start<duration);
  for(const p of points){
   const age=Math.max(0,(ts-p.start)/duration);
   const maxR=Math.max(30,Math.min(270,Math.min(w,h)*1.8+45));
   const r=4+age*maxR;
   const strength=a*p.strength*Math.sin(Math.PI*Math.min(.99,age+.11))*(1-age);
   for(let ring=0;ring<(eco?1:3);ring++){
    const rr=Math.max(3,r-ring*(8+age*18));
    c.beginPath();
    for(let i=0;i<=64;i++){
     const th=i/64*Math.PI*2;
     const distort=1+.035*Math.sin(th*4+age*9+ring)+.024*Math.cos(th*7-ts*.002);
     const xx=p.x+Math.cos(th)*rr*distort,yy=p.y+Math.sin(th)*rr*.82*distort;
     if(i===0)c.moveTo(xx,yy);else c.lineTo(xx,yy);
    }
    c.closePath();c.strokeStyle=rgba(dark?white:pigment,strength*(dark?.56:.48)/(ring+1));
    c.lineWidth=1.9+(1-age)*1.10;c.stroke();
    if(!eco){c.save();c.translate(.7,1);c.strokeStyle=rgba(dark?pigment:white,strength*.38/(ring+1));c.lineWidth=2.2;c.stroke();c.restore()}
   }
  }
  // A moving glass highlight in the active surface, never a permanent animation.
  if(!background&&!eco&&glow>.05&&w>60&&h>35){
   c.beginPath();
   const length=Math.min(w*.78,220),start=x-length*.5;
   c.moveTo(start,y-7);c.bezierCurveTo(start+length*.3,y-15+wave*6,start+length*.7,y+8-wave*7,start+length,y-4);
   const g=c.createLinearGradient(start,0,start+length,0);
   g.addColorStop(0,rgba(white,0));g.addColorStop(.5,rgba(dark?white:pigment,a*glow*.24));g.addColorStop(1,rgba(white,0));
   c.strokeStyle=g;c.lineWidth=1.5;c.stroke();
  }
  frame=requestAnimationFrame(draw);
 }
 function activate(el:HTMLElement,px:number,py:number,tap:boolean){
  if(!enabled()||!el.isConnected)return;
  if(el!==target||!box){if(!focus(el,px,py)){clearLayer();return}}
  const t=performance.now();
  const nextX=px-box!.left,nextY=py-box!.top;
  velocity=Math.max(velocity,Math.min(1,Math.hypot(nextX-aimX,nextY-aimY)/Math.max(10,t-lastMove)/1.3));
  lastMove=t;aimX=nextX;aimY=nextY;
  until=t+(style==="ripple"?(tap?1200:1050):(tap?1500:1650));
  if(style==="ripple"&&(tap||t-lastPulse>(eco?245:155)))pulse(t,tap?1:.83);
  if(!frame)frame=requestAnimationFrame(draw);
 }
 function onPointer(e:PointerEvent,tap:boolean){
  if(!enabled()||(e.pointerType==="touch"&&!tap)){if(!enabled())hide();return}
  const node=e.target instanceof Element?e.target:null;
  if(!node||node.closest(FORM)||e.buttons>0&&!tap||root.dataset.liquidQuiet!=="false"&&node.closest(QUIET)){hide();return}
  const calm=root.dataset.liquidStyle!=="ripple";
  const control=node.closest(CONTROLS);
  const surface=node.closest(SURFACES);
  // On a busy card keep one stable water surface, instead of flashing a new
  // reflection every time the pointer crosses a small inner control.
  const sidebar=control?.closest(".app-sidebar,.app-topbar,.mobile-bottom-nav");
  const near=(calm?(sidebar?control:surface||control):control||surface)||node.closest(BACKGROUND);
  const el=near as HTMLElement|null;
  if(!el||el===canvas){hide();return}
  if(!calm||tap||el===target){cancelPending();activate(el,e.clientX,e.clientY,tap);return}
  if(pending?.el===el){pending.x=e.clientX;pending.y=e.clientY;return}
  cancelPending();
  // Pointer must settle briefly on a surface. Skimming rows no longer flashes
  // the effect; the old wave fades while the new one begins.
  if(target)until=Math.min(until,performance.now()+250);
  pending={el,x:e.clientX,y:e.clientY};
  wait=window.setTimeout(()=>{const next=pending;pending=null;wait=0;
   if(next&&next.el.isConnected){const hit=document.elementFromPoint(next.x,next.y);if(hit&&next.el.contains(hit))activate(next.el,next.x,next.y,false)}
  },root.dataset.liquidStyle==="fluid"?55:95);
 }
 window.addEventListener("pointermove",e=>onPointer(e,false),{passive:true});
 window.addEventListener("pointerdown",e=>{if(e.pointerType==="touch"||e.button===0)onPointer(e,true)},{passive:true});
 window.addEventListener("pointerout",e=>{if(e.pointerType!=="touch"&&!e.relatedTarget)hide()},{passive:true});
 window.addEventListener("pointercancel",hide,{passive:true});
 window.addEventListener("hashchange",hide);
 window.addEventListener("resize",hide);
 window.addEventListener("blur",hide);
 // Capturing scroll avoids a stale overlay on cards that have moved.
 window.addEventListener("scroll",hide,{passive:true,capture:true});
 document.addEventListener("visibilitychange",hide);
 reduced.addEventListener?.("change",hide);
 const observer=new MutationObserver(()=>{hide()});
 observer.observe(root,{attributes:true,attributeFilter:["data-theme","data-skin","data-accent","data-liquid-motion","data-liquid-intensity","data-liquid-speed","data-liquid-glow","data-liquid-performance","data-liquid-style","data-liquid-quiet"]});
 window.addEventListener("pagehide",hide);
}
