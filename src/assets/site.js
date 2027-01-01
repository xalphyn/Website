(() => {
  document.documentElement.classList.add('js-enabled');
  const $ = (s, p = document) => p.querySelector(s);
  const year = $('[data-year]');
  if (year) year.textContent = String(new Date().getFullYear());

  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const reveals = document.querySelectorAll('.world-part,.world-gate,.paths>div,.home-story,.reading-list,.update-note,.duo,.projects>section,.link-group,.writing-entry,.continue');
  reveals.forEach(el=>el.setAttribute('data-reveal',''));
  if (!reduced && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(({target,isIntersecting}) => {
        if (isIntersecting) { target.classList.add('in-view'); observer.unobserve(target); }
      });
    }, { threshold: .07, rootMargin: '0px 0px -30px 0px' });
    reveals.forEach((el, i) => { el.style.setProperty('--reveal-delay', `${Math.min(i % 4, 3) * 75}ms`); observer.observe(el); });
  } else reveals.forEach(el => el.classList.add('in-view'));

  const toggle = $('.menu-toggle');
  const menu = $('#primary-navigation');
  const close = () => { if (!toggle || !menu) return; toggle.setAttribute('aria-expanded','false'); toggle.setAttribute('aria-label','Open menu'); menu.classList.remove('is-open'); };
  if (toggle && menu) {
    toggle.addEventListener('click', () => {
      const opened = toggle.getAttribute('aria-expanded') !== 'true';
      toggle.setAttribute('aria-expanded', String(opened));
      toggle.setAttribute('aria-label', opened ? 'Close menu' : 'Open menu');
      menu.classList.toggle('is-open', opened);
    });
    menu.addEventListener('click', e => { if (e.target.closest('a')) close(); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
    window.addEventListener('resize', () => { if (innerWidth > 1050) close(); }, { passive: true });
  }

  const toast = $('.copy-toast');
  const showToast = text => { if (!toast) return; toast.textContent=text; toast.classList.add('show'); clearTimeout(showToast.timeout); showToast.timeout=setTimeout(()=>toast.classList.remove('show'),2600); };
  document.querySelectorAll('[data-copy-page], [data-copy-text], [data-copy-bio]').forEach(button => button.addEventListener('click', async () => {
    const value = button.hasAttribute('data-copy-page') ? location.href :
      button.hasAttribute('data-copy-bio') ? [...document.querySelectorAll('.original-bio span')].map(n=>n.textContent).join('\n') :
      button.getAttribute('data-copy-text');
    if (!value) return;
    document.querySelector('.manual-copy')?.remove();
    try {
      if (!navigator.clipboard?.writeText) throw new Error('Clipboard unavailable');
      await navigator.clipboard.writeText(value);
      showToast(button.hasAttribute('data-copy-bio')?'Bio copied':'Copied to clipboard');
      const status = button.parentElement?.querySelector('[data-copy-feedback]') || document.querySelector('[data-copy-feedback]');
      if (status) status.textContent = 'Copied to clipboard.';
    } catch (_) {
      const box = document.createElement('div');
      box.className = 'manual-copy';
      const label = document.createElement('label');
      label.htmlFor = 'copy-field';
      label.textContent = 'Automatic copy is unavailable. Select the text and copy it manually.';
      const field = document.createElement('textarea');
      field.id = 'copy-field';
      field.readOnly = true;
      field.rows = value.includes('\n') ? 5 : 2;
      field.value = value;
      const close = document.createElement('button');
      close.type = 'button';
      close.textContent = 'Done';
      close.onclick = () => { box.remove(); button.focus(); };
      box.append(label,field,close);
      button.parentElement.after(box);
      field.focus();
      field.select();
    }
  }));

  const progress = $('.scroll-progress');
  if (progress && !reduced) {
    let scheduled = false;
    const update = () => {
      const height = document.documentElement.scrollHeight - innerHeight;
      progress.style.transform = `scaleX(${height > 0 ? Math.max(0, Math.min(1, scrollY / height)) : 0})`;
      scheduled = false;
    };
    addEventListener('scroll', () => { if (!scheduled) { scheduled = true; requestAnimationFrame(update); } }, { passive: true });
    update();
  }
})();

// A static localhost preview cannot receive contact submissions. Do not claim that it can.
(() => {
  const form = document.querySelector('[data-enquiry-form]');
  if (!form) return;
  const status = form.querySelector('[data-form-feedback]');
  const host = location.hostname.toLowerCase();
  const canUseNetlifyForms = host.endsWith('.netlify.app') || host.endsWith('.netlify.com');
  if(!canUseNetlifyForms && form.dataset.netlifyFormHost !== 'true'){
    const note=document.createElement('p');
    note.className='preview-note';
    note.innerHTML='This preview cannot receive messages. <a href="https://xalphyn.netlify.app/contact/">Use the public contact form</a> to send an enquiry.';
    form.before(note);
    form.querySelector('button[type=submit]').disabled=true;
    form.querySelector('button[type=submit]').textContent='Sending unavailable in preview';
  }
  // Set data-netlify-form-host="true" on the deployed form for a verified custom Netlify domain.
  const configuredCustomHost = form.dataset.netlifyFormHost === 'true';
  form.addEventListener('submit', (event) => {
    if (canUseNetlifyForms || configuredCustomHost) return; // Native form POST processed by Netlify.
    event.preventDefault();
    if (status) status.textContent = 'Enquiry sending becomes available on the Netlify-hosted website. This local/other-host preview cannot collect messages.';
  });
})();

// Search, FAQ permalinks, and on-device reading tools.
(() => {
  const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)];
  const toast=$('.copy-toast');
  let timeout;
  function say(t){
    toast.textContent=t;toast.classList.add('show');
    clearTimeout(timeout);timeout=setTimeout(()=>toast.classList.remove('show'),2500);
  }
  function read(key,fallback){try{return JSON.parse(localStorage.getItem('xp:'+key))??fallback}catch{return fallback}}
  function save(key,val){try{localStorage.setItem('xp:'+key,JSON.stringify(val));return true}catch{return false}}
  const normalize=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f’']/g,'').replace(/[^a-z0-9]+/g,' ').trim();
  const moved={xinx:'zeox',zix:'mirox',zintro:'zina',assistant:'xino',terminal:'mex'};
  const current=read('saved',[]);
  const saved=new Set(Array.isArray(current)?current.map(k=>Object.hasOwn(moved,k)?moved[k]:k):[]),filterInput=$('.find input'),items=all('[data-item]');
  const page=location.pathname,articles=/^\/articles\/?$/.test(page);
  const params=new URLSearchParams(location.search);
  let topic=params.get('topic')||'All',library=null;
  const buttons=all('[data-filter]');
  if(!buttons.some(el=>el.dataset.filter===topic))topic='All';
  const words=s=>normalize(s).split(' ').filter(Boolean);
  function searchIn(text,query){return query.every(w=>text.includes(w)||(w.length>4&&w.endsWith('s')&&text.includes(w.slice(0,-1))))}
  const map=new Map();
  const indexUrl='/assets/search.json'+new URL(document.currentScript.src).search;
  let pending;
  async function getIndex(){
    if(library)return library;
    if(!pending)pending=fetch(indexUrl).then(r=>{if(!r.ok)throw Error();return r.json()}).then(data=>{
      library=data.map(([url,title,type,body])=>{
        const text=normalize([title,type,body].join(' '));
        map.set(url,text);return {url,title,type,text};
      });return library;
    }).catch(()=>{pending=null;return null});
    return pending;
  }
  const titles=new Map(items.map(el=>[el,normalize(el.querySelector('h2')?.textContent||'')]));
  function rank(title,phrase,query){
    if(title===phrase)return 0;
    if(title.startsWith(phrase+' '))return 1;
    if(title.includes(phrase))return 2;
    if(searchIn(title,query))return 3;
    return 4;
  }
  let lastOrder='';
  function apply(){
    if(!filterInput)return;
    const query=words(filterInput.value);let count=0;
    for(const btn of buttons)btn.setAttribute('aria-pressed',btn.dataset.filter===topic);
    for(const el of items){
      const key=el.dataset.item;
      const matchTopic=topic==='All'||(topic==='Saved'?saved.has(key):topic===el.dataset.category);
      const text=(articles&&map.get('/articles/'+key+'/'))||normalize(el.textContent);
      el.hidden=!matchTopic||!searchIn(text,query);
      if(!el.hidden)count++;
    }
    if(articles&&items.length){
      const phrase=query.join(' ');
      if(phrase!==lastOrder){
        const sorted=phrase?[...items].sort((a,b)=>rank(titles.get(a),phrase,query)-rank(titles.get(b),phrase,query)):items;
        const last=items[0].parentElement.querySelector('.endlinks');
        if(last)last.before(...sorted);
        lastOrder=phrase;
      }
    }
    const label=articles?'article':page.startsWith('/writing')?'post':'answer';
    $('.count').textContent=count?count+' '+label+(count===1?'':'s'):(topic==='Saved'&&!saved.size?'No saved articles on this device yet.':'No matches. Try another topic or search term.');
  }
  function change(){
    const url=new URL(location.href);url.hash='';
    if(topic==='All')url.searchParams.delete('topic');else url.searchParams.set('topic',topic);
    if(filterInput.value)url.searchParams.set('q',filterInput.value);else url.searchParams.delete('q');
    history.replaceState(null,'',url);apply();
  }
  if(filterInput){
    filterInput.value=params.get('q')||'';
    filterInput.addEventListener('input',change);
    buttons.forEach(btn=>btn.onclick=()=>{topic=btn.dataset.filter;change()});
    apply();if(articles)getIndex().then(apply);
  }
  for(const btn of all('[data-mark]')){
    const key=btn.closest('[data-item]')?.dataset.item||page.split('/')[2];
    const label=btn.title;
    function reflect(){
      btn.setAttribute('aria-pressed',saved.has(key));btn.title=saved.has(key)?'Remove bookmark':label;btn.setAttribute('aria-label',btn.title);
    }
    btn.onclick=()=>{
      if(saved.has(key))saved.delete(key);else saved.add(key);
      const ok=save('saved',[...saved]);reflect();apply();
      say(ok?(saved.has(key)?'Saved to Articles on this device':'Bookmark removed'):'Storage unavailable. Change applies to this page only.');
    };reflect();
  }
  if($('.prose')){
    const btn=$('[data-size]');
    function size(big){$('.prose').classList.toggle('bigger',big);btn.setAttribute('aria-pressed',big);btn.title=big?'Standard text':'Larger text';btn.setAttribute('aria-label',btn.title)}
    size(read('large',false));btn.onclick=()=>{const big=!$('.prose').classList.contains('bigger');size(big);save('large',big)};
    const contents=$('.contents'),links=all('.contents a');
    if(contents && innerWidth>990)contents.open=true;
    links.forEach(a=>a.onclick=()=>{if(innerWidth<=990)contents.open=false});
    function highlight(){
      const current=links.filter(a=>document.getElementById(a.hash.slice(1))?.getBoundingClientRect().top<innerHeight*.33).at(-1);
      links.forEach(a=>{if(a===current)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});
    }
    window.addEventListener('scroll',highlight,{passive:true});highlight();
  }
  function deepLink(){
    const oldQuestion={
      'how-do-xinx-nova-and-xverse-fit-together':'how-do-zeox-nova-and-xverse-fit-together',
      'what-is-the-full-name-of-zix':'what-is-the-name-of-the-kernel',
      'is-zix-another-operating-system':'how-does-mirox-fit-into-nova'
    };
    const prior=location.hash.slice(1);
    if(page.startsWith('/qa/') && Object.hasOwn(oldQuestion,prior)){
      history.replaceState(null,'',page+location.search+'#'+oldQuestion[prior]);
    }
    const el=document.getElementById(location.hash.slice(1));if(!el)return;
    if(el.classList.contains('question')){
      if(el.hidden){topic='All';filterInput.value='';apply()}
      el.open=true;
    }
    if(el.matches('.writing-entry') && el.hidden){
      topic='All';filterInput.value='';apply();el.scrollIntoView();
    }
    if(el.matches('details.spoiler'))el.open=true;
    if(el.matches('.question,.prose h2,.prose details'))requestAnimationFrame(()=>el.scrollIntoView());
  }
  window.addEventListener('hashchange',deepLink);deepLink();
  for(const btn of all('[data-permalink]'))btn.onclick=async()=>{
    const url=location.origin+location.pathname+'#'+btn.closest('details').id;
    try{await navigator.clipboard.writeText(url);say('Answer link copied')}catch{location.href=url;say('Link ready in the address bar')}
  };
  const finder=$('#finder'),field=$('#finder input'),hits=$('.hits');
  function showResults(){
    if(!library)return;
    const query=words(field.value),phrase=query.join(' ');
    const score=r=>rank(normalize(r.title),phrase,query)+(r.text.includes(phrase)?0:0.5);
    let rows=query.length?library.filter(r=>searchIn(r.text,query)).sort((a,b)=>score(a)-score(b)):library.filter(r=>['/profile/','/xverse/','/writing/','/articles/three-channels/','/articles/character-ai/','/articles/plans-2027/','/persona/','/qa/','/communities/'].includes(r.url));
    hits.replaceChildren();
    for(const r of rows){
      const a=document.createElement('a'),tag=document.createElement('small');
      a.href=r.url;a.textContent=r.title;tag.textContent=r.type;a.append(tag);a.onclick=()=>finder.close();hits.append(a);
    }
    if(!rows.length)hits.innerHTML='<p>No results. Try a name, a community or a topic.</p>';
    hits.scrollTop=0;
  }
  async function open(){
    finder.showModal();field.focus();field.select();
    hits.innerHTML='<p>Searching the archive…</p>';
    if(await getIndex())showResults();else hits.innerHTML='<p>Search is unavailable. <a href="/articles/">Open articles</a></p>';
  }
  $('[data-search]').onclick=()=>{
    const toggle=$('.menu-toggle');
    if(toggle?.getAttribute('aria-expanded')==='true')toggle.click();
    open();
  };
  field.oninput=showResults;
  field.onkeydown=e=>{if(e.key==='Enter')hits.querySelector('a')?.click();if(e.key==='ArrowDown')hits.querySelector('a')?.focus()};
  document.addEventListener('keydown',e=>{
    if(e.key==='/'&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&!e.target.matches('input,textarea,select')&&!$('dialog[open]')){e.preventDefault();open()}
  });
  all('dialog').forEach(d=>{
    d.querySelector('[data-close]').onclick=()=>d.close();
    d.addEventListener('click',e=>{if(e.target===d)d.close()});
  });
})();


(() => {
  const bio = document.querySelector('[data-bio-switch]');
  if(bio)bio.onclick=()=>{
    const plain=bio.getAttribute('aria-pressed')!=='true';
    bio.setAttribute('aria-pressed', String(plain));
    bio.textContent=plain?'Original lettering':'Plain text';
    document.querySelector('.original-bio').hidden=plain;
    document.querySelector('.plain-bio').hidden=!plain;
  };
  const menu=document.querySelector('.menu-toggle');
  if(menu)document.addEventListener('click',e=>{
    if(menu.getAttribute('aria-expanded')==='true'&&!e.target.closest('header'))menu.click()
  });
})();
