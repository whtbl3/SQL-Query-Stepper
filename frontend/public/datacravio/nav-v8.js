// Only shared top-level navigation; no extra nested app header.
(()=>{ const details=document.querySelector('.nav-practice');if(!details)return;
document.addEventListener('pointerdown',e=>{if(details.open&&!details.contains(e.target))details.open=false});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&details.open){details.open=false;details.querySelector('summary').focus()}});
})();