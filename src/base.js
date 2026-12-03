
(function(){
 // keep the section when switching language
 document.querySelectorAll('.langs a').forEach(a=>a.addEventListener('click',e=>{if(location.hash){e.preventDefault();location.href=a.getAttribute('href')+location.hash}}));
 // sidebar: open on desktop, close on mobile after choosing
 const d=document.querySelector('nav.side details');
 const mq=matchMedia('(min-width:961px)');const set=()=>{if(mq.matches)d.open=true};set();mq.addEventListener('change',set);
 d.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{if(!mq.matches)d.open=false}));
 // paged reading: show one rubric at a time, routed by #hash
 const pages=[...document.querySelectorAll('main [data-pg]')];if(!pages.length)return;
 document.documentElement.classList.add('paged');
 const main=document.querySelector('main'),lay=document.querySelector('.layout');
 const title=pg=>{const h=pg.querySelector('h2,h3');return h?h.textContent.trim():''};
 const pager=document.createElement('nav');pager.className='pager';main.appendChild(pager);
 const top=document.createElement('div');top.className='pager-top';main.prepend(top);
 const links=[...d.querySelectorAll('a')];
 const lab=main.dataset;
 function show(id,jump){
  let el=id&&document.getElementById(id);let pg=el&&el.closest('[data-pg]');
  if(!pg&&el&&el.matches('section'))pg=el.querySelector('[data-pg]');
  if(!pg){pg=pages[0];el=null}
  pages.forEach(p=>p.classList.toggle('cur',p===pg));
  const i=pages.indexOf(pg),pr=pages[i-1],nx=pages[i+1];
  const a=(p,c,l)=>p?`<a class="${c}" href="#${p.dataset.pg}"><small>${l}</small>${title(p)}</a>`:'';
  pager.innerHTML=a(pr,'pv','← '+lab.prev)+a(nx,'nx',lab.next+' →');
  top.innerHTML=`<span>${i+1} / ${pages.length}</span><span>${pr?`<a href="#${pr.dataset.pg}">← ${lab.prev}</a>`:''}${pr&&nx?' · ':''}${nx?`<a href="#${nx.dataset.pg}">${lab.next} →</a>`:''}</span>`;
  // sidebar state
  const pid=pg.dataset.pg,sid=pid.split('-')[0];
  links.forEach(l=>{const h=l.getAttribute('href').slice(1);l.classList.toggle('on',h===pid||h===sid||(el&&h===el.id));l.parentElement.classList.toggle('open',h===sid)});
  document.title=document.title.split(' · ').pop();if(i>0)document.title=title(pg)+' · '+document.title;
  if(!jump)return;
  const head=!el||el===pg||el.matches('section')||el===pg.querySelector('h2,h3');
  if(head){if(jump==='nav'||scrollY>lay.offsetTop)window.scrollTo({top:lay.offsetTop,behavior:'instant'})}
  else el.scrollIntoView({behavior:'instant'});
 }
 show(location.hash.slice(1),location.hash?'nav':false);
 addEventListener('hashchange',()=>show(location.hash.slice(1),'nav'));
 document.querySelectorAll('a.totop').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();scrollTo(0,0)}));
 // feedback form
 const f=document.querySelector('form.fb');if(!f)return;const st=f.querySelector('.fb-status');
 f.addEventListener('submit',async e=>{e.preventDefault();
  if(!f.getAttribute('action')){st.textContent=f.dataset.off;return}
  if(f.querySelector('.hp input').value)return;
  try{const r=await fetch(f.action,{method:'POST',body:new FormData(f),headers:{Accept:'application/json'}});
   if(r.ok){f.reset();st.textContent=f.dataset.ok}else st.textContent=f.dataset.err}catch(_){st.textContent=f.dataset.err}});
})();
