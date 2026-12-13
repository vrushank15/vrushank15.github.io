"""Builds public/index.html: a results-only version of the dashboard that is safe to post.
It contains calculated results only (points won or lost per day, and totals), never index prices.
Run: python build_public_page.py"""
import json, os
import nifty_open_930_study as study
from build_dashboard import PAGE

OUT = os.path.join(study.HERE, "public", "index.html")
TARGETS, STOPS = [50, 75, 100, 125, 150, 200, 250], [25, 50, 75, 100, 125, 150]
EDGES = [20, 40, 60, 80, 120]                     # opening-move size groups, in points


def cut(a, b):
    """Reuse a piece of the dashboard page, from marker a up to marker b."""
    i = PAGE.index(a)
    return PAGE[i:PAGE.index(b, i)]


def build():
    d = study.load()
    base, _ = study.backtest(d)
    split = base.date.iloc[len(base) // 2]
    sign = {"POSITIVE": 1, "NEGATIVE": -1, "FLAT": 0}
    days = [[r.date, sign[r.signal], sum(abs(r.move) >= e for e in EDGES),
             r.long_result, r.long_points, r.short_result, r.short_points] for r in base.itertuples()]
    grid, t0, s0 = {}, study.TARGET, study.STOP
    for s in STOPS:
        for t in TARGETS:
            study.TARGET, study.STOP = t, s
            x, _ = study.backtest(d)
            x = x[x.signal != "FLAT"]
            p = x.long_points.where(x.signal == "POSITIVE", x.short_points)
            h = x.date >= split
            grid[f"{s}_{t}"] = [round(float(v), 4) for v in (p.mean(), p[~h].mean(), p[h].mean())]
    study.TARGET, study.STOP = t0, s0
    data = dict(days=days, grid=grid, targets=TARGETS, stops=STOPS, edges=EDGES, split=split,
                target=t0, stop=s0, cost=study.COST)
    html = (PUBLIC.replace("/*CSS*/", cut(":root{color-scheme:light", "</style>"))
            .replace("/*BASE*/", cut("const $=i=>", "const days=DATA"))
            .replace("/*FORMAT*/", cut("const num=", "const px="))
            .replace("/*CHARTS*/", cut("function stats(a){", "function scatter("))
            .replace("/*DATA*/null", json.dumps(data, separators=(",", ":"))))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"{OUT}: {len(days)} days, {os.path.getsize(OUT)/1e3:.0f} KB")


PUBLIC = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Nifty after 9:30: trade with the opening move, or against it?</title>
<meta name="description" content="One year of Nifty 50 tested with a 100-point target and 50-point stop, Dec 2025 to Dec 2026.">
<style>
/*CSS*/
a{color:var(--with)}
</style></head><body><main>
<p class="sub"><a href="../">All notes</a></p>
<h1>Nifty after 9:30: trade with the opening move, or against it?</h1>
<p class="sub" id="scope"></p>
<p>If Nifty is above its opening price at 9:30, is it better to buy or to short, with a 100-point target and a 50-point stop loss? And if it is below? Each trading day was tested both ways.</p>
<p><b>Neither worked over this year.</b> Trading in the direction of the first 15 minutes did better than trading against it, but it only broke even before costs and lost after them.</p>

<div class="bar">
<label>Rule<select id="rule"></select></label>
<label>Cost per trade (points)<input type="number" id="cost" min="0" max="100" step="1"></label>
<label class="ck"><input type="checkbox" id="net"> Subtract cost</label></div>

<section><h2 id="verdict" aria-live="polite"></h2><p class="sub" id="verdict2"></p><div class="tiles" id="tiles"></div></section>

<section><h2>Profit over the year</h2><p class="sub">Running total in points, one unit of Nifty per trade.</p>
<h3>All openings</h3><div id="eqAll"></div>
<div class="two" style="margin-top:18px"><div><h3>Positive openings only</h3><div id="eqPos"></div></div><div><h3>Negative openings only</h3><div id="eqNeg"></div></div></div>
<details><summary>Show as table (month-end totals)</summary><div class="scroll" id="eqTable"></div></details></section>

<section><h2>All rules compared</h2><p class="sub">Click a rule to use it across the page.</p><div class="scroll" id="rules"></div></section>

<section><h2>Other target and stop sizes</h2>
<p class="sub">Average points per trade when following the opening. Blue is profit, red is loss. With this many combinations, the best cell is often just luck: trust a setting only if it and its neighbours are positive in both halves.</p>
<p id="gridText"></p><div class="three" id="grids"></div></section>

<div class="two"><section><h2>By month</h2><p class="sub">Total points for the chosen rule.</p><div id="months"></div><details><summary>Show as table</summary><div class="scroll" id="monthsT"></div></details></section>
<section><h2>By weekday</h2><p class="sub">Total points for the chosen rule.</p><div id="wdays"></div><details><summary>Show as table</summary><div class="scroll" id="wdaysT"></div></details></section></div>

<section><h2>Does a bigger opening move help?</h2><p class="sub">For the chosen rule, grouped by how far Nifty moved from its open by 9:30, in either direction.</p><div class="scroll" id="buckets"></div></section>

<section><h2>How it was tested</h2>
<p>Entry is at 9:30. A day is positive or negative by its 9:30 price against that day's open, not the previous close. If neither target nor stop is hit, the trade exits at 15:15, or at 15:00 from 3 August 2026, when the closing auction began. If one candle touches both, it counts as a stop. Cost is an assumption you can change above.</p>
<p>Results were calculated from 1-minute Nifty 50 spot data from Upstox. No price data is published here, only calculated results. <a href="https://github.com/vrushank15/vrushank15.github.io/tree/main/nifty-930">Method and code</a></p>
<p class="sub">Futures differ slightly, and option profits will not move point for point. One year is a small sample, and past results do not guarantee future ones.</p></section>
<p class="sub" style="margin-top:24px">For information and education only; not investment advice.</p>
</main><div id="tip"></div>
<script>
"use strict";
const DATA=/*DATA*/null;
/*BASE*/
/*FORMAT*/
const days=DATA.days.map((r,i)=>{const u=new Date(r[0]+"T00:00:00Z"),m=MN[u.getUTCMonth()],y=String(u.getUTCFullYear()),wd=u.getUTCDay();
  return{i,date:r[0],sig:r[1],size:r[2],long:{r:r[3],p:r[4]},short:{r:r[5],p:r[6]},wd,label:WD[wd]+" "+u.getUTCDate()+" "+m+" "+y,ym:m+" "+y.slice(2)};});
const RULES=[["with","Follow the opening",s=>s],["against","Go against the opening",s=>-s],["pl","Positive opening: long",s=>s>0?1:0],["ps","Positive opening: short",s=>s>0?-1:0],["ns","Negative opening: short",s=>s<0?-1:0],["nl","Negative opening: long",s=>s<0?1:0]].map(([id,label,side])=>({id,label,side}));
let S={rule:"with",cost:DATA.cost,net:true};
const fee=()=>S.net?S.cost:0;
function run(R){const out=[];for(const D of days){const side=R.side(D.sig);if(!side)continue;const q=side>0?D.long:D.short;out.push({D,r:q.r,net:q.p-fee()});}return out;}
/*CHARTS*/
function grids(){
  const box=$("grids"),f=fee(),v=Object.values(DATA.grid).map(c=>c.map(x=>x-f)),mx=Math.max(1,...v.flat().map(Math.abs));
  $("gridText").textContent=`${v.filter(c=>c[1]>0&&c[2]>0).length} of ${v.length} combinations were profitable in both halves ${S.net?"after":"before"} cost.`;
  box.textContent="";
  ["Full year","First half","Second half"].forEach((name,k)=>{
    const d=h("div",box);h("h3",d,name);h("div",d,"Target across, stop down",{class:"sub"});
    const t=h("table",d,null,{class:"heat"}),r=h("tr",h("thead",t));h("th",r,"");DATA.targets.forEach(x=>h("th",r,x,{scope:"col"}));const b=h("tbody",t);
    for(const a of DATA.stops){const q=h("tr",b);h("th",q,a,{scope:"row"});for(const x of DATA.targets){
      const z=DATA.grid[a+"_"+x][k]-f,on=a===DATA.stop&&x===DATA.target,c=h("td",q,sg(z,1));
      c.style.cssText=`height:32px;border-radius:4px;font-size:12px;background:color-mix(in srgb, var(${z<0?"--neg":"--with"}) ${Math.round(58*Math.abs(z)/mx)}%, var(--mid))${on?";outline:2px solid var(--ink);font-weight:700":""}`;
      c.onpointermove=e=>showTip(e.clientX,e.clientY,`${name}: target ${x}, stop ${a}`,[[sg(z,1),"points per trade"]]);c.onpointerleave=hideTip;
    }}
  });
}
function render(){
  hideTip();
  const R=Object.fromEntries(RULES.map(r=>[r.id,run(r)])),tr=R[S.rule],s=stats(tr),w=S.net?"after cost":"before cost",pc=v=>(v*100).toFixed(1)+"%";
  const tl=$("tiles");tl.textContent="";const tile=(l,v,n)=>{const d=h("div",tl);h("span",d,l);h("b",d,v);h("span",d,n);};
  const half=[0,1].map(k=>stats(tr.filter(x=>(x.D.date>=DATA.split)===!!k)));
  $("verdict").textContent=`${RULES.find(r=>r.id===S.rule).label}: ${Math.abs(s.total)<.5?"broke even":(s.total>0?"made ":"lost ")+num(Math.abs(s.total))+" points"} ${w}`;
  $("verdict2").textContent=`First half ${sg(half[0].total)}, second half ${sg(half[1].total)}. Target ${DATA.target}, stop ${DATA.stop}.`;
  tile("Chance of profit",pc(s.p),`likely range ${Math.round(s.lo*100)} to ${Math.round(s.hi*100)}%`);
  tile("Needed to break even",s.be==null?"n/a":pc(s.be),"at these average wins and losses");
  tile("Average win",sg(s.aw,1),`${s.w} trades`);tile("Average loss",sg(s.al,1),`${s.n-s.w} trades`);
  tile("Average per trade",sg(s.avg,1),`${s.n} trades`);tile("Worst losing stretch",num(s.dd),"points, peak to low");
  equity($("eqAll"),R.with,R.against,"With the opening","Against the opening",300);
  equity($("eqPos"),R.pl,R.ps,"Long (with)","Short (against)",230);
  equity($("eqNeg"),R.ns,R.nl,"Short (with)","Long (against)",230);
  const yms=[...new Set(days.map(D=>D.ym))],cum=RULES.map(()=>0);
  table($("eqTable"),["Month end",...RULES.map(r=>r.label)],yms.map(m=>[m,...RULES.map((r,k)=>sg(cum[k]+=R[r.id].reduce((z,x)=>z+(x.D.ym===m?x.net:0),0)))]));
  const tb=table($("rules"),["Rule","Trades","Chance of profit","Likely range","Target hit","Stop hit","Time exit","Avg win","Avg loss","Avg per trade","Total"],RULES.map(r=>{const q=stats(R[r.id]);return[r.label,q.n,pc(q.p),`${Math.round(q.lo*100)} to ${Math.round(q.hi*100)}%`,...["TARGET","STOP","TIME"].map(z=>Math.round(100*q.c[z]/q.n)+"%"),sg(q.aw,1),sg(q.al,1),sg(q.avg,1),sg(q.total)];}));
  [...tb.rows].forEach((q,i)=>{q.className="pick"+(RULES[i].id===S.rule?" on":"");q.tabIndex=0;q.onclick=()=>{S.rule=RULES[i].id;sync();render();};q.onkeydown=e=>{if(e.key==="Enter")q.onclick();};});
  grids();
  columns($("months"),$("monthsT"),group(tr,x=>x.D.ym,yms),"month");
  columns($("wdays"),$("wdaysT"),group(tr,x=>WD[x.D.wd],[1,2,3,4,5,6,0].filter(k=>days.some(D=>D.wd===k)).map(k=>WD[k])),"weekday");
  const ed=[0,...DATA.edges];
  table($("buckets"),["Opening move (points)","Trades","Chance of profit","Average","Total"],ed.map((a,i)=>{const q=stats(tr.filter(x=>x.D.size===i));return[i===ed.length-1?`${a} or more`:`${a} to under ${ed[i+1]}`,...(q?[q.n,Math.round(q.p*100)+"%",sg(q.avg,1),sg(q.total)]:[0,"","",""])];}));
}
function sync(){$("rule").value=S.rule;$("cost").value=S.cost;$("net").checked=S.net;}
RULES.forEach(r=>h("option",$("rule"),r.label,{value:r.id}));
$("scope").textContent=`Nifty 50 spot, ${days[0].label} to ${days[days.length-1].label}, ${days.length} trading days.`;
$("rule").onchange=()=>{S.rule=$("rule").value;render();};$("net").onchange=()=>{S.net=$("net").checked;render();};
$("cost").onchange=()=>{const v=parseFloat($("cost").value);S.cost=isFinite(v)?Math.min(100,Math.max(0,v)):DATA.cost;sync();render();};
let rw=innerWidth,tm;addEventListener("resize",()=>{if(innerWidth!==rw){rw=innerWidth;clearTimeout(tm);tm=setTimeout(render,150);}});addEventListener("scroll",hideTip,{passive:true});
sync();render();
</script></body></html>
"""

if __name__ == "__main__":
    build()
