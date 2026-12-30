/** Calm edge-water renderer. Every painted pixel is confined to the lower
 * edge of the local surface; no sampling/warping of text, chart or DOM content. */
export type WaterColor=[number,number,number];
type Style="waves"|"shimmer";
type Frame={width:number;height:number;pointerX:number;pointerY:number;time:number;speed:number;intensity:number;reflection:number;dark:boolean;accent:WaterColor;background:boolean;economy:boolean;style:Style};
const clamp=(n:number,a:number,b:number)=>Math.min(b,Math.max(a,n));
const mix=(a:WaterColor,b:WaterColor,t:number):WaterColor=>a.map((n,i)=>Math.round(n+(b[i]-n)*t)) as WaterColor;
const rgba=(c:WaterColor,a:number)=>"rgba("+c.join(",")+","+clamp(a,0,1).toFixed(3)+")";
export function paintCalmWater(c:CanvasRenderingContext2D,f:Frame){
 const {width:w,height:h,dark,accent,background,economy}=f;
 if(w<8||h<8||f.intensity<=0)return;
 // A short, soft band hugs the bottom of the card; smaller controls receive
 // only a slim liquid edge. It never makes an entire card look submerged.
 const depth=clamp(h*(background?.09:h<52?.24:.28),4,background?22:46);
 const time=f.time*(.65+f.speed*.95)*.00092;
 const x=clamp(f.pointerX,0,w);
 const span=Math.max(34,Math.min(w*.84,background?210:310));
 const from=x-span,to=x+span;
 const color=mix(accent,dark?[172,222,252]:[75,114,165],dark?.30:.27);
 const second=mix(color,dark?[132,203,215]:[118,195,193],.37);
 const white:WaterColor=dark?[220,244,255]:[255,255,255];
 const alpha=clamp(f.intensity*(background?.6:1),0,1);
 const radius=Math.max(52,Math.min(w*.62,260));
 // Shimmer option is a softer moving caustic, without distinct waves.
 if(f.style==="shimmer"){
  const xx=x+Math.sin(time)*radius*.17;
  const yy=h-1;
  c.save();c.beginPath();c.rect(0,h-depth,w,depth);c.clip();
  const g=c.createRadialGradient(xx,yy,0,xx,yy,radius);
  g.addColorStop(0,rgba(color,alpha*.24));
  g.addColorStop(.26,rgba(white,alpha*f.reflection*.16));
  g.addColorStop(.6,rgba(color,alpha*.08));g.addColorStop(1,rgba(color,0));
  c.fillStyle=g;c.fillRect(0,h-depth,w,depth);c.restore();return;
 }
 const n=economy?2:3;
 const baseWavelength=Math.max(86,Math.min(260,w*.72));
 const lower=Math.max(0,h-depth);
 const vertical=clamp(f.pointerY/h,0,1);
 c.save();c.beginPath();c.rect(0,lower,w,depth);c.clip();
 for(let band=0;band<n;band++){
  const tint=band===1?second:color;
  const bandDepth=depth*(band===0?.76:band===1?.44:.25);
  const a=alpha*(band===0?.30:band===1?.22:.15);
  const samples=economy?32:48;
  const left=Math.max(0,from),right=Math.min(w,to);
  if(right<=left)continue;
  const waveAt=(xx:number)=>{
   const s=(xx-x)/baseWavelength;
   const envelope=Math.max(0,1-Math.pow(Math.abs((xx-x)/span),1.8));
   const wave=.18*Math.sin(s*Math.PI*2-time*(1+band*.33)+band*1.23)+.06*Math.sin(s*4.2+time*.53-band);
   return clamp(h-bandDepth*envelope*(.70+wave+.10*vertical),lower+1,h-1);
  };
  // The gradient's transparent ends prevent abrupt moving edges. The bands
  // overlap like shallow rolling water and travel slowly in opposite phases.
  const gradient=c.createLinearGradient(from,0,to,0);
  gradient.addColorStop(0,rgba(tint,0));
  gradient.addColorStop(.25,rgba(tint,a*.55));
  gradient.addColorStop(.51,rgba(tint,a));
  gradient.addColorStop(.77,rgba(tint,a*.43));
  gradient.addColorStop(1,rgba(tint,0));
  c.beginPath();c.moveTo(left,h);c.lineTo(left,waveAt(left));
  for(let i=1;i<=samples;i++){const xx=left+(right-left)*i/samples;c.lineTo(xx,waveAt(xx))}
  c.lineTo(right,h);c.closePath();c.fillStyle=gradient;c.fill();
  if(f.reflection>0&&band<2&&!economy){
   const crest=c.createLinearGradient(from,0,to,0);
   const sheen=dark?white:mix(tint,[255,255,255],.4);
   crest.addColorStop(0,rgba(sheen,0));crest.addColorStop(.42,rgba(sheen,alpha*f.reflection*.40));
   crest.addColorStop(.72,rgba(sheen,alpha*f.reflection*.20));crest.addColorStop(1,rgba(sheen,0));
   c.beginPath();c.moveTo(left,waveAt(left));
   for(let i=1;i<=samples;i++){const xx=left+(right-left)*i/samples;c.lineTo(xx,waveAt(xx))}
   c.lineWidth=1.1;c.lineCap="round";c.strokeStyle=crest;c.stroke();
  }
 }
 c.restore();
}
