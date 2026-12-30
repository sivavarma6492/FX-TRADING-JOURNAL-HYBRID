const fs=require("fs"),assert=require("assert"),vm=require("vm"),path=require("path");
const root=path.resolve(__dirname,"..");
const {transformSync}=require(path.join(root,"desktop/frontend/node_modules/esbuild"));
const source=fs.readFileSync(path.join(root,"desktop/frontend/src/features/calculator/arithmetic.ts"),"utf8");
const mod={exports:{}};
vm.runInNewContext(transformSync(source,{loader:"ts",format:"cjs"}).code,{module:mod,exports:mod.exports});
const {calculate}=mod.exports;
for(const [e,v] of [["5000×1%",50],["(10+2)*3",36],["-2.5+4",1.5],["1/8",.125],["1e3*2",2000],["0.1+0.2",.3]])assert.equal(calculate(e),v,e);
for(const e of ["1/0","alert(1)","2(3)","1+","((1)","9e999"])assert.throws(()=>calculate(e),undefined,e);
console.log("PASS arithmetic, precedence, percentage, validation, no evaluation of input.");
const js=fs.readFileSync(path.join(root,"windows/app/backend/chart_assets/terminal-chart.js"),"utf8");
function getWidget(query){let config;
 const status={hidden:false,querySelector(){return{}}},container={appendChild(script){config=JSON.parse(script.textContent)},querySelector(){return null}};
 const document={documentElement:{classList:{toggle(){}}},getElementById(id){return id==="loading"?status:container},createElement(){return{addEventListener(){}}}};
 vm.runInNewContext(js,{window:{parent:{postMessage(){}}},document,location:{search:query},URLSearchParams,setTimeout(){},MutationObserver:class{observe(){}disconnect(){}}});
 return config
}
assert.equal(getWidget("?symbol=NSE%3ANIFTY&interval=60").symbol,"NSE:NIFTY");
assert.equal(getWidget("?symbol=BAD").symbol,"OANDA:XAUUSD");
assert.equal(getWidget("?symbol=OANDA%3AXAUUSD&interval=60").interval,"60");
assert.equal(getWidget("?symbol=NSE%3ANIFTY").support_host,"https://www.tradingview.com");
for(const tree of ["desktop/frontend/src","android/paired-frontend/src"]){
 const app=fs.readFileSync(path.join(root,tree,"App.tsx"),"utf8"),nav=fs.readFileSync(path.join(root,tree,"lib/nav.ts"),"utf8"),chart=fs.readFileSync(path.join(root,tree,"features/terminal/TradingTerminal.tsx"),"utf8");
 assert(app.indexOf("<PersistentChart remote={remote}/>")<app.indexOf("<Routes>"));
 assert(app.includes('path={item.path} element={null}')&&app.includes('data-persistent-chart="true"'));
 assert(app.includes('if(!active&&!visited)return null'));
 assert(chart.includes('key={src}')&&chart.includes('if(!compact)return;const observer=')&&chart.includes('https://www.tradingview.com/chart/?symbol='));
 assert(!nav.includes('path: "/tradelocker"'));assert(nav.includes('path:"/habits"')&&nav.includes('path:"/calculator"'));
}
console.log("PASS widget config, correct qualified symbol, stable chart mounting structure and navigation on both frontends. This is not a browser test.");
