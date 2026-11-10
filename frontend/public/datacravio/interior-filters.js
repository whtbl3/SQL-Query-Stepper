/* Checkbox menus for Data Modeling and Interviews; the original app.js owns filtering and exercise data. */
(function(){
  const $=id=>document.getElementById(id);
  const stores={};
  const filters=[...document.querySelectorAll('.cb-control')];
  function sync(control){
    const selected=stores[control.dataset.state];
    const val=control.querySelector('.cb-filter-value');
    const cat=control.querySelector('.cb-control-label').textContent.toLowerCase();
    val.textContent=!selected.size?'Tất cả '+cat:selected.size===1?[...selected][0]:`${selected.size} mục đã chọn`;
    /* Trigger the original renderer via its existing input listener. */
    const input=$(control.dataset.trigger);
    if(input)input.dispatchEvent(new Event('input',{bubbles:true}));
  }
  function close(except){
    for(const control of filters){
      if(control===except)continue;
      control.querySelector('.cb-filter-menu').hidden=true;
      control.querySelector('.cb-filter-trigger').setAttribute('aria-expanded','false');
    }
  }
  for(const control of filters){
    const stateName=control.dataset.state;
    stores[stateName]=new Set();
    /* savedState belongs to the existing classic app.js and is available as a shared global lexical binding. */
    if(typeof savedState!=='undefined')savedState[stateName]=stores[stateName];
    const button=control.querySelector('.cb-filter-trigger');
    const menu=control.querySelector('.cb-filter-menu');
    button.addEventListener('click',()=>{const open=menu.hidden;close(control);menu.hidden=!open;button.setAttribute('aria-expanded',String(open));});
    menu.querySelectorAll('input').forEach(ch=>ch.addEventListener('change',()=>{
      ch.checked?stores[stateName].add(ch.value):stores[stateName].delete(ch.value);sync(control);
    }));
    menu.querySelector('.cb-clear').addEventListener('click',()=>{stores[stateName].clear();menu.querySelectorAll('input').forEach(ch=>ch.checked=false);sync(control);});
  }
  document.addEventListener('pointerdown',event=>{if(!event.target.closest('.cb-control'))close();});
  document.addEventListener('keydown',event=>{if(event.key==='Escape')close();});
})();
