// Small DOM contract test: no browser or network dependencies.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const eventHandlers={},rafs=[],sections=[],links=[];
class El {
 constructor(){this.children=[];this.handlers={};this.attrs={};this.classes=new Set();this.style={setProperty(){},removeProperty(){}};this.classList={toggle:(x,v)=>v?this.classes.add(x):this.classes.delete(x),add:(...xs)=>xs.forEach(x=>this.classes.add(x)),remove:x=>this.classes.delete(x),contains:x=>this.classes.has(x)};this.offsetLeft=0;this.offsetWidth=50;this.scrollLeft=0;this.clientWidth=800;}
 append(e){this.children.push(e)} before(e){this.wrapper=e} setAttribute(k,v){this.attrs[k]=v} removeAttribute(k){delete this.attrs[k]}
 addEventListener(k,v){this.handlers[k]=v}
 querySelectorAll(){return links}
 getBoundingClientRect(){return {top:this.y-ctx.scrollY,height:100,left:0,width:200}}
}
const nav=new El(),body=new El(),hero=new El(),stat=new El();stat.classes.add('stat');stat.y=1800;stat.parentElement={children:[stat]};
for(let i=0;i<3;i++){let a=new El(),s=new El();a.hash='#s'+i;links.push(a);s.y=400+i*800;sections.push(s)}
const observer={observed:[],observe(e){this.observed.push(e)},unobserve(e){this.observed=this.observed.filter(x=>x!==e)},disconnect(){this.observed=[]}};
let cb;
const ctx={document:{querySelector:q=>q==='main>nav'?nav:hero,querySelectorAll:q=>q==='.stat'?[stat]:[stat],getElementById:id=>sections[Number(id.slice(1))],createElement:()=>new El(),body,documentElement:{scrollHeight:3000}},matchMedia:()=>({matches:false,addEventListener(){}}),innerHeight:700,scrollY:0,performance:{now:()=>0},history:{pushState(){}},location:{hash:''},addEventListener:(k,v)=>eventHandlers[k]=v,requestAnimationFrame:f=>rafs.push(f),IntersectionObserver:function(f){cb=f;return observer}};
ctx.window=ctx;ctx.scrollTo=(_,y)=>{ctx.scrollY=y};
vm.runInNewContext(fs.readFileSync('scripts/motion.js','utf8'),ctx);
assert.ok(nav.wrapper);assert.equal(links[0].attrs['aria-current'],'location');
assert.ok(stat.classes.has('pending'));cb([{target:stat,isIntersecting:true}]);assert.ok(!stat.classes.has('pending'));
ctx.scrollY=1300;eventHandlers.scroll();rafs.shift()(100);assert.ok(nav.wrapper.classes.has('is-compact'));assert.ok(body.children[0].classes.has('show'));assert.equal(links[1].attrs['aria-current'],'location');
links[2].handlers.click({preventDefault(){}});rafs.shift()(600);assert.equal(ctx.scrollY,1916);
body.children[0].handlers.click();rafs.shift()(500);assert.equal(ctx.scrollY,0);
console.log('Motion DOM contract: passed');
