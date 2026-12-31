// Closes the header menus after choosing a link, pressing Escape or clicking elsewhere
(()=>{
 const menus=[...document.querySelectorAll('.sh details')];
 addEventListener('click',e=>menus.forEach(d=>{if(!d.contains(e.target)||e.target.closest('a'))d.open=false}));
 addEventListener('keydown',e=>{if(e.key==='Escape')menus.forEach(d=>{if(d.open){d.open=false;d.querySelector('summary').focus()}})});
})();
