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
  function run(raw) {
    const value = raw.trim().replace(/\s+/g, ' ');
    if (!value) { input.focus(); return; }
    const [verb, ...words] = value.toLowerCase().split(' ');
    const name = words.join(' ');
    if (verb === 'clear') {
      log.replaceChildren();
      history.length = 0;
    } else {
      if (history.at(-1) !== value) history.push(value);
      if (history.length > 40) history.shift();
      line('xalphyn@xinx ~ $ ' + value, 'cmdline');
      if (verb === 'help' || verb === '?') {
        line('ls           List articles\nstatus       Setup overview\nwhoami       Character profile\ncat max      Preview a subject\nopen nova    Read an article\nfind browser Search the index\nclear        Clear output and history\n↑ / ↓        Recall commands');
      } else if (verb === 'status' || verb === 'neofetch') log.append(report.cloneNode(true));
      else if (verb === 'ls') list(entries);
      else if (verb === 'find' || verb === 'search') {
        if (!name) line('Try find browser or find kernel.');
        else list(entries.filter(e => [e.label,e.note,e.summary,...e.names].join(' ').toLowerCase().includes(name)));
      } else if (verb === 'whoami') {
        line('XALPHYN XINO · he/him · 15 · 180 cm\nDigital pronouns   HTTP/HTTPS\nFavorite artist    NAVJAXX');
        article({url:'/persona/'},line(''),'Full fictional profile →');
      } else {
        const target = ['cat','open','man'].includes(verb) ? name : value.toLowerCase();
        const item = entries.find(e => e.names.includes(target) || e.title === target);
        if (!item) line('Unknown entry. Type ls to see the index or help for commands.');
        else if (verb === 'open') { location.assign(item.url); return; }
        else {
          line(item.summary);
          article(item, line(''), 'Read ' + item.label + ' →');
        }
      }
    }
    while (log.children.length > 100) log.firstElementChild.remove();
    log.scrollTop = log.scrollHeight;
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
})();
