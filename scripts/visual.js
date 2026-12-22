(()=>{"use strict";
const D=JSON.parse(document.getElementById('enhanced-charts').textContent);
const $=id=>document.getElementById(id);
const color={'媒体':'#4275a8','广告营销':'#008a92','文化娱乐':'#bf8036','互联网媒体':'#7667a8'};
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const fmt=(n,d=2)=>Number(n).toFixed(d);
const node=(tag,cls,text)=>{let e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;};
// Sticky navigation and active section.
const nav=document.querySelector('header nav');
if(nav){document.querySelector('main').insertBefore(nav,document.querySelector('header').nextSibling);
}
// Add group legend.
document.querySelectorAll('.group-legend').forEach(legend=>Object.entries(color).forEach(([k,v])=>{let s=node('span'),i=node('i','legend-dot');i.style.setProperty('--c',v);s.append(i,document.createTextNode(k));legend.append(s)}));
// Score model ranking. Position change reflects models, no synthetic time.
const race=$('raceRows'), rnodes=new Map();
D.rank.forEach(r=>{let row=node('div','race-row'),name=node('div','race-name'),num=node('em'),label=document.createTextNode(r.name),track=node('div','race-track'),bar=node('div','race-fill'),score=node('div','race-score');name.append(num,label);track.append(bar);row.append(name,track,score);row.style.setProperty('--c',color[r.segment]);row.title=r.code+' · '+r.segment;race.append(row);rnodes.set(r.code,{row,num,bar,score})});
let mode='B',rTimer=null, frame=0;
function raceMode(m){mode=m;const sorted=[...D.rank].sort((a,b)=>a['rank_'+m]-b['rank_'+m]||a.code.localeCompare(b.code));sorted.forEach((r,i)=>{let a=rnodes.get(r.code);a.row.style.transform='translateY('+38*i+'px)';a.num.textContent=r['rank_'+m];a.bar.style.width=r['score_'+m]+'%';a.score.textContent=fmt(r['score_'+m]);a.row.setAttribute('aria-label',r.name+'，排名'+r['rank_'+m]+'，'+fmt(r['score_'+m])+'分');});document.querySelectorAll('#rankModes button').forEach(b=>{b.classList.toggle('active',b.dataset.mode===m);b.setAttribute('aria-pressed',String(b.dataset.mode===m))});
const focus=D.rank.find(r=>r.code==='002027.SZ');
$('rankNote').textContent=({A:'模型A：九因子等权基准。',B:'模型B：按经营逻辑差异化权重。',B0:'模型B0：剥离反转、低波动，其余权重重新归一。'})[m]+' 分众传媒：第 '+focus['rank_'+m]+' 名，'+fmt(focus['score_'+m])+' 分。';
}
function stopRace(){if(rTimer){clearInterval(rTimer);rTimer=null}$('racePlay').textContent='▶ 播放模型对照'}
document.querySelectorAll('#rankModes button').forEach(b=>b.addEventListener('click',()=>{stopRace();raceMode(b.dataset.mode)}));
$('racePlay').addEventListener('click',()=>{if(rTimer){stopRace();return;}const ms=['A','B','B0'];frame=0;raceMode(ms[frame]);$('racePlay').textContent='Ⅱ 暂停';rTimer=setInterval(()=>{frame++;if(frame>=ms.length){stopRace();return}raceMode(ms[frame])},1500)});
raceMode('B');
// Each dot is a named stock, no fabricated marks.
const units=$('unitGroups'); const gnodes=[];
const order=['媒体','广告营销','文化娱乐','互联网媒体'];
order.forEach(g=>{const rows=D.coverage.filter(r=>r.proxy_segment===g),box=node('div','unit-group'),head=node('div','unit-head'),label=node('span','',g),val=node('small'),dots=node('div','dots');head.append(label,val);box.append(head,dots);units.append(box);const buttons=[];
rows.forEach(r=>{let dot=node('button','unit-dot');dot.type='button';dot.style.setProperty('--c',color[g]);dots.append(dot);buttons.push({dot,r});['pointerenter','focus','click'].forEach(evt=>dot.addEventListener(evt,()=>unitDetail(r)));});gnodes.push({val,buttons,rows});
});
let cover=4;
function unitDetail(r){const reason=r['reason'+cover];$('unitDetail').textContent=r.name+'（'+r.code+'） · '+r.proxy_segment+' · '+(reason||'可评分');}
function coverMode(m){cover=m;let total=0;gnodes.forEach(g=>{let n=0;g.buttons.forEach(({dot,r})=>{let reason=r['reason'+m],ok=!reason;n+=Number(ok);dot.classList.toggle('muted',!ok);dot.title=r.name+' '+r.code+' · '+(reason||'可评分');dot.setAttribute('aria-label',dot.title)});g.val.textContent=n+' / '+g.rows.length+' 可评分';total+=n});
$('coverNumber').textContent=total;$('coverRatio').textContent=fmt(total/D.coverage.length*100,1)+'%';
document.querySelectorAll('#coverageModes button').forEach(b=>{let on=Number(b.dataset.cover)===m;b.classList.toggle('active',on);b.setAttribute('aria-pressed',String(on))});$('unitDetail').textContent='悬停或点击任意股票点查看名称及筛选状态。';}
document.querySelectorAll('#coverageModes button').forEach(b=>b.addEventListener('click',()=>coverMode(Number(b.dataset.cover))));coverMode(4);
// Comparison bars use computed PE values.
D.valuation.forEach(r=>{let box=node('div','val-pair'),name=node('b','',r.broker),lines=node('div');for(const [field,alt] of [['pe_existing',false],['pe_pro_forma_fixed_np',true]]){let row=node('div','val-row'),track=node('div','val-track'),bar=node('div','val-bar'+(alt?' alt':'')),number=node('span','',fmt(r[field])+' 倍');bar.style.width=r[field]/20*100+'%';track.append(bar);row.append(track,number);lines.append(row)}box.append(name,lines);$('valuationBars').append(box)});
// Responsive canvas charts, line reveal with precise labels, gaps are never interpolated.
function line(config){
let series=config.series, index=series.length-1, playing=false, raf=null,start=null, hover=null;
const canvas=$(config.id+'Canvas'), tip=$(config.id+'Tip'), range=$(config.id+'Range'), dateEl=$(config.id+'Date'), valueEl=$(config.id+'Value'), play=$(config.id+'Play');
const ctx=canvas.getContext('2d');
const format=v=>v===null?'IC无定义':config.isIC?fmt(v,3):fmt(v)+'元';
function dims(){const rect=canvas.getBoundingClientRect(),w=rect.width,h=rect.height,dpr=Math.min(devicePixelRatio||1,2);if(canvas.width!==Math.round(w*dpr)||canvas.height!==Math.round(h*dpr)){canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr)}ctx.setTransform(dpr,0,0,dpr,0,0);return {w,h,L:w<450?44:53,R:15,T:15,B:h-30};}
function draw(){
let {w,h,L,R,T,B}=dims();ctx.clearRect(0,0,w,h);
if(w<1)return;
let vals=series.map(r=>r.v).filter(v=>v!==null&&Number.isFinite(v)),lo,hi,step;
if(config.isIC){const max=Math.max(...vals.map(Math.abs));hi=Math.max(.2,Math.ceil(max*5)/5);lo=-hi;step=hi/2;}
else{lo=Math.floor((Math.min(...vals)-.03)*10)/10;hi=Math.ceil((Math.max(...vals)+.03)*10)/10;if(lo===hi)hi+=.2;step=(hi-lo)/4;}
let span=w-L-R;let X=i=>L+span*i/Math.max(1,series.length-1), Y=v=>T+(hi-v)/(hi-lo)*(B-T);
if(config.isIC){const cut=series.findIndex(r=>r.period==='development');if(cut>0){ctx.fillStyle='#e7f1f8';ctx.fillRect(L,T,X(cut)-L,B-T);ctx.fillStyle='#fbf1e2';ctx.fillRect(X(cut),T,w-R-X(cut),B-T);}}
ctx.font='11px "Microsoft YaHei",sans-serif';ctx.textAlign='right';ctx.textBaseline='middle';
for(let i=0;i<=4;i++){let v=lo+i*(hi-lo)/4,y=Y(v);ctx.strokeStyle='#d8e5ec';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(L,y);ctx.lineTo(w-R,y);ctx.stroke();ctx.fillStyle='#60788b';ctx.fillText(fmt(v,config.isIC?2:2),L-6,y);}
if(config.isIC){ctx.save();ctx.setLineDash([4,4]);ctx.strokeStyle='#7c8f9c';ctx.beginPath();ctx.moveTo(L,Y(0));ctx.lineTo(w-R,Y(0));ctx.stroke();ctx.restore();}
let ticks=[0,Math.floor((series.length-1)/3),Math.floor((series.length-1)*2/3),series.length-1];
ctx.textBaseline='top';ctx.fillStyle='#637d90';ticks.forEach((i,k)=>{ctx.textAlign=k===0?'left':k===3?'right':'center';ctx.fillText(series[i].date.slice(config.isIC?0:5),X(i),B+8)});
ctx.lineWidth=2;ctx.lineJoin='round';ctx.lineCap='round';ctx.strokeStyle='#087e8b';ctx.beginPath();let pen=false;for(let i=0;i<=index;i++){let v=series[i].v;if(v===null||!Number.isFinite(v)){pen=false;continue;}if(!pen){ctx.moveTo(X(i),Y(v));pen=true;}else ctx.lineTo(X(i),Y(v));}ctx.stroke();
let i=hover===null?index:hover;if(i!==null&&series[i]&&series[i].v!==null){let xx=X(i),yy=Y(series[i].v);ctx.save();ctx.setLineDash([3,3]);ctx.strokeStyle='#89a9b6';ctx.beginPath();ctx.moveTo(xx,T);ctx.lineTo(xx,B);ctx.stroke();ctx.restore();ctx.save();ctx.fillStyle='#0c8994';ctx.shadowColor='#0d8994';ctx.shadowBlur=8;ctx.beginPath();ctx.arc(xx,yy,4,0,Math.PI*2);ctx.fill();ctx.restore();}
dateEl.textContent=series[index].date;valueEl.textContent=format(series[index].v);range.value=index;
}
function setIndex(i){index=Math.max(0,Math.min(series.length-1,i));draw();}
function stop(){playing=false;if(raf!==null)cancelAnimationFrame(raf);raf=null;play.textContent='▶ 描线回放'}
function animate(ts){if(!playing)return;if(start===null)start=ts;let i=Math.floor((ts-start)/config.duration*(series.length-1));setIndex(i);if(i>=series.length-1){stop();return}raf=requestAnimationFrame(animate)}
play.addEventListener('click',()=>{if(playing){stop();return;}if(reduce){setIndex(series.length-1);return;}start=null;setIndex(0);playing=true;play.textContent='Ⅱ 暂停';raf=requestAnimationFrame(animate)});
range.addEventListener('input',()=>{stop();setIndex(Number(range.value))});
canvas.addEventListener('pointermove',e=>{let rect=canvas.getBoundingClientRect(),L=rect.width<450?44:53,R=15;hover=Math.max(0,Math.min(index,Math.round((e.clientX-rect.left-L)/(rect.width-L-R)*(series.length-1))));if(!series[hover])return;tip.textContent=series[hover].date+' · '+format(series[hover].v);tip.hidden=false;tip.style.left=Math.min(Math.max(4,e.clientX-rect.left+8),Math.max(4,rect.width-180))+'px';tip.style.top='10px';draw()});
canvas.addEventListener('pointerleave',()=>{hover=null;tip.hidden=true;draw()});
new ResizeObserver(draw).observe(canvas);range.max=series.length-1;draw();
return {replace(s){stop();series=s;hover=null;tip.hidden=true;range.max=s.length-1;setIndex(s.length-1)}};
}
const price=line({id:'price',duration:2300,isIC:false,series:D.price.map(r=>({date:r.date,v:r.close}))});
const getIC=f=>D.prior.filter(r=>r.factor===f).map(r=>({date:r.date,v:r.signed_rank_ic,period:r.period}));
const ic=line({id:'ic',duration:4100,isIC:true,series:getIC('reversal')});
document.querySelectorAll('#icModes button').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('#icModes button').forEach(x=>{x.classList.toggle('active',x===b);x.setAttribute('aria-pressed',String(x===b))});ic.replace(getIC(b.dataset.factor));}));
})();
