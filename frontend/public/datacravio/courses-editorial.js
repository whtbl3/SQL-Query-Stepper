/* Datacravio Courses editorial concept. Multi-select checkbox dropdown filters; no course search. */
(()=>{
'use strict';
const courses=[
{subject:'SQL',number:'01',title:'SQL Basic',desc:'Đọc, lọc và kết hợp dữ liệu trong các bảng.',level:'Basic',lessons:20},
{subject:'SQL',number:'02',title:'SQL Intermediate',desc:'JOIN, CTE, aggregation và window functions.',level:'Intermediate',lessons:17},
{subject:'Python',number:'03',title:'Python for Data',desc:'Biến đổi, kiểm tra và phân tích dữ liệu.',level:'Basic',lessons:18},
{subject:'Spark',number:'04',title:'Spark Fundamentals',desc:'Làm việc với DataFrame và dữ liệu lớn.',level:'Intermediate',lessons:16},
{subject:'Spark',number:'05',title:'Spark Performance',desc:'Partition, shuffle và tối ưu pipeline xử lý.',level:'Advanced',lessons:12},
{subject:'SQL',number:'06',title:'SQL Advanced',desc:'Tối ưu truy vấn và xử lý logic phức tạp.',level:'Advanced',lessons:14}
];
const $=id=>document.getElementById(id);
const state={subject:new Set(),level:new Set(),view:'grid'};
const escapeHtml=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function updateLabels(){
for(const key of ['subject','level']){
 const vals=[...state[key]];
 $(key==='subject'?'ed-subject-value':'ed-level-value').textContent=vals.length===0?(key==='subject'?'Tất cả môn học':'Tất cả cấp độ'):vals.length===1?vals[0]:`${vals.length} ${key==='subject'?'môn học':'cấp độ'}`;
}
}
function draw(){
 const result=courses.filter(c=>(!state.subject.size||state.subject.has(c.subject))&&(!state.level.size||state.level.has(c.level)));
 $('course-count').textContent=`${String(result.length).padStart(2,'0')} KHÓA HỌC`;
 $('ed-results-counter').textContent=`HIỂN THỊ ${String(result.length).padStart(2,'0')} / ${String(courses.length).padStart(2,'0')}`;
 const list=$('ed-course-list');list.classList.toggle('is-list',state.view==='list');
 list.innerHTML=result.length?result.map(c=>`<article class="ed-course"><a class="ed-course-link" href="sandbox.html?mode=${encodeURIComponent(c.subject)}" aria-label="Khám phá ${escapeHtml(c.title)}"><div class="ed-course-top"><span class="ed-course-no">${c.number} / 06</span><span class="ed-course-level"><i class="ed-level-dot ${c.level}"></i>${escapeHtml(c.level)}</span></div><div class="ed-course-subject">${escapeHtml(c.subject)} / LEARNING PATH</div><h3 class="ed-course-name">${escapeHtml(c.title)}</h3><p class="ed-course-desc">${escapeHtml(c.desc)}</p><div class="ed-course-bottom"><span>${c.lessons} BÀI HỌC</span><span class="ed-course-cta">Khám phá <span aria-hidden="true">↗</span></span></div></a></article>`).join(''):'<p class="ed-empty">Không có khóa học phù hợp.<small>Hãy thử thay đổi môn học hoặc cấp độ.</small></p>';
 updateLabels();
}
function closeMenus(except){document.querySelectorAll('.ed-filter').forEach(f=>{if(f===except)return;const b=f.querySelector('.ed-filter-trigger'),m=f.querySelector('.ed-filter-menu');m.hidden=true;b.setAttribute('aria-expanded','false');});}
document.querySelectorAll('.ed-filter').forEach(f=>{
 const b=f.querySelector('.ed-filter-trigger'),m=f.querySelector('.ed-filter-menu');
 b.addEventListener('click',()=>{const shouldOpen=m.hidden;closeMenus(f);m.hidden=!shouldOpen;b.setAttribute('aria-expanded',String(shouldOpen));});
 m.querySelectorAll('input[type=checkbox]').forEach(input=>input.addEventListener('change',()=>{const key=input.dataset.subject!==undefined?'subject':'level';const val=input.dataset[key];input.checked?state[key].add(val):state[key].delete(val);draw();}));
 m.querySelector('[data-clear]').addEventListener('click',()=>{const key=f.dataset.filter;state[key].clear();m.querySelectorAll('input').forEach(i=>i.checked=false);draw();});
});
document.addEventListener('pointerdown',e=>{if(!e.target.closest('.ed-filter'))closeMenus();});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){closeMenus();const active=document.activeElement;if(active&&active.matches('.ed-option input'))active.closest('.ed-filter').querySelector('.ed-filter-trigger').focus();}});
document.querySelectorAll('[data-view]').forEach(btn=>btn.addEventListener('click',()=>{state.view=btn.dataset.view;document.querySelectorAll('[data-view]').forEach(b=>{const active=b===btn;b.classList.toggle('is-active',active);b.setAttribute('aria-pressed',String(active));});draw();}));
draw();
})();