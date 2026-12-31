// Closes the header menus after choosing a link, pressing Escape or clicking elsewhere
(()=>{
 const menus=[...document.querySelectorAll('.sh details')];
 addEventListener('click',e=>menus.forEach(d=>{if(!d.contains(e.target)||e.target.closest('a'))d.open=false}));
 addEventListener('keydown',e=>{if(e.key==='Escape')menus.forEach(d=>{if(d.open){d.open=false;d.querySelector('summary').focus()}})});
})();

// Cards and headings fade up once as they scroll into view. Without JavaScript they are simply visible.
(()=>{
 document.querySelectorAll('.tiles a').forEach((a,i)=>a.style.setProperty('--n',i));
 if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
 const items=[...document.querySelectorAll('.head,.why>div,#courses article,.revs,.rev-ask,.tp,#gl,form#f,.steps li,#main .g>div,.mods>li,.others li')].filter(e=>e.getBoundingClientRect().top>innerHeight);
 // the large top margin also shows cards skipped by a fast scroll or a menu jump
 const io=new IntersectionObserver(es=>{es.filter(e=>e.isIntersecting).forEach((e,i)=>{
  const t=e.target;io.unobserve(t);t.style.setProperty('--n',Math.min(i,5));t.classList.replace('rv','rv-in');
  t.addEventListener('animationend',x=>{if(x.target===t){t.classList.remove('rv-in');t.style.removeProperty('--n')}});
 })},{rootMargin:'99999px 0px -6% 0px'});
 items.forEach(e=>{e.classList.add('rv');io.observe(e)});
 // keyboard focus or printing never meets a hidden card
 const show=e=>e.classList.remove('rv');
 addEventListener('focusin',e=>{const r=e.target.closest('.rv');if(r)show(r)});addEventListener('beforeprint',()=>items.forEach(show));
})();
