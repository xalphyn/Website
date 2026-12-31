"""Rendering helpers for the monochrome public archive."""
from html import escape as h, unescape
from pathlib import Path
import re, json


root=Path(__file__).parent
config=json.loads((root/'site.config.json').read_text())
sbw=config['sbw_site_url']
bio=(root/'src/bio.txt').read_text().strip().splitlines()
avatar='/assets/xalphyn-pfp.webp'

archive='the-complete-story-of-xalphyn-and-synthbeatswaves'
accounts={i['name']:i['url'] for i in config['socials']}
invitations=[p['discord_invite'] for p in config['communities']]
paths={
 'person':'<circle cx="12" cy="7.5" r="4"/><path d="M4.5 21v-1a7.5 6 0 0 1 15 0v1"/>',
 'book':'<path d="M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14"/>',
 'mail':'<rect x="2" y="4.5" width="20" height="15" rx="3"/><path d="m3 6 9 7 9-7"/>',
 'search':'<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/>',
 'menu':'<path d="M2 7h20M2 16h20"/>',
 'close':'<path d="m5 5 14 14M5 19 19 5"/>',
 'copy':'<rect x="8" y="8" width="13" height="13" rx="3"/><path d="M15 5V4a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h1"/>',
 'arrow':'<path d="m5 12h14m-6-6 6 6-6 6"/>',
 'out':'<path d="M5 19 19 5M6 5h13v13"/>',
 'globe':'<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/>',
 'discord':'<path fill="currentColor" stroke="none" d="M20.25 4.4a19.1 19.1 0 0 0-4.7-1.46l-.58 1.22a17 17 0 0 0-5.94 0l-.58-1.22a19.1 19.1 0 0 0-4.7 1.46A19 19 0 0 0 .3 17.3a19.5 19.5 0 0 0 5.8 3l1.25-1.9-1.86-.94.46-.36a13.8 13.8 0 0 0 12.1 0l.46.36-1.86.94 1.25 1.9a19.5 19.5 0 0 0 5.8-3 19 19 0 0 0-3.45-12.9ZM8.2 14.9c-1.12 0-2-1.09-2-2.4s.88-2.4 2-2.4 2.03 1.09 2 2.4c0 1.31-.88 2.4-2 2.4Zm7.6 0c-1.12 0-2-1.09-2-2.4s.88-2.4 2-2.4 2.03 1.09 2 2.4c0 1.31-.88 2.4-2 2.4Z"/>',
 'linktree':'<path stroke-width="3" d="M12 2v12M3 10h18M5 4l14 12M19 4 5 16M12 17v6"/>',
 'link':'<path d="m10 14 4-4m-7 2-2 2a4 4 0 0 0 5.65 5.65l3-3a4 4 0 0 0 .35-5M17 12l2-2a4 4 0 0 0-5.65-5.65l-3 3a4 4 0 0 0-.35 5"/>',
 'clock':'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 'note':'<path d="M9 17V5l11-2v12M9 9l11-2"/><ellipse cx="5.8" cy="17.6" rx="3.2" ry="2.6"/><ellipse cx="16.8" cy="15.6" rx="3.2" ry="2.6"/>',
 'mark':'<path d="M6 3h12v18l-6-4-6 4Z"/>',
 'type':'<path d="M5 7V4h14v3m-7-3v16m-4 0h8"/>',
 'wave':'<path stroke-width="2" d="M2 10v4m4-7v10m4-15v20m4-16v12m4-10v8m4-6v4"/>',
}
def icon(k):
    return f'<svg class="icon {k}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">{paths[k]}</svg>'
def ext(url):
    return ' target="_blank" rel="noopener noreferrer"' if url.startswith('https://') else ''
def a(url,label,cls='',symbol=''):
    return f'<a href="{h(url)}" class="{cls}"{ext(url)}>{icon(symbol) if symbol else ""}{h(label)}</a>'
def article_url(key):
    return '/articles/'+key+'/'
def resolve(key):
    if key.startswith(('/','https://','#')):return key
    if key.startswith('sbw/'):return sbw+key[3:]
    if key.startswith('song/'):return sbw+'/music/'+key[5:]+'/'
    return {'history':article_url(archive),'discord-music':invitations[0],'discord-hub':invitations[1],
        'boost':config['bass_playlist'],'ngl':config['ngl_url'],**accounts}.get(key,article_url(key))
def fmt(s):
    s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',lambda m:a(resolve(unescape(m[2])),unescape(m[1])),h(s))
    return re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',s)
def plain(s):
    return ' '.join(unescape(re.sub('<[^>]+>',' ',s)).split())
def slugify(s):
    return re.sub('[^a-z0-9]+','-',s.lower()).strip('-')
def profile_links(names):
    out=''
    for name in names:
        item=next(x for x in config['socials'] if x['name']==name)
        logo=item['icon']
        sym=icon(logo) if logo in ('discord','linktree') else f'<img class="social-icon" src="/assets/icons/{logo}.svg" width="22" height="22" alt="">'
        out+=f'<a href="{h(item["url"])}" class="network" aria-label="{h(name)}" title="{h(name)}"{ext(item["url"])}>{sym}</a>'
    return out

def destinations():
    def item(label,detail,url):
        return f'<a href="{h(url)}"{ext(url)}><span><strong>{h(label)}</strong><small>{h(detail)}</small></span>{icon("out")}</a>'
    groups=[('Social','Social profiles',''),('Music','Music profiles',''),('Links','Link pages',''),
            ('Directories','Music directories',''),('Earlier profiles','Earlier links','These two handles appeared on the previous website. They are still unconfirmed.')]
    sections=''
    for group,title,note in groups:
        rows=''.join(item(p['name'],p['handle'],p['url']) for p in config['socials'] if p['group']==group)
        if group=='Directories':
            rows=''.join(item(k,'Artist entry' if k=='MusicBrainz artist' else 'Public profile',v) for k,v in config['directories'].items())
        description=f'<p>{note}</p>' if note else ''
        sections+=f'<section class="link-group"><h3>{title}</h3>{description}<div class="destination-list">{rows}</div></section>'
    return sections

def logo():
    return f'<a class="brand" href="/" aria-label="XALPHYN home"><img src="{avatar}" width="44" height="44" alt="">XALPHYN</a>'

def b(action,label,sym,extra=''):
    return f'<button type="button" data-{action} aria-label="{label}" title="{label}" {extra}>{icon(sym)}</button>'
def mast(nav):
    return f"""<header><div class="wrap bar">{logo()}
      <nav id="primary-navigation" aria-label="Main">{nav}</nav>
      <div class="tools">{b('search','Search site','search','aria-haspopup="dialog"')}
      {a('/contact/','Contact','btn small','mail')}
      <button type="button" class="menu-toggle" aria-controls="primary-navigation" aria-expanded="false" aria-label="Open menu">{icon('menu')}{icon('close')}</button></div>
    </div></header>"""
def footer():
    return f"""<footer><div class="wrap">
    <div class="foot"><a href="/profile/" class="foot-name"><img src="/assets/xalphyn-pfp.webp" width="44" height="44" loading="lazy" alt="">XALPHYN</a>
    <div class="socials" id="social-links">{profile_links(['YouTube','Instagram','Threads','Discord','Linktree'])}</div></div>
    <div class="fine"><span>© <span data-year>2026</span> XALPHYN</span>
    <a href="/profile/#links">All profiles</a><a href="{sbw}/">SynthBeatsWaves</a><a href="/communities/#programming-hub">Programming Hub</a><a href="/privacy/">Privacy</a><a href="#main">Back to top</a></div></div></footer>
    <dialog id="finder" aria-label="Search site"><div class="dialogtop">{icon('search')}<input type="search" aria-label="Search site" placeholder="Search the XALPHYN wiki" autocomplete="off">{b("close","Close search","close")}</div><div class="hits"></div></dialog>
    <div class="copy-toast" role="status" aria-live="polite"></div>"""


def read_stories():
    collection={}
    for entry in (root/'src/stories.txt').read_text().strip().split('@@ ')[1:]:
        head,desc,*lines=entry.strip().splitlines()
        slug,cat,title,related=head.split('|')
        assert slug not in collection
        parts=[]
        for line in lines:
            line=line.strip()
            if not line:continue
            if line.startswith('## '):
                text=line[3:]
                parts.append(f'<h2 id="{slugify(text)}">{h(text)}</h2>')
            elif line.startswith('> '):parts.append('<blockquote>'+fmt(line[2:])+'</blockquote>')
            elif line.startswith('!'):parts.append(line)
            else:parts.append('<p>'+fmt(line)+'</p>')
        collection[slug]=dict(slug=slug,cat=cat,title=title,desc=desc,body='\n'.join(parts),related=related.split(','))
    return collection
def read_faq():
    answers=[]
    for line in (root/'src/faq.txt').read_text().splitlines():
        if not line.strip():continue
        if line.startswith('@ '):
            category,key=line[2:].split('|')
        else:
            q,answer=line.split('|')
            answers.append(dict(q=q,a=fmt(answer),topic=category,link=key,id=slugify(q)))
    return answers
faq=read_faq()
stories=read_stories()


def historical():
    original=(root/'src/pages/article-sbw-complete-2026.html').read_text()
    part=original.split('<div class="article-body">')[1].split('<div class="article-links">')[0].strip().rsplit('</div>',1)[0]
    part=re.sub('<section id="(.*?)"><h2>',r'<section><h2 id="\1">',part)
    part=part.replace('<h2>Official attribution','<h2 id="attribution">Official attribution').replace('<h2>Editorial note','<h2 id="note">Editorial note')
    return '<hr><p class="eyebrow">Original feature · November 13, 2026</p>'+part

def figure(img,alt,caption):
    return f'<figure><img src="/assets/{img}.webp" loading="lazy" alt="{h(alt)}"><figcaption>{h(caption)}</figcaption></figure>'
extras={
 '!avatar':figure('xalphyn-pfp','XALPHYN leaning forward in a black top','The profile picture used across the XALPHYN identity.'),
 '!archive':historical(),
 '!inside':'<details class="spoiler" id="inside"><summary>What has he built in the fiction?</summary><div>',
 '!end':'</div></details>',
 '!sbw':figure('sbw','SynthBeatsWaves emblem','SynthBeatsWaves · Music community and label'),
 '!hub':figure('hub','Programming Hub emblem','Programming Hub · Code, Learn, Build, Grow'),
}
def longform(path):
    parts=[]
    for line in (root/path).read_text().splitlines():
        if not line.strip():continue
        if line.startswith('## '):parts.append(f'<h2 id="{slugify(line[3:])}">{h(line[3:])}</h2>')
        elif line.startswith('> '):parts.append('<blockquote>'+fmt(line[2:])+'</blockquote>')
        else:parts.append('<p>'+fmt(line)+'</p>')
    return '\n'.join(parts)
persona=longform('src/persona.txt')

for key,story in stories.items():
    for tag,value in extras.items():story['body']=story['body'].replace(tag,value)
    story['time']=max(1,round(len(plain(story['body']).split())/210))
    for related in story['related']:assert related in stories,related
def reading(slug,title,dek,body,category,related,minutes):
    toc=''.join(a('#'+k,plain(v)) for k,v in re.findall('<h2 id="(.*?)">(.*?)</h2>',body))
    toc=f'<details class="contents"><summary>On this page</summary><div>{toc}</div></details>'
    nextlinks=''.join(a(article_url(k),stories[k]['title']) for k in related)
    if slug not in ('about','persona') and category=='Fiction':
        nextlinks=a('/persona/','The complete persona')+nextlinks
    lead=(root/'src/pages/persona.html').read_text() if slug=='persona' else ''
    return f"""<div class="wrap reading">
      <div class="readhead"><div class="eyebrow">{a('/articles/','Articles')} <span>/</span> {h(category)}</div>
      <h1>{h(title)}</h1><p class="lead">{h(dek)}</p>
      <div class="readmeta"><img src="/assets/xalphyn-pfp.webp" width="34" height="34" alt=""><a href="/profile/">XALPHYN</a><span>{'Nov 2026 · Archived' if slug==archive else 'Dec 2026'}</span><span>{minutes} min read</span></div></div>
      {lead}<div class="readgrid"><aside>
        <div class="actions">{b('mark','Save article on this device','mark','aria-pressed="false"') if slug not in ('about','persona') else ''}{b('copy-page','Copy link','link')}{b('size','Larger text','type','aria-pressed="false"')}</div>
        {toc}</aside>
        <article class="prose">{body}
        <div class="continue"><h2>Further reading</h2>{nextlinks}{a('/articles/','All articles')}</div></article></div></div>"""
def story_html(key):
    v=stories[key]
    return reading(key,v['title'],v['desc'],v['body'],v['cat'],v['related'],v['time'])
def choices(types,placeholder,allow_saved=False):
    buttons=['All']+list(dict.fromkeys(types))+(['Saved'] if allow_saved else [])
    return f"""<div class="filterarea"><label class="find">{icon('search')}<input type="search" autocomplete="off" placeholder="{placeholder}" aria-label="{placeholder}"></label>
    <div class="filters" role="group" aria-label="Filter by topic">{''.join(f'<button type="button" data-filter="{h(t)}" aria-pressed="{str(t=="All").lower()}">{h(t)}</button>' for t in buttons)}</div>
    <div class="count" role="status"></div></div>"""
def index():
    rows=''
    for k,v in stories.items():
        rows+=f"""<div class="entry" data-item="{k}" data-category="{v['cat']}"><a href="{article_url(k)}">
        <span class="eyebrow">{v['cat']}</span><div><h2>{h(v['title'])}</h2><p>{h(v['desc'])}</p></div>
        <small>{v['time']} min read</small></a>{b('mark','Save '+v['title'],'mark','aria-pressed="false"')}</div>"""
    return choices([s['cat'] for s in stories.values()],'Search articles',True)+rows
def faqs():
    out=choices([q['topic'] for q in faq],'Search questions and answers')
    for q in faq:
        label=stories[q['link']]['title'] if q['link'] in stories else ('Full persona' if q['link']=='/persona/' else 'Community links')
        out+=f"""<details data-item="{q['id']}" class="question" id="{q['id']}" data-category="{q['topic']}"><summary>{h(q['q'])}</summary><p>{q['a']}</p>
        <div>{a(resolve(q['link']),label)}{b('permalink','Copy link to this answer','link')}</div></details>"""
    return out
def menu_pages():
    return {
     '{{SOCIALS}}':profile_links(['YouTube','Instagram','Threads','Discord','Linktree']),
     '{{BIO}}':'\n'.join(f'<span>{h(line)}</span>' for line in bio),
     '{{DESTINATIONS}}':destinations(),
     '{{SBW}}':sbw,'{{SBW_CHAT}}':invitations[0],'{{HUB_CHAT}}':invitations[1],
     '{{NGL_URL}}':config['ngl_url'],'{{COPY}}':icon('copy'),'{{PERSON}}':icon('person'),'{{BOOK}}':icon('book'),
     '{{ARROW}}':icon('arrow'),'{{OUT}}':icon('out'),
     '{{INDEX}}':index(),'{{FAQ}}':faqs(),
    }
tokens=menu_pages()
def fragment(page,host):
    slug=page['slug']
    if slug.startswith('articles/'):return story_html(slug.split('/')[1])
    s=(root/'src/pages'/page['src']).read_text()
    if slug=='persona':
        return reading('persona','The XALPHYN Persona','He can lose himself in a screen for hours. Once he notices you, he’s more concerned about whether you have enough room.',persona,'Fiction',['character','private-world','listening','story-world'],max(1,round(len(plain(persona).split())/210)))
    if slug=='about':
        s=s.replace('{{SBW}}',sbw)
        return reading('about','About XALPHYN','A digital identity, a fictional boy and a music project that began with one video in July 2025.',s,'About me',['digital-identity','artist','character','person-behind-xalphyn','plans-2027'],max(1,round(len(plain(s).split())/210)))
    for k,v in tokens.items():s=s.replace(k,v)
    if host:s=s.replace('data-enquiry-form>', 'data-enquiry-form data-netlify-form-host="true">')
    assert '{{' not in s
    return s
def make_pages(base):
    base=[p for p in base if not p['slug'].startswith('articles/')]
    return base+[dict(slug=article_url(k).strip('/'),title=v['title']+' | XALPHYN',description=v['desc']) for k,v in stories.items()]
def search_data(pages):
    rows=[]
    for p in pages:
        if p.get('noindex'):continue
        k=p['slug']
        story=stories.get(k.split('/')[-1])
        link='/'+k+'/' if k else '/'
        if story:
            body=plain(re.sub(r'<details class="spoiler".*?</details>', '', story['body'], flags=re.S))
            rows.append([link,story['title'],story['cat'],story['desc']+' '+body])
        else:
            body=p['description']
            if k=='persona':body+=' '+plain(persona)+' '+plain((root/'src/pages/persona.html').read_text())
            if k=='profile':body+=' '+plain(destinations())+' My Existence is My Silent Era Alone by Choice Introvert Alpha OverThinker 5-Teen'
            if k=='about':body+=' '+plain((root/'src/pages/about.html').read_text())
            rows.append([link,p['title'].split(' | ')[0],'Page',body])
    for q in faq:rows.append(['/qa/#'+q['id'],q['q'],'FAQ',plain(q['a'])])
    return json.dumps(rows,ensure_ascii=False)
