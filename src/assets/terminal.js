// MEX only reads the chapter links in this document. It never executes user input.
(() => {
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const shell = $('#console'), form = $('.mex-input'), input = $('#command');
  const log = $('.shell-log'), home = [...log.children].map(n => n.cloneNode(true));
  const normalize = x => x.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
  const old = new Map(Object.entries({xinx:'zeox', zix:'mirox', zixen:'mirox', zintro:'zina', 'x search':'xearch', 'z internet':'zina', 'xalphyn xino':'name', 'xalphyn':'whoami', 'llm':'xilo', 'terminal':'mex', 'assistant':'xino'}));
  const chapters = $$('.chapter-set'), topics = $$('.chapter-topics a[href^="#group-"]');
  const entries = $$('[data-subject]').map(link => {
    const {subject:key, alias, description:summary, title} = link.dataset;
    const label = link.querySelector('strong').textContent;
    const note = link.querySelector('span').textContent;
    const terms = [key, label, alias, note, title, summary, ...[...old].filter(p=>p[1]===key).map(p=>p[0])];
    return {key, label, summary, note, aliases:alias.split(' '), url:link.href, link, text:normalize(terms.join(' '))};
  });
  const index = new Map(entries.map(e=>[e.key,e]));
  function resolve(q) {
    const k = normalize(q);
    return index.get(old.get(k) || k.replaceAll(' ','-')) || entries.find(e=>normalize(e.label)===k) || entries.find(e=>e.aliases.includes(k));
  }
  function find(q) {
    const words = normalize(q).split(' '), first = resolve(q);
    return entries.filter(e=>e===first || words.every(w=>e.text.includes(w)))
      .sort((a,b)=>Number(b===first)-Number(a===first));
  }
  const filter = $('.chapter-filter input'), jump = $('.chapter-topics select');
  function highlight(id) {
    for (const link of topics) {
      if (link.hash==='#'+id) link.setAttribute('aria-current','location');
      else link.removeAttribute('aria-current');
    }
  }
  function activeGroup() {
    const visible = chapters.filter(c=>!c.hidden);
    const group = visible.filter(c=>c.getBoundingClientRect().top < innerHeight*.32).at(-1);
    highlight((group||visible[0])?.id);
  }
  function narrow() {
    const found = new Set(find(filter.value));
    for (const e of entries) e.link.hidden = !found.has(e);
    let count=0;
    chapters.forEach((group,i)=>{
      const n=group.querySelectorAll('[data-subject]:not([hidden])').length;
      topics[i].querySelector('small').textContent=n;
      group.hidden=topics[i].hidden=jump.options[i+1].hidden=!n;
      jump.options[i+1].disabled=!n;
      if(n)count++;
    });
    jump.hidden=!count;
    jump.value='';
    $('#chapter-count').textContent=found.size+' chapter'+(found.size===1?'':'s')+(count?' in '+count+' collection'+(count===1?'':'s'):'');
    $('.no-chapters').hidden=!!found.size;
    activeGroup();
  }
  filter.addEventListener('input',narrow);
  filter.addEventListener('keydown',e=>{
    if(e.key==='Enter' && normalize(filter.value))find(filter.value)[0]?.link.click();
  });
  $('#all-chapters').onclick=()=>{filter.value='';narrow();filter.focus()};
  jump.onchange=()=>{if(jump.value)location.hash=jump.value;jump.value=''};
  $('.chapter-filter').hidden=false;
  let frame=0;
  document.addEventListener('scroll',()=>{
    if(!frame) frame=requestAnimationFrame(()=>{activeGroup();frame=0});
  },{passive:true});
  const params=new URLSearchParams(location.search);
  filter.value=(params.get('q')||'').slice(0,100);
  narrow();
  function node(tag, text='', cls='', parent=log) {
    const el=document.createElement(tag);
    el.className=cls;el.textContent=text;parent.append(el);
    return el;
  }
  function link(href,label,parent=log,cls='mex-read') {
    const a=node('a',label,cls,parent);a.href=href;return a;
  }
  function row(note,key,custom) {
    const entry=index.get(key);
    const item=link(entry.url,'',log,'mex-row');
    node('span',note,'',item);node('strong',custom||entry.label,'',item);
  }
  const views={
    status:[['Setup','zeox'],['Main PC','max'],['Screens','displays','2 LED displays'],['Laptop','laptop','≈128 GB RAM · 10 TB'],['Backup','laptop','Spare laptop'],['Journal','tablet'],['Music','phone','Phone']],
    stack:[['OS','nova'],['Kernel','mirox'],['Terminal','mex'],['Language','vexa'],['Browser','zina'],['Search','xearch'],['AI','xino']],
    versions:[['01 · First','neo'],['02 · Revision','gemma'],['03 · Final','vexa'],['Overview','language','Language history'],['Exceptions','machine-code','Assembly & binary']],
    agents:[['Assistant','xino'],['Models','xilo'],['Tasks','agents','Background agents'],['Runs on','nova'],['Main PC','max']]
  };
  const commands = new Map(Object.entries({whoami:'Character profile', status:'Hardware',stack:'System and tools',versions:'Language history',agents:'Local AI',map:'Collections',ls:'List all chapters',book:'Read offline','cat nova':'Preview a chapter','open nova':'Read a chapter','find web':'Search chapters',clear:'Clear history'}));
  const shortcuts = $$('.mex-shortcuts button');
  function showHelp(){
    node('p','Tap a command or type it below. Use ↑ and ↓ to recall commands.','mex-hint');
    for (const [key,detail] of commands) {
      const btn=node('button','','mex-row');
      btn.dataset.run=key;
      node('strong',key,'',btn);node('span',detail,'',btn);
    }
  }
  function results(matches){
    if(!matches.length){
      node('p','No matching chapter. Try “find computer” or “help”.');
      link('#index','Browse chapters →');return;
    }
    for(const e of matches) {
      const a=link(e.url,'',log,'mex-row');
      node('strong',e.label,'',a);node('span',e.note,'',a);
    }
  }
  const past=[];
  let cursor=0,draft='';
  function run(raw){
    const value=raw.trim().replace(/^\$\s*/,'').replace(/\s+/g,' ').slice(0,80);
    if(!value){input.focus();return}
    const [verb,...args]=value.toLowerCase().split(' ');
    const word=args.join(' ');
    const key=({neofetch:'status',tree:'map','?':'help',search:'find',man:'cat',aliases:'help'})[verb];
    const cmd=typeof key==='string'?key:verb;
    const target=resolve(['cat','open'].includes(cmd)?word:value);
    if(cmd==='open' && target){location.assign(target.url);return}
    log.replaceChildren();
    if(cmd==='clear'){
      past.length=0;
      node('p','History cleared. Choose a command below or type help.','mex-hint');
    } else {
      if(past.at(-1)!==value)past.push(value);
      if(past.length>40)past.shift();
      if(cmd==='whoami')log.append(...home.map(el=>el.cloneNode(true)));
      else {
        const isTopic = target && !Object.hasOwn(views,cmd) && !['map','book','find','ls','help'].includes(cmd);
        const label = isTopic?'cat '+target.key:(cmd==='find'?'find '+word:cmd);
        node('div','$ '+label,'mex-command');
        if(Object.hasOwn(views,cmd)){
          for(const parts of views[cmd])row(...parts);
          if(cmd==='agents')node('p','Voice or text in. Task reports back to XALPHYN.','mex-hint');
        }else if(cmd==='help')showHelp();
        else if(cmd==='ls')results(entries);
        else if(cmd==='find')word?results(find(word)):node('p','Add a search term after find. Try “find web”.');
        else if(cmd==='map'){
          for(const a of topics){
            const item=link(a.hash,a.childNodes[1].textContent,log,'mex-row');
            item.onclick=()=>{filter.value='';narrow()};
          }
        }else if(cmd==='book'){
          node('p','The persona and all '+entries.length+' chapters in a single EPUB.');
          link('#offline','Read offline →');
        }else if(target){
          node('p',target.summary);
          link(target.url,'Read '+target.label+' →');
        }else results(find(word||value));
      }
    }
    cursor=past.length;draft=input.value='';
    for(const btn of shortcuts)btn.setAttribute('aria-pressed',String(cmd===btn.dataset.run));
    log.scrollTop=0;
    if(!matchMedia('(prefers-reduced-motion: reduce)').matches && log.animate)
      log.animate([{opacity:.35,transform:'translateY(3px)'},{opacity:1,transform:'none'}],{duration:185,easing:'ease-out'});
  }
  form.onsubmit=e=>{e.preventDefault();run(input.value);input.focus({preventScroll:true})};
  input.onkeydown=e=>{
    if(e.key==='ArrowUp'||e.key==='ArrowDown'){
      e.preventDefault();
      if(cursor===past.length)draft=input.value;
      cursor=Math.min(past.length,Math.max(0,cursor+(e.key==='ArrowUp'?-1:1)));
      input.value=past[cursor]??draft;
    }else if(e.key==='Escape'){input.value='';input.blur()}
    else if(e.key==='Tab'&&!e.shiftKey && input.value.trim()){
      const s=input.value.toLowerCase();
      const matches=[...new Set([...commands.keys(),...index.keys(),'help'])].filter(k=>k.startsWith(s));
      if(matches.length===1&&s!==matches[0]){e.preventDefault();input.value=matches[0]}
    }
  };
  shell.onclick=e=>{
    const button=e.target.closest('[data-run]');
    if(button){const wasHelp=log.contains(button);run(button.dataset.run);if(wasHelp)log.focus({preventScroll:true})}
  };
  for(const el of shell.querySelectorAll('[hidden]'))el.hidden=false;
  const cmd=(params.get('cmd')||'').toLowerCase(),entry=resolve(params.get('entry')||'');
  run(entry?'cat '+entry.key:([...commands.keys(),'help','tree','neofetch'].includes(cmd)&&!cmd.includes(' ')?cmd:'whoami'));
})();
