(()=>{'use strict';
const media=matchMedia('(prefers-reduced-motion: reduce)');
const fine=matchMedia('(hover:hover) and (pointer:fine)');
const nav=document.querySelector('main>nav');
if(!nav)return;
const rail=document.createElement('div');rail.className='nav-rail';
nav.before(rail);rail.append(nav);nav.setAttribute('aria-label','报告章节目录');
const links=Array.from(nav.querySelectorAll('a[href^="#"]'));
const sections=links.map(a=>document.getElementById(a.hash.slice(1)));
const top=document.createElement('button');top.type='button';top.className='back-top';top.textContent='↑';top.title='返回顶部';top.setAttribute('aria-label','返回顶部');document.body.append(top);
let scrollToken=0;
function animateScroll(y,ms){
  const token=++scrollToken;
  if(media.matches){window.scrollTo(0,y);return;}
  const from=window.scrollY,delta=y-from,start=performance.now();
  function step(t){if(token!==scrollToken)return;const x=Math.min(1,(t-start)/ms),ease=1-Math.pow(1-x,3);window.scrollTo(0,from+delta*ease);if(x<1)requestAnimationFrame(step);}
  requestAnimationFrame(step);
}
['wheel','touchstart','pointerdown','keydown'].forEach(e=>addEventListener(e,()=>{scrollToken++},{passive:true}));
links.forEach((a,i)=>a.addEventListener('click',e=>{
 if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||!sections[i])return;
 e.preventDefault();
 if(location.hash!==a.hash){try{history.pushState(null,'',a.hash)}catch(_){/* local-file restrictions */}}
 animateScroll(Math.max(0,sections[i].getBoundingClientRect().top+window.scrollY-84),600);
}));
top.addEventListener('click',()=>animateScroll(0,500));
let queued=false,previous=-1;
function update(){
 queued=false;
 rail.classList.toggle('is-compact',scrollY>80);
 top.classList.toggle('show',scrollY>innerHeight);
 let selected=0;
 sections.forEach((s,i)=>{if(s&&s.getBoundingClientRect().top<=100)selected=i});
 if(scrollY+innerHeight>=document.documentElement.scrollHeight-5&&scrollY>0)selected=links.length-1;
 if(selected!==previous){
  links.forEach((a,i)=>{a.classList.toggle('current',i===selected);if(i===selected)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});
  const a=links[selected];if(a){const l=a.offsetLeft,r=l+a.offsetWidth;if(l<nav.scrollLeft)nav.scrollLeft=l-8;else if(r>nav.scrollLeft+nav.clientWidth)nav.scrollLeft=r-nav.clientWidth+8;}
  previous=selected;
 }
}
function schedule(){if(!queued){queued=true;requestAnimationFrame(update)}}
addEventListener('scroll',schedule,{passive:true});addEventListener('resize',schedule,{passive:true});update();
// Reveal headings and short panels only; large tables/long research sections remain visible.
if('IntersectionObserver' in window&&!media.matches){
 const io=new IntersectionObserver(entries=>entries.forEach(e=>{
  if(e.isIntersecting){e.target.classList.remove('pending');io.unobserve(e.target)}
 }),{threshold:.15});
 document.querySelectorAll('main>h2,.viz-panel,.grid .stat').forEach(e=>{
  const r=e.getBoundingClientRect();
  if(r.height>innerHeight*3||r.top<innerHeight*.85)return;
  e.classList.add('motion-reveal','pending');
  if(e.classList.contains('stat'))e.style.setProperty('--reveal-delay',Math.min(3,Array.from(e.parentElement.children).indexOf(e))*80+'ms');
  io.observe(e);
 });
 // Preserve visibility when motion is disabled during the session.
 media.addEventListener?.('change',e=>{if(e.matches){io.disconnect();document.querySelectorAll('.pending').forEach(el=>el.classList.remove('pending'))}});
}
if(fine.matches&&!media.matches){
 const hero=document.querySelector('main>header');
 hero?.addEventListener('pointermove',e=>{let r=hero.getBoundingClientRect();hero.style.setProperty('--hx',e.clientX-r.left+'px');hero.style.setProperty('--hy',e.clientY-r.top+'px')});
 document.querySelectorAll('.stat').forEach(el=>{
  el.addEventListener('pointermove',e=>{
   if(e.pointerType==='touch')return;
   const r=el.getBoundingClientRect(),x=Math.max(0,Math.min(1,(e.clientX-r.left)/r.width)),y=Math.max(0,Math.min(1,(e.clientY-r.top)/r.height));
   el.style.setProperty('--rx',((.5-y)*12).toFixed(2)+'deg');el.style.setProperty('--ry',((x-.5)*12).toFixed(2)+'deg');
   el.style.setProperty('--sx',x*100+'%');el.style.setProperty('--sy',y*100+'%');
  });
  el.addEventListener('pointerleave',()=>{el.style.removeProperty('--rx');el.style.removeProperty('--ry')});
 });
}
})();
