// The button at the top switches between light and dark, and the browser remembers the choice.
(()=>{
 const b=document.querySelector('.mode'),root=document.documentElement;if(!b)return;
 const show=()=>{const dark=root.dataset.theme==='dark';b.setAttribute('aria-pressed',dark);b.title=dark?'Switch to light mode':'Switch to dark mode'};
 b.onclick=()=>{const dark=root.dataset.theme!=='dark';if(dark)root.dataset.theme='dark';else delete root.dataset.theme;try{localStorage.setItem('mode',dark?'dark':'light')}catch(e){}show()};
 show();
})();

// Closes the header menus after choosing a link, pressing Escape or clicking elsewhere
(()=>{
 const menus=[...document.querySelectorAll('.sh details')];
 addEventListener('click',e=>menus.forEach(d=>{if(!d.contains(e.target)||e.target.closest('a'))d.open=false}));
 addEventListener('keydown',e=>{if(e.key==='Escape')menus.forEach(d=>{if(d.open){d.open=false;d.querySelector('summary').focus()}})});
})();

// Cards and headings fade up once as they scroll into view. Without JavaScript they are simply visible.
(()=>{
 document.querySelectorAll('.tiles a').forEach((a,i)=>a.style.setProperty('--delay',i));
 if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
 const items=[...document.querySelectorAll('.head,.wy-rec,.wy-list li,#courses article,.revs,.rev-ask,.mt,#gl,form#f,.steps li,#main .g>div,.mods>li,.others li')].filter(e=>e.getBoundingClientRect().top>innerHeight);
 // the large top margin also shows cards skipped by a fast scroll or a menu jump
 const io=new IntersectionObserver(es=>{es.filter(e=>e.isIntersecting).forEach((e,i)=>{
  const t=e.target;io.unobserve(t);t.style.setProperty('--delay',Math.min(i,5));t.classList.replace('rv','rv-in');
  t.addEventListener('animationend',x=>{if(x.target===t){t.classList.remove('rv-in');t.style.removeProperty('--delay')}});
 })},{rootMargin:'99999px 0px -6% 0px'});
 items.forEach(e=>{e.classList.add('rv');io.observe(e)});
 // keyboard focus or printing never meets a hidden card
 const show=e=>e.classList.remove('rv');
 addEventListener('focusin',e=>{const r=e.target.closest('.rv');if(r)show(r)});addEventListener('beforeprint',()=>items.forEach(show));
})();

// Arrows for the card rows. They move one full set of cards and hide when every card already fits.
addEventListener('DOMContentLoaded',()=>document.querySelectorAll('.arrows').forEach(a=>{
 const r=document.getElementById(a.dataset.row),[back,next]=a.querySelectorAll('button'),label=a.querySelector('span');
 const size=()=>{const c=[...r.children].filter(x=>!x.hidden),w=c.length?c[0].offsetWidth+parseFloat(getComputedStyle(r).columnGap):1;const g=getComputedStyle(r),rows=g.display==='grid'?g.gridTemplateRows.split(' ').length:1;
  return {n:c.length,rows,all:Math.ceil(c.length/rows),w,fit:Math.max(1,Math.floor((r.clientWidth+8)/w))}};
 // the photo wall has tiles of different sizes, so it counts the ones in full view
 const wall=()=>{const c=[...r.children].filter(x=>!x.hidden),l=r.getBoundingClientRect(),v=c.map((x,i)=>{const b=x.getBoundingClientRect();return b.left>l.left-4&&b.right<l.right+4?i+1:0}).filter(Boolean),end=r.scrollLeft+r.clientWidth>r.scrollWidth-8;
  a.hidden=r.scrollWidth<=r.clientWidth+8;back.disabled=r.scrollLeft<8;next.disabled=end;if(v.length)label.textContent=(v.length>1?v[0]+'–'+v[v.length-1]:v[0])+' of '+c.length};
 const update=()=>{if(r.classList.contains('wall'))return wall();const {n,rows,all,w,fit}=size(),end=r.scrollLeft+r.clientWidth>r.scrollWidth-8,first=end?Math.max(1,all-fit+1):Math.round(r.scrollLeft/w)+1;
  a.hidden=all<=fit;back.disabled=r.scrollLeft<8;next.disabled=end;label.textContent=(fit*rows>1?(first-1)*rows+1+'–'+Math.min(n,(first+fit-1)*rows):first)+' of '+n};
 const go=d=>{if(r.classList.contains('wall')){r.scrollBy({left:d*(r.clientWidth-2)});return}const {w,fit}=size();r.scrollBy({left:d*w*fit})};
 back.onclick=()=>go(-1);next.onclick=()=>go(1);
 r.addEventListener('scroll',update,{passive:true});new ResizeObserver(update).observe(r);
 new MutationObserver(update).observe(r,{childList:true,subtree:true,attributeFilter:['hidden']});update();
}));
