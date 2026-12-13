"""Builds nifty_open_930_dashboard.html from the saved candles.
Run: python build_dashboard.py      then open the html file in a browser (works offline)."""
import json, os
import nifty_open_930_study as study

OUT = os.path.join(study.HERE, "nifty_open_930_dashboard.html")
NOTES = {}   # optional remarks shown under a day's chart, e.g. {"2026-02-01": "Budget day"}


def mins(t):
    return int(t[:2]) * 60 + int(t[3:5])


def build():
    candles = study.load()
    daily, skipped = study.backtest(candles)
    keep = set(daily.date)
    days = []
    for date, g in candles[candles.date.isin(keep) & (candles.time <= "15:30")].groupby("date"):
        bars, pt, pc = [], 554, 0
        for t, o, h, l, c in zip(g.time, *(g[k].mul(100).round().astype(int) for k in ("open", "high", "low", "close"))):
            m = mins(t)                               # stored as differences, in paise, to keep the file small
            bars += [m - pt, int(o - pc), int(h - max(o, c)), int(min(o, c) - l), int(c - o)]
            pt, pc = m, c
        ex = study.EXIT_AFTER_CAS if date >= study.CAS_START else study.EXIT_BEFORE_CAS
        days.append({"d": date, "x": mins(ex), "b": bars})
    data = {"days": days, "notes": NOTES, "target": study.TARGET, "stop": study.STOP, "cost": study.COST,
            "split": daily.date.iloc[len(daily) // 2]}
    html = PAGE.replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"{OUT}: {len(days)} days, {os.path.getsize(OUT)/1e6:.1f} MB")


PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Nifty 9:30 study</title>
<style>
:root{color-scheme:light;--page:#f9f9f9;--surface:#fff;--ink:#191919;--ink2:#666;--grid:#e7e7e7;--axis:#c2c2c2;
--border:rgba(11,11,11,.12);--with:#257de0;--against:#f47230;--up:#0aac23;--down:#dc3c3d;--neg:#ec4647;--mid:#efefef;--wash:rgba(37,125,224,.09)}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--page:#0b0b0b;--surface:#191919;--ink:#efefef;--ink2:#9c9c9c;--grid:#303030;--axis:#474747;
--border:rgba(255,255,255,.14);--with:#338ced;--against:#e76624;--neg:#eb6263;--mid:#383838;--wash:rgba(51,140,237,.14)}}
*{box-sizing:border-box}
body{margin:0;background:var(--page);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1200px;margin:0 auto;padding:24px 20px 64px}
h1{font-size:26px;line-height:1.25;margin:0 0 4px}h2{font-size:18px;margin:0 0 2px}h3{font-size:15px;margin:0 0 4px}
p{margin:0 0 10px;max-width:75ch}.sub{color:var(--ink2);font-size:14px}
section{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:18px;margin-top:16px;min-width:0}
.bar{position:sticky;top:0;z-index:5;background:var(--page);display:flex;flex-wrap:wrap;gap:10px 14px;align-items:end;padding:12px 0;border-bottom:1px solid var(--border)}
label{font-size:13px;color:var(--ink2);display:flex;flex-direction:column;gap:3px}
label.ck{flex-direction:row;align-items:center;gap:7px;height:34px;color:var(--ink)}
input,select,button{font:inherit;font-size:14px;color:var(--ink);background:var(--surface);border:1px solid var(--axis);border-radius:6px;height:34px;padding:0 9px}
input[type=number]{width:84px}input[type=checkbox]{width:17px;height:17px;padding:0}button{cursor:pointer}button:hover{border-color:var(--ink2)}
:focus-visible{outline:2px solid var(--with);outline-offset:2px}
.row{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:end;margin:10px 0}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:16px;margin-top:12px}
.tiles b{display:block;font-size:26px;font-weight:600;line-height:1.25}.tiles span{font-size:13px;color:var(--ink2);display:block}
.two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}
th,td{padding:6px 9px;text-align:right;border-bottom:1px solid var(--grid);white-space:nowrap}
th{color:var(--ink2);font-weight:500}th:first-child,td:first-child{text-align:left}
tr.pick{cursor:pointer}tr.pick:hover td{background:var(--wash)}tr.on td{background:var(--wash);font-weight:600}
th button{border:0;background:none;height:auto;padding:0;color:inherit;font-weight:500}
.list{max-height:460px;overflow:auto}.list th{position:sticky;top:0;background:var(--surface)}
table.heat{border-collapse:separate;border-spacing:2px;table-layout:fixed}
.heat td,.heat th,.heat th:first-child,.heat td:first-child{text-align:center;padding:0;border:0}
.heat th{font-size:12px;padding:3px 0}
.heat td button{width:100%;border:0;border-radius:4px;height:32px;padding:0;font-size:12px;font-variant-numeric:tabular-nums}
.heat td button[aria-pressed=true]{outline:2px solid var(--ink);font-weight:700}
.leg{display:flex;flex-wrap:wrap;gap:4px 18px;font-size:13px;margin:6px 0}.leg i{display:inline-block;width:18px;height:0;border-top:3px solid;vertical-align:middle;margin-right:7px}
svg{display:block;width:100%;overflow:visible}svg text{fill:var(--ink2);font-size:12px;font-variant-numeric:tabular-nums}svg text.k{fill:var(--ink)}
details{margin-top:10px;font-size:14px}summary{cursor:pointer;color:var(--ink2)}
#tip{position:fixed;pointer-events:none;z-index:9;background:var(--surface);border:1px solid var(--axis);border-radius:6px;padding:7px 10px;font-size:13px;display:none;max-width:280px;box-shadow:0 3px 12px rgba(0,0,0,.16)}
#tip b{font-weight:600;margin-right:6px}#tip i{display:inline-block;width:14px;border-top:3px solid;vertical-align:middle;margin-right:6px}
@media (max-width:800px){.two,.three{grid-template-columns:minmax(0,1fr)}.bar{position:static}main{padding:16px 12px 48px}section{padding:14px}}
</style></head><body><main>
<h1>Nifty after 9:30: trade with the opening, or against it?</h1>
<p class="sub" id="scope"></p>
<div class="bar">
<label>Rule<select id="rule"></select></label>
<label>Target (points)<input type="number" id="target" min="5" max="1000" step="5"></label>
<label>Stop loss (points)<input type="number" id="stop" min="5" max="1000" step="5"></label>
<label>Cost per trade<input type="number" id="cost" min="0" max="100" step="1"></label>
<label>Minimum opening move<input type="number" id="minmove" min="0" max="500" step="1"></label>
<label class="ck"><input type="checkbox" id="net"> Subtract cost</label>
<button id="reset">Reset</button></div>

<section><h2 id="verdict" aria-live="polite"></h2><p class="sub" id="verdict2"></p><div class="tiles" id="tiles"></div></section>

<section><h2>Profit over the year</h2><p class="sub">Running total in points, one unit of Nifty per trade.</p>
<h3>All openings</h3><div id="eqAll"></div>
<div class="two" style="margin-top:18px"><div><h3>Positive openings only</h3><div id="eqPos"></div></div><div><h3>Negative openings only</h3><div id="eqNeg"></div></div></div>
<details><summary>Show as table (month-end totals)</summary><div class="scroll" id="eqTable"></div></details></section>

<section><h2>All rules compared</h2><p class="sub">Click a rule to use it across the page.</p><div class="scroll" id="rules"></div></section>

<section id="daySec"><h2>Day chart</h2>
<div class="row"><label>Date<select id="day"></select></label>
<label>Trade shown<select id="dside"><option value="with">With the opening</option><option value="against">Against the opening</option><option value="long">Long</option><option value="short">Short</option></select></label>
<label>Step through<select id="dfilter"><option value="">All days</option><option value="win">Profitable trades</option><option value="loss">Losing trades</option><option value="TARGET">Target hit</option><option value="STOP">Stop hit</option><option value="TIME">Time exits</option></select></label>
<button id="prev">Previous</button><button id="next">Next</button>
<label>Candle size<select id="csize"><option value="1">1 minute</option><option value="3" selected>3 minutes</option><option value="5">5 minutes</option></select></label></div>
<p id="dayText" aria-live="polite"></p><div id="dayChart"></div><p class="sub" id="dayNote" style="margin-top:8px"></p></section>

<section><h2>Other target and stop sizes</h2>
<p class="sub">Average points per trade for the chosen rule. Blue is profit, red is loss. Click a cell to use it. With this many combinations, the best cell is often just luck: trust a setting only if it and its neighbours are positive in both halves.</p>
<p id="gridText"></p><div class="three" id="grids"></div></section>

<div class="two"><section><h2>By month</h2><p class="sub">Total points for the chosen rule.</p><div id="months"></div><details><summary>Show as table</summary><div class="scroll" id="monthsT"></div></details></section>
<section><h2>By weekday</h2><p class="sub">Total points for the chosen rule.</p><div id="wdays"></div><details><summary>Show as table</summary><div class="scroll" id="wdaysT"></div></details></section></div>

<section><h2>Does a bigger opening move help?</h2><p class="sub">One dot per trade. Click a dot to open that day. Most dots sit on two lines because trades usually end at the target or the stop.</p>
<div id="scatter"></div><h3 style="margin-top:16px">Grouped by size of opening move</h3><div class="scroll" id="buckets"></div></section>

<section><h2>Every trade</h2><p class="sub">For the chosen rule. Click a row to open that day's chart, or a heading to sort.</p>
<div class="row"><label>Result<select id="lfilter"><option value="">All</option><option value="TARGET">Target hit</option><option value="STOP">Stop hit</option><option value="TIME">Time exit</option></select></label><span class="sub" id="lcount"></span></div>
<div class="list" id="list"></div></section>

<section><h2>How trades are counted</h2>
<p>Entry is the 9:30 opening price. A day is positive or negative by its 9:30 price against that day's open, not the previous close. If neither target nor stop is hit, the trade exits at 15:15, or at 15:00 from 3 August 2026, when the closing auction began. If one candle touches both, it counts as a stop.</p>
<p class="sub">Nifty spot index, 1-minute candles from Upstox. Futures differ slightly, and option profits will not move point for point. One year is a small sample, and past results do not guarantee future ones.</p></section>
</main><div id="tip"></div>
<script>
"use strict";
const DATA=/*DATA*/null;
const $=i=>document.getElementById(i),WD=["Sun","Mon","Tue","Wed","Thu","Fri","Sat"],MN=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const RES={TARGET:"Target hit",STOP:"Stop hit",TIME:"Time exit"};
const days=DATA.days.map((r,i)=>{
  const n=r.b.length/5,D={i,date:r.d,x:r.x,n};
  for(const k of "tohlc")D[k]=new Int32Array(n);
  let t=554,c=0;
  for(let j=0;j<n;j++){const b=r.b,q=j*5;t+=b[q];const o=c+b[q+1];c=o+b[q+4];D.t[j]=t;D.o[j]=o;D.c[j]=c;D.h[j]=Math.max(o,c)+b[q+2];D.l[j]=Math.min(o,c)-b[q+3];}
  D.e=D.t.indexOf(570);D.entry=D.o[D.e];D.open=D.o[0];D.move=D.c[D.t.indexOf(569)]-D.open;D.sig=Math.sign(D.move);
  const u=new Date(r.d+"T00:00:00Z");D.wd=u.getUTCDay();
  D.label=WD[D.wd]+" "+u.getUTCDate()+" "+MN[u.getUTCMonth()]+" "+u.getUTCFullYear();
  D.ym=MN[u.getUTCMonth()]+" "+String(u.getUTCFullYear()).slice(2);
  return D;});
const RULES=[["with","Follow the opening",s=>s],["against","Go against the opening",s=>-s],["pl","Positive opening: long",s=>s>0?1:0],["ps","Positive opening: short",s=>s>0?-1:0],["ns","Negative opening: short",s=>s<0?-1:0],["nl","Negative opening: long",s=>s<0?1:0]].map(([id,label,side])=>({id,label,side}));
const DEF={rule:"with",target:DATA.target,stop:DATA.stop,cost:DATA.cost,minmove:0,net:true};
let S={...DEF},cur=days.length-1,sort={k:"date",d:-1};
const hm=m=>String(m/60|0).padStart(2,"0")+":"+String(m%60).padStart(2,"0");
const num=(v,d=0)=>{const a=Math.abs(v).toLocaleString("en-US",{minimumFractionDigits:d,maximumFractionDigits:d});return(v<0&&/[1-9]/.test(a)?"−":"")+a;};
const sg=(v,d=0)=>{const s=num(v,d);return v>0&&/[1-9]/.test(s)?"+"+s:s;};
const px=p=>num(p/100,2);

/* Same rules as trade() in the study: stop is checked first, time exit at the exit candle's open. Prices in paise. */
function sim(D,side,T,ST){
  T=Math.round(T*100);ST=Math.round(ST*100);const E=D.entry;
  for(let j=D.e;j<D.n;j++){
    if(D.t[j]>=D.x)return{r:"TIME",t:D.t[j],p:side*(D.o[j]-E)/100};
    const best=side>0?D.h[j]-E:E-D.l[j],worst=side>0?D.l[j]-E:E-D.h[j];
    if(worst<=-ST)return{r:"STOP",t:D.t[j],p:-ST/100};
    if(best>=T)return{r:"TARGET",t:D.t[j],p:T/100};
  }
}
const rule=id=>RULES.find(r=>r.id===id),fee=()=>S.net?S.cost:0;
function run(id,T=S.target,ST=S.stop){
  const R=rule(id),out=[];
  for(const D of days){const side=R.side(D.sig);if(!side||Math.abs(D.move)<S.minmove*100)continue;const q=sim(D,side,T,ST);out.push({D,side,r:q.r,t:q.t,net:q.p-fee()});}
  return out;
}
function stats(a){
  const n=a.length;if(!n)return null;
  let w=0,sw=0,sl=0,cum=0,top=0,dd=0;const c={TARGET:0,STOP:0,TIME:0};
  for(const x of a){c[x.r]++;if(x.net>0){w++;sw+=x.net;}else sl+=x.net;cum+=x.net;top=Math.max(top,cum);dd=Math.max(dd,top-cum);}
  const p=w/n,z=1.96,q=1+z*z/n,m=(p+z*z/2/n)/q,h=z*Math.sqrt(p*(1-p)/n+z*z/4/n/n)/q,aw=w?sw/w:0,al=n-w?sl/(n-w):0;
  return{n,w,p,lo:m-h,hi:m+h,aw,al,avg:cum/n,total:cum,dd,c,be:w&&n-w?-al/(aw-al):null};
}

/* ---- drawing helpers ---- */
function el(t,a,p,txt){const e=document.createElementNS("http://www.w3.org/2000/svg",t);for(const k in a)e.setAttribute(k,a[k]);if(txt!=null)e.textContent=txt;if(p)p.appendChild(e);return e;}
function h(t,p,txt,a){const e=document.createElement(t);if(txt!=null)e.textContent=txt;for(const k in a||{})e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e;}
function svg(box,H,label){box.textContent="";const W=Math.max(260,box.clientWidth);return[el("svg",{viewBox:`0 0 ${W} ${H}`,height:H,role:"img","aria-label":label},box),W];}
function ticks(a,b,n){const s=(b-a)/n||1,m=10**Math.floor(Math.log10(s)),st=[1,2,2.5,5,10].map(v=>v*m).find(v=>v>=s*.999),o=[];for(let v=Math.ceil(a/st)*st;v<=b+1e-9;v+=st)o.push(+v.toFixed(6)||0);return o;}
const tip=$("tip");
function showTip(x,y,title,rows){
  tip.textContent="";h("div",tip,title).style.color="var(--ink2)";
  for(const[v,l,c]of rows){const r=h("div",tip);if(c)h("i",r).style.borderColor=c;h("b",r,v);h("span",r,l);}
  tip.style.display="block";const b=tip.getBoundingClientRect();
  tip.style.left=Math.max(6,Math.min(x+14,innerWidth-b.width-8))+"px";
  tip.style.top=(y+14+b.height>innerHeight?y-b.height-12:y+14)+"px";
}
const hideTip=()=>{tip.style.display="none";};
function table(box,head,rows){
  box.textContent="";const t=h("table",box),tr=h("tr",h("thead",t));head.forEach(x=>h("th",tr,x,{scope:"col"}));
  const b=h("tbody",t);rows.forEach(r=>{const q=h("tr",b);r.forEach(c=>h("td",q,c));});return b;
}
function yAxis(g,Y,vals,x1,x2){for(const v of vals){el("line",{x1,x2,y1:Y(v),y2:Y(v),stroke:v===0?"var(--axis)":"var(--grid)"},g);el("text",{x:x1-7,y:Y(v)+4,"text-anchor":"end"},g,num(v));}}

/* ---- charts ---- */
function equity(box,a,b,la,lb,H){
  const ser=[[a,"var(--with)",la],[b,"var(--against)",lb]].map(([tr,col,lab])=>{const by=new Map(tr.map(x=>[x.D.i,x.net]));let c=0;return{col,lab,st:stats(tr),y:days.map(D=>c+=by.get(D.i)||0)};});
  box.textContent="";const lg=h("div",box,null,{class:"leg"});
  for(const s of ser){const q=h("span",lg);h("i",q).style.borderColor=s.col;q.append(`${s.lab}: ${s.st?sg(s.st.total):"no trades"} `);if(s.st)h("span",q,`(worst losing stretch ${num(s.st.dd)})`,{class:"sub"});}
  const[g,W]=svg(h("div",box),H,ser.map(s=>`${s.lab} ends at ${s.st?num(s.st.total):0} points`).join("; ")+". Use arrow keys to read values.");
  const L=52,R=10,T=10,B=24,all=ser.flatMap(s=>s.y).concat(0);let lo=Math.min(...all),hi=Math.max(...all);const pad=(hi-lo||100)*.06;lo-=pad;hi+=pad;
  const X=i=>L+i*(W-L-R)/(days.length-1),Y=v=>T+(hi-v)*(H-T-B)/(hi-lo);
  yAxis(g,Y,ticks(lo,hi,5),L,W-R);
  let last=-99;days.forEach((D,i)=>{if(i&&D.ym!==days[i-1].ym&&X(i)-last>54&&X(i)<W-40){last=X(i);el("text",{x:X(i),y:H-5},g,D.ym);}});
  for(const s of ser)el("path",{d:"M"+s.y.map((v,i)=>X(i).toFixed(1)+" "+Y(v).toFixed(1)).join("L"),fill:"none",stroke:s.col,"stroke-width":2,"stroke-linejoin":"round","stroke-linecap":"round"},g);
  const cr=el("g",{visibility:"hidden"},g),ln=el("line",{y1:T,y2:H-B,stroke:"var(--ink2)"},cr),dots=ser.map(s=>el("circle",{r:4,fill:s.col,stroke:"var(--surface)","stroke-width":2},cr));let at=days.length-1;
  const show=(i,x,y)=>{
    at=Math.max(0,Math.min(days.length-1,i));cr.setAttribute("visibility","visible");ln.setAttribute("x1",X(at));ln.setAttribute("x2",X(at));
    ser.forEach((s,k)=>{dots[k].setAttribute("cx",X(at));dots[k].setAttribute("cy",Y(s.y[at]));});
    const b=g.getBoundingClientRect();showTip(x??b.left+X(at),y??b.top+20,days[at].label,ser.map(s=>[sg(s.y[at]),s.lab,s.col]));};
  const off=()=>{cr.setAttribute("visibility","hidden");hideTip();};
  g.addEventListener("pointermove",e=>{const b=g.getBoundingClientRect();show(Math.round((e.clientX-b.left-L)*(days.length-1)/(W-L-R)),e.clientX,e.clientY);});
  g.addEventListener("pointerleave",off);g.setAttribute("tabindex",0);g.addEventListener("blur",off);
  g.addEventListener("keydown",e=>{const d={ArrowLeft:-1,ArrowRight:1}[e.key];if(d){e.preventDefault();show(at+d);}});
}
function columns(box,tbox,groups,name){
  const H=230,[g,W]=svg(box,H,`Total points by ${name}; values are in the table below`),L=48,R=6,T=14,B=26,v=groups.map(x=>x.s?x.s.total:0);
  let lo=Math.min(0,...v),hi=Math.max(0,...v);const pad=(hi-lo||100)*.06;if(lo<0)lo-=pad;if(hi>0||lo===0)hi+=pad;
  const Y=q=>T+(hi-q)*(H-T-B)/(hi-lo),bw=(W-L-R)/groups.length,w=Math.min(24,bw-4),every=Math.ceil(46/bw);
  yAxis(g,Y,ticks(lo,hi,4),L,W-R);
  groups.forEach((x,i)=>{
    const cx=L+bw*(i+.5),y=Y(v[i]),z=Y(0),r=Math.min(4,Math.abs(y-z)),s=y<z?1:-1;
    const p=el("path",{d:`M${cx-w/2} ${z}V${y+s*r}Q${cx-w/2} ${y} ${cx-w/2+r} ${y}H${cx+w/2-r}Q${cx+w/2} ${y} ${cx+w/2} ${y+s*r}V${z}Z`,fill:"var(--with)"},g);
    if(i%every===0)el("text",{x:cx,y:H-6,"text-anchor":"middle"},g,x.k);
    const hit=el("rect",{x:cx-bw/2,y:T,width:bw,height:H-T-B,fill:"transparent",tabindex:0,"aria-label":`${x.k}: ${num(v[i])} points`},g);
    const on=(a,b)=>{p.setAttribute("opacity",.75);showTip(a,b,x.k,x.s?[[sg(x.s.total),"points"],[x.s.n,"trades"],[Math.round(x.s.p*100)+"%","profitable"]]:[["0","trades"]]);},off=()=>{p.removeAttribute("opacity");hideTip();};
    hit.addEventListener("pointermove",e=>on(e.clientX,e.clientY));hit.addEventListener("pointerleave",off);
    hit.addEventListener("focus",()=>{const b=hit.getBoundingClientRect();on(b.left+bw/2,b.top+10);});hit.addEventListener("blur",off);
  });
  table(tbox,[name[0].toUpperCase()+name.slice(1),"Trades","Profitable","Average","Total"],groups.filter(x=>x.s).map(x=>[x.k,x.s.n,Math.round(x.s.p*100)+"%",sg(x.s.avg,1),sg(x.s.total)]));
}
function group(tr,keyf,order){const m=new Map(order.map(k=>[k,[]]));for(const x of tr)m.get(keyf(x)).push(x);return order.map(k=>({k,s:stats(m.get(k))}));}
function scatter(box,tr){
  const H=290,[g,W]=svg(box,H,"Opening move against trade result; the same data is in the trade list"),L=52,R=12,T=10,B=42;if(!tr.length)return;
  const xs=tr.map(x=>x.D.move/100),ys=tr.map(x=>x.net);
  let x0=Math.min(0,...xs),x1=Math.max(0,...xs),y0=Math.min(0,...ys),y1=Math.max(0,...ys);const p=(x1-x0||10)*.04,q=(y1-y0||10)*.08;x0-=p;x1+=p;y0-=q;y1+=q;
  const X=v=>L+(v-x0)*(W-L-R)/(x1-x0),Y=v=>T+(y1-v)*(H-T-B)/(y1-y0);
  yAxis(g,Y,ticks(y0,y1,5),L,W-R);
  for(const v of ticks(x0,x1,W<500?4:8))el("text",{x:X(v),y:H-24,"text-anchor":"middle"},g,num(v));
  el("line",{x1:X(0),x2:X(0),y1:T,y2:H-B,stroke:"var(--axis)"},g);
  el("text",{x:(L+W-R)/2,y:H-5,"text-anchor":"middle"},g,W<500?"Opening move (points)":"Move from open to 9:30 (points); height is the trade result");
  const pt=tr.map((x,i)=>[X(xs[i]),Y(ys[i])]);pt.forEach(c=>el("circle",{cx:c[0],cy:c[1],r:4,fill:"var(--with)","fill-opacity":.55},g));
  const ring=el("circle",{r:7,fill:"none",stroke:"var(--ink)","stroke-width":2,visibility:"hidden"},g);
  const near=e=>{const b=g.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;let k=-1,d=900;pt.forEach((c,i)=>{const q=(c[0]-x)**2+(c[1]-y)**2;if(q<d){d=q;k=i;}});return k;};
  const off=()=>{ring.setAttribute("visibility","hidden");g.style.cursor="";hideTip();};
  g.addEventListener("pointermove",e=>{const k=near(e);if(k<0)return off();g.style.cursor="pointer";ring.setAttribute("cx",pt[k][0]);ring.setAttribute("cy",pt[k][1]);ring.setAttribute("visibility","visible");
    showTip(e.clientX,e.clientY,tr[k].D.label,[[sg(ys[k],1),"points, "+(tr[k].side>0?"long":"short")],[sg(xs[k],1),"opening move"]]);});
  g.addEventListener("pointerleave",off);g.addEventListener("click",e=>{const k=near(e);if(k>=0)openDay(tr[k].D.i,tr[k].side);});
}

/* ---- day chart ---- */
const daySide=D=>({with:D.sig,against:-D.sig||0,long:1,short:-1})[$("dside").value];
function drawDay(){
  const D=days[cur],side=daySide(D),k=+$("csize").value;$("day").value=cur;
  const H=400,[g,W]=svg($("dayChart"),H,`Nifty price on ${D.label}`),narrow=W<600,L=58,R=narrow?10:132,T=14,B=24,E=D.entry;
  const bars=[];
  for(let j=0;j<D.n&&D.t[j]<930;j++){const s=555+Math.floor((D.t[j]-555)/k)*k,b=bars[bars.length-1];if(b&&b.s===s){b.h=Math.max(b.h,D.h[j]);b.l=Math.min(b.l,D.l[j]);b.c=D.c[j];}else bars.push({s,o:D.o[j],h:D.h[j],l:D.l[j],c:D.c[j]});}
  const q=side?sim(D,side,S.target,S.stop):null,tg=E+side*S.target*100,st=E-side*S.stop*100;
  let lo=Math.min(...bars.map(b=>b.l)),hi=Math.max(...bars.map(b=>b.h));if(side&&S.target<=300&&S.stop<=300){lo=Math.min(lo,tg,st);hi=Math.max(hi,tg,st);}const pd=(hi-lo)*.04;lo-=pd;hi+=pd;
  const X=m=>L+(m-555)*(W-L-R)/375,Y=v=>T+(hi-v)*(H-T-B)/(hi-lo),cw=(W-L-R)/375*k;
  el("rect",{x:X(555),y:T,width:X(570)-X(555),height:H-T-B,fill:"var(--wash)"},g);
  yAxis(g,v=>Y(v*100),ticks(lo/100,hi/100,6),L,W-R);
  for(let m=570;m<=900;m+=narrow?120:30)el("text",{x:X(m),y:H-5,"text-anchor":"middle"},g,hm(m));
  const refs=[["Open",D.open]];if(side)refs.push(["Entry",E],["Target",tg],["Stop",st]);
  const lab=refs.filter(r=>r[1]>=lo&&r[1]<=hi).map(r=>({n:r[0],v:r[1],y:Y(r[1])})).sort((a,b)=>a.y-b.y);let py=-99;
  for(const r of lab){
    el("line",{x1:r.n==="Open"?L:X(570),x2:W-R,y1:r.y,y2:r.y,stroke:"var(--ink2)","stroke-width":1.5,"stroke-dasharray":"6 4"},g);
    if(!narrow){const ty=Math.max(r.y+4,py+15);py=ty;if(ty-r.y>6)el("line",{x1:W-R,y1:r.y,x2:W-R+8,y2:ty-4,stroke:"var(--axis)"},g);el("text",{x:W-R+10,y:ty,class:"k"},g,`${r.n} ${px(r.v)}`);}
  }
  for(const b of bars){
    const x=X(b.s)+cw/2,up=b.c>=b.o,col=up?"var(--up)":"var(--down)",w=Math.max(1,cw*.66),y1=Y(Math.max(b.o,b.c)),y2=Y(Math.min(b.o,b.c));
    el("line",{x1:x,x2:x,y1:Y(b.h),y2:Y(b.l),stroke:col},g);el("rect",{x:x-w/2,y:y1,width:w,height:Math.max(1,y2-y1),fill:up&&w>3?"var(--surface)":col,stroke:col},g);
  }
  if(q){for(const[m,v]of[[570,E],[q.t,E+side*q.p*100]])el("circle",{cx:X(m+.5),cy:Y(v),r:6,fill:"var(--with)",stroke:"var(--surface)","stroke-width":2},g);}
  const ln=el("line",{y1:T,y2:H-B,stroke:"var(--ink2)",visibility:"hidden"},g),off=()=>{ln.setAttribute("visibility","hidden");hideTip();};
  g.addEventListener("pointermove",e=>{const b=g.getBoundingClientRect(),m=555+(e.clientX-b.left-L)*375/(W-L-R),c=bars.find(z=>m>=z.s&&m<z.s+k);if(!c)return off();const x=X(c.s)+cw/2;ln.setAttribute("x1",x);ln.setAttribute("x2",x);ln.setAttribute("visibility","visible");
    showTip(e.clientX,e.clientY,hm(c.s),[[px(c.o),"open"],[px(c.h),"high"],[px(c.l),"low"],[px(c.c),"close"]]);});
  g.addEventListener("pointerleave",off);
  const mv=`Nifty opened at ${px(D.open)} and was ${sg(D.move/100,1)} points from the open at 9:30.`;
  $("dayText").textContent=q?`${mv} A ${side>0?"long":"short"} from ${px(E)} ended at ${hm(q.t)}: ${RES[q.r].toLowerCase()}, ${sg(q.p-fee(),1)} points ${S.net?"after":"before"} cost.`:`${mv} The opening was flat, so there is no trade with or against it.`;
  const notes=["The shaded strip is 9:15 to 9:30. Dots mark entry and exit. Hollow candles rose, filled candles fell."];
  if(narrow&&side)notes.push(`Target ${px(tg)}, stop ${px(st)}.`);
  if(Math.abs(D.move)<S.minmove*100)notes.push("This day is below your minimum opening move, so it is not counted in the results.");
  if(DATA.notes[D.date])notes.push(DATA.notes[D.date]);
  $("dayNote").textContent=notes.join(" ");
}
function step(d){
  const f=$("dfilter").value;
  for(let i=cur+d;i>=0&&i<days.length;i+=d){
    const s=daySide(days[i]);if(!f){cur=i;return drawDay();}if(!s)continue;
    const q=sim(days[i],s,S.target,S.stop),n=q.p-fee();if(f===q.r||(f==="win"&&n>0)||(f==="loss"&&n<=0)){cur=i;return drawDay();}
  }
  $("dayNote").textContent=`No ${d<0?"earlier":"later"} day matches this choice.`;
}
function openDay(i,side){
  cur=i;const s=days[i].sig;$("dside").value=side===s?"with":side===-s?"against":side>0?"long":"short";drawDay();
  scrollTo({top:scrollY+$("daySec").getBoundingClientRect().top-90,behavior:matchMedia("(prefers-reduced-motion:reduce)").matches?"auto":"smooth"});
}

/* ---- target/stop grid ---- */
const GT=[50,75,100,125,150,200,250],GS=[25,50,75,100,125,150];
function grids(){
  const box=$("grids"),parts=[["Full year",()=>true],["First half",x=>x.D.date<DATA.split],["Second half",x=>x.D.date>=DATA.split]],cell={};let mx=1;
  for(const a of GS)for(const t of GT){const tr=run(S.rule,t,a);cell[a+"_"+t]=parts.map(p=>{const s=stats(tr.filter(p[1]));if(s)mx=Math.max(mx,Math.abs(s.avg));return s;});}
  const both=Object.values(cell).filter(c=>c[1]&&c[2]&&c[1].avg>0&&c[2].avg>0).length;
  $("gridText").textContent=`${both} of ${GT.length*GS.length} combinations were profitable in both halves ${S.net?"after":"before"} cost.`;
  box.textContent="";
  parts.forEach((p,k)=>{
    const d=h("div",box);h("h3",d,p[0]);h("div",d,"Target across, stop down",{class:"sub"});
    const t=h("table",d,null,{class:"heat"}),r=h("tr",h("thead",t));h("th",r,"");GT.forEach(x=>h("th",r,x,{scope:"col"}));const b=h("tbody",t);
    for(const a of GS){const q=h("tr",b);h("th",q,a,{scope:"row"});for(const x of GT){
      const s=cell[a+"_"+x][k],c=h("button",h("td",q),s?sg(s.avg,1):"",{"aria-pressed":a===S.stop&&x===S.target,"aria-label":`Target ${x}, stop ${a}: ${s?num(s.avg,1):"no trades"}`});
      c.onclick=()=>{S.target=x;S.stop=a;sync();render();};if(!s)continue;
      c.style.background=`color-mix(in srgb, var(${s.avg<0?"--neg":"--with"}) ${Math.round(58*Math.abs(s.avg)/mx)}%, var(--mid))`;
      c.onpointermove=e=>showTip(e.clientX,e.clientY,`${p[0]}: target ${x}, stop ${a}`,[[sg(s.avg,1),"points per trade"],[sg(s.total),"total"],[Math.round(s.p*100)+"%","profitable"],[s.n,"trades"]]);c.onpointerleave=hideTip;
    }}
  });
}

/* ---- trade list ---- */
const COL=[["Date",x=>x.D.label,x=>x.D.date,"date"],["Open",x=>px(x.D.open),x=>x.D.open,"open"],["Opening move",x=>sg(x.D.move/100,1),x=>x.D.move,"move"],["Trade",x=>x.side>0?"Long":"Short",x=>x.side,"side"],["Entry",x=>px(x.D.entry),x=>x.D.entry,"entry"],["Exit time",x=>hm(x.t),x=>x.t,"exit"],["Result",x=>RES[x.r],x=>x.r,"res"],["Points",x=>sg(x.net,1),x=>x.net,"pts"]];
function list(tr){
  const f=$("lfilter").value,c=COL.find(z=>z[3]===sort.k),a=tr.filter(x=>!f||x.r===f).sort((p,q)=>{const u=c[2](p),v=c[2](q);return(u<v?-1:u>v?1:0)*sort.d||p.D.i-q.D.i;});
  $("lcount").textContent=`${a.length} trades, points ${S.net?"after":"before"} cost`;
  const box=$("list");box.textContent="";const t=h("table",box),r=h("tr",h("thead",t));
  COL.forEach(z=>{const on=z[3]===sort.k,th=h("th",r,null,{scope:"col","aria-sort":on?(sort.d>0?"ascending":"descending"):"none"});h("button",th,z[0]+(on?(sort.d>0?" ↑":" ↓"):"")).onclick=()=>{sort={k:z[3],d:on?-sort.d:1};list(tr);};});
  const b=h("tbody",t);
  for(const x of a){const q=h("tr",b,null,{class:"pick",tabindex:0});COL.forEach(z=>h("td",q,z[1](x)));q.onclick=()=>openDay(x.D.i,x.side);q.onkeydown=e=>{if(e.key==="Enter")q.onclick();};}
}

/* ---- page ---- */
function render(){
  hideTip();
  const R=Object.fromEntries(RULES.map(r=>[r.id,run(r.id)])),tr=R[S.rule],s=stats(tr),w=S.net?"after cost":"before cost",pc=v=>(v*100).toFixed(1)+"%";
  const tl=$("tiles");tl.textContent="";const tile=(l,v,n)=>{const d=h("div",tl);h("span",d,l);h("b",d,v);h("span",d,n);};
  if(!s){$("verdict").textContent="No trades match these settings";$("verdict2").textContent="Lower the minimum opening move.";}
  else{
    const half=[0,1].map(k=>stats(tr.filter(x=>(x.D.date>=DATA.split)===!!k)));
    $("verdict").textContent=`${rule(S.rule).label}: ${Math.abs(s.total)<.5?"broke even":(s.total>0?"made ":"lost ")+num(Math.abs(s.total))+" points"} ${w}`;
    $("verdict2").textContent=`First half ${half[0]?sg(half[0].total):"no trades"}, second half ${half[1]?sg(half[1].total):"no trades"}. Target ${S.target}, stop ${S.stop}${S.minmove?`, opening moves of ${S.minmove} points or more`:""}.${s.n<100?` Only ${s.n} ${s.n===1?"trade":"trades"}, so treat this with caution.`:""}`;
    tile("Chance of profit",pc(s.p),`likely range ${Math.round(s.lo*100)} to ${Math.round(s.hi*100)}%`);
    tile("Needed to break even",s.be==null?"n/a":pc(s.be),"at these average wins and losses");
    tile("Average win",sg(s.aw,1),`${s.w} trades`);tile("Average loss",sg(s.al,1),`${s.n-s.w} trades`);
    tile("Average per trade",sg(s.avg,1),`${s.n} trades`);tile("Worst losing stretch",num(s.dd),"points, peak to low");
  }
  equity($("eqAll"),R.with,R.against,"With the opening","Against the opening",300);
  equity($("eqPos"),R.pl,R.ps,"Long (with)","Short (against)",230);
  equity($("eqNeg"),R.ns,R.nl,"Short (with)","Long (against)",230);
  const yms=[...new Set(days.map(D=>D.ym))],cum=RULES.map(()=>0);
  table($("eqTable"),["Month end",...RULES.map(r=>r.label)],yms.map(m=>[m,...RULES.map((r,k)=>sg(cum[k]+=R[r.id].reduce((z,x)=>z+(x.D.ym===m?x.net:0),0)))]));
  const tb=table($("rules"),["Rule","Trades","Chance of profit","Likely range","Target hit","Stop hit","Time exit","Avg win","Avg loss","Avg per trade","Total"],RULES.map(r=>{const q=stats(R[r.id]);return q?[r.label,q.n,pc(q.p),`${Math.round(q.lo*100)} to ${Math.round(q.hi*100)}%`,...["TARGET","STOP","TIME"].map(z=>Math.round(100*q.c[z]/q.n)+"%"),sg(q.aw,1),sg(q.al,1),sg(q.avg,1),sg(q.total)]:[r.label,0,"","","","","","","","",""];}));
  [...tb.rows].forEach((q,i)=>{q.className="pick"+(RULES[i].id===S.rule?" on":"");q.tabIndex=0;q.onclick=()=>{S.rule=RULES[i].id;sync();render();};q.onkeydown=e=>{if(e.key==="Enter")q.onclick();};});
  drawDay();grids();
  columns($("months"),$("monthsT"),group(tr,x=>x.D.ym,yms),"month");
  columns($("wdays"),$("wdaysT"),group(tr,x=>WD[x.D.wd],[1,2,3,4,5,6,0].filter(k=>days.some(D=>D.wd===k)).map(k=>WD[k])),"weekday");
  scatter($("scatter"),tr);
  const ed=[0,20,40,60,80,120,1e9];
  table($("buckets"),["Opening move (either way)","Trades","Chance of profit","Average","Total"],ed.slice(0,-1).map((a,i)=>{const q=stats(tr.filter(x=>Math.abs(x.D.move)>=a*100&&Math.abs(x.D.move)<ed[i+1]*100));return[i===ed.length-2?`${a} or more`:`${a} to under ${ed[i+1]}`,...(q?[q.n,Math.round(q.p*100)+"%",sg(q.avg,1),sg(q.total)]:[0,"","",""])];}));
  list(tr);
}
function sync(){for(const k of["rule","target","stop","cost","minmove"])$(k).value=S[k];$("net").checked=S.net;}
RULES.forEach(r=>h("option",$("rule"),r.label,{value:r.id}));days.forEach((D,i)=>h("option",$("day"),D.label,{value:i}));
$("scope").textContent=`Nifty 50 spot, ${days[0].label} to ${days[days.length-1].label}, ${days.length} trading days. Change any setting below and the whole page recalculates.`;
$("rule").onchange=()=>{S.rule=$("rule").value;render();};$("net").onchange=()=>{S.net=$("net").checked;render();};
for(const k of["target","stop","cost","minmove"])$(k).onchange=()=>{const e=$(k),v=parseFloat(e.value);S[k]=isFinite(v)?Math.min(+e.max,Math.max(+e.min,v)):DEF[k];sync();render();};
$("reset").onclick=()=>{S={...DEF};sync();render();};
$("day").onchange=()=>{cur=+$("day").value;drawDay();};$("dside").onchange=$("csize").onchange=drawDay;
$("prev").onclick=()=>step(-1);$("next").onclick=()=>step(1);$("lfilter").onchange=()=>list(run(S.rule));
let rw=innerWidth,tm;addEventListener("resize",()=>{if(innerWidth!==rw){rw=innerWidth;clearTimeout(tm);tm=setTimeout(render,150);}});addEventListener("scroll",hideTip,{passive:true});
sync();render();
</script></body></html>
"""

if __name__ == "__main__":
    build()
