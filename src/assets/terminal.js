// Reader for the local XVERSE index. Only the links rendered by the builder are navigable.
(() => {
  const shell = document.getElementById('console');
  if (!shell) return;
  const form = shell.querySelector('form'), input = form.querySelector('input');
  const log = shell.querySelector('[role=log]'), samples = shell.querySelector('.samples');
  const entries = [...document.querySelectorAll('[data-subject]')].map(link => ({
    key: link.dataset.subject, label: link.querySelector('strong').textContent,
    summary: link.dataset.description, note: link.querySelector('span').textContent,
    names: [link.dataset.subject, ...link.dataset.alias.split(' ')], url: link.href,
    title: link.querySelector('strong').textContent.toLowerCase()
  }));
  const history = [];
  let pointer = 0, draft = '';
  const report = log.querySelector('.report').cloneNode(true);
  function line(text, style = '') {
    const el = document.createElement('div');
    el.className = style;
    el.textContent = text;
    log.append(el);
    return el;
  }
  function article(entry, into, title = entry.label) {
    const a = document.createElement('a');
    a.href = entry.url; a.textContent = title;
    into.append(a);
  }
  function list(all) {
    const box = line('', 'result-links');
    for (const entry of all) article(entry, box);
    if (!all.length) box.textContent = 'No entries found. Try ls for a list of names.';
  }
  const subjects = new Map(entries.map(e => [e.key,e]));
  const previous = {xinx:'zeox',zix:'mirox',zixen:'mirox'};
  // Select a subject from the static chapter index. Never resolve user input as a URL.
  function resolve(name) {
    if (Object.hasOwn(previous,name)) return subjects.get(previous[name]);
    return subjects.get(name) || entries.find(e => e.names.includes(name) || e.title===name);
  }
  const views = {
    status: [
      ['Setup','zeox',' / ','max'], ['Displays','displays'], ['Linked','laptop',' · ~128 GB / 10 TB'], ['Backup','Stored laptop'],
      ['Mobile','tablet',' + ','phone'], ['System','nova',' / ','mirox'], ['Terminal','mex']
    ],
    stack: [
      ['PC','max',' in ','zeox'], ['Kernel','mirox'], ['OS','nova'], ['Terminal','mex'],
      ['Web','zina',' + ','xearch'], ['Tools','vexa',' · ','everyday-tools'], ['Local AI','xilo',' → ','xino']
    ],
    versions: [
      ['01','neo','    First version'], ['02','gemma','  Debugging'], ['03','vexa','   Final version'],
      ['Built','zina',' + ','xearch'], ['OS / core','machine-code'], ['Read','language',' →']
    ],
    agents: [
      ['Input','xino',' · voice or text'], ['Models','xilo',' · local'], ['Tasks','agents'],
      ['Reports','xino',' → XALPHYN'], ['System','nova'], ['Read','whoami',' →']
    ]
  };
  const quick = ['whoami','ls','map','book','help',...Object.keys(views)];
  function show(rows) {
    const box = line('', 'report');
    for (const [label,...parts] of rows) {
      if (box.childNodes.length) box.append(document.createElement('br'));
      box.append(label.padEnd(10,' '));
      for (const item of parts) {
        if (item==='laptop') article(subjects.get(item),box,'Laptop');
        else if (subjects.has(item)) article(subjects.get(item),box);
        else box.append(item);
      }
    }
  }
  function run(raw) {
    const value = raw.trim().replace(/^\$\s*/, '').replace(/\s+/g, ' ');
    if (!value) { input.focus(); return; }
    const [verb, ...words] = value.toLowerCase().split(' ');
    const name = words.join(' ');
    if (verb === 'clear') {
      log.replaceChildren();
      history.length = 0;
    } else {
      if (history.at(-1) !== value) history.push(value);
      if (history.length > 40) history.shift();
      const command = line('xalphyn@max ~ $ ' + (verb==='whoami'?'WHOAMI':value), 'cmdline');
      if (verb === 'help' || verb === '?') {
        line('whoami      Character profile\nstatus      Setup and devices\nstack       System and software\nversions    NEO to VEXA\nagents      XINO and XILO\nls          All subjects\nmap         Chapter groups\nbook        Offline edition\ncat max     Preview a subject\nopen nova   Read an article\nfind web    Search the index\nclear       Clear this session\n↑ / ↓       Recall commands');
      } else if (verb === 'neofetch') show(views.status);
      else if (Object.hasOwn(views,verb)) show(views[verb]);
      else if (verb === 'ls') list(entries);
      else if (verb === 'map' || verb === 'tree') {
        const links = line('', 'result-links');
        for (const link of document.querySelectorAll('.world-jump a')) links.append(link.cloneNode(true));
        article(subjects.get('one-search'),line(''), 'One search through XVERSE →');
      } else if (verb === 'book') {
        article({url:'#offline'},line(''), 'Read offline · XVERSE.epub →');
      }
      else if (verb === 'find' || verb === 'search') {
        if (!name) line('Try find browser or find kernel.');
        else list(entries.filter(e => [e.label,e.note,e.summary,...e.names].join(' ').toLowerCase().includes(name)));
      } else if (verb === 'whoami') {
        log.append(report.cloneNode(true));
      } else {
        const target = ['cat','open','man'].includes(verb) ? name : value.toLowerCase();
        const item = resolve(target);
        if (!item) line('Unknown entry. Type ls to see the index or help for commands.');
        else if (verb === 'open') { location.assign(item.url); return; }
        else {
          line(item.summary);
          article(item, line(''), 'Read ' + item.label + ' →');
        }
      }
      while (log.children.length > 100) log.firstElementChild.remove();
      // Keep the top of long results in view on a phone.
      log.scrollTop += command.getBoundingClientRect().top - log.getBoundingClientRect().top - 16;
    }
    pointer = history.length; draft = ''; input.value = '';
  }
  form.addEventListener('submit', e => {
    e.preventDefault(); run(input.value); input.focus({preventScroll:true});
  });
  input.addEventListener('keydown', e => {
    if (e.isComposing || !['ArrowUp','ArrowDown'].includes(e.key)) return;
    e.preventDefault();
    if (pointer === history.length) draft = input.value;
    pointer = Math.max(0, Math.min(history.length, pointer + (e.key === 'ArrowUp' ? -1 : 1)));
    input.value = history[pointer] ?? draft;
    input.setSelectionRange(input.value.length,input.value.length);
  });
  for (const btn of samples.querySelectorAll('button')) btn.addEventListener('click', () => run(btn.textContent));
  form.hidden = samples.hidden = false;
  const params = new URLSearchParams(location.search);
  const cmd = (params.get('cmd') || '').toLowerCase();
  const subject = params.get('entry');
  const entry = subject && resolve(subject.toLowerCase());
  if (entry || quick.includes(cmd)) {
    log.replaceChildren();
    run(entry ? 'cat ' + entry.key : cmd);
  }
})();
