"""Rendering helpers for the monochrome public archive."""
from html import escape as h, unescape
from pathlib import Path
import re, json


root=Path(__file__).parent
config=json.loads((root/'site.config.json').read_text())
sbw=config['sbw_site_url']
bio=(root/'src/bio.txt').read_text().strip().splitlines()
avatar='/assets/xalphyn-pfp.webp'
chat=config['roleplay']
external={'chat': chat['share'], 'chat-web':chat['web'], 'chat-details':chat['details'],
          **{'channel-'+k.lower():v for k,v in config['sbw_socials'].items()}}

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
 'sun':'<circle cx="12" cy="12" r="4"/><path d="M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2"/>',
 'download':'<path d="M12 3v12m-5-5 5 5 5-5M3 16v5h18v-5"/>',
 'network':'<circle cx="11" cy="11" r="3"/><circle cx="4" cy="4" r="2"/><circle cx="20" cy="5" r="2"/><circle cx="6" cy="20" r="2"/><circle cx="19" cy="18" r="2"/><path d="M5.5 5.5 9 9m4.5 0 5-3M7 18l2.5-4.5m4-.5 4 4"/>',
 'cube':'<path d="m12 2 9 5v10l-9 5-9-5V7zM3 7l9 5 9-5m-9 5v10"/>',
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
        'boost':config['bass_playlist'],'ngl':config['ngl_url'],**accounts,**external}.get(key,article_url(key))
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
    groups=[('Social','Social profiles'),('Writing','Writing & roleplay'),('Music','Music profiles'),
            ('Links','Link pages'),('Directories','Music directories'),('More','More project links')]
    sections=''
    for group,title in groups:
        rows=''.join(item(p['name'],p['handle'],p['url']) for p in config['socials'] if p['group']==group)
        if group=='Directories':
            rows=''.join(item(k,'Artist entry' if k=='MusicBrainz artist' else 'Public profile',v) for k,v in config['directories'].items())
        if group=='More':
            rows=''.join(item(*row) for row in [
                ('Character page','XALPHYN on Character.AI',chat['details']),
                ('Artist profile','SynthBeatsWaves',sbw+'/community/xalphyn/'),
                ('Facebook','Direct profile',config['channel_profiles']['Facebook']),
                ('Website source','GitHub · XALPHYN','https://github.com/xalphyn/Website'),
                ('SBW website source','GitHub · SynthBeatsWaves',config['sbw_socials']['GitHub']+'/Website'),
                ('Medium','About XALPHYN',accounts['Medium']+'/about')])
        sections+=f'<section id="links-{group.lower()}" class="link-group"><h3>{title}</h3><div class="destination-list">{rows}</div></section>'
    return sections

def preloader():
    return f"""<div class="intro-film" hidden aria-hidden="true">
       <div class="intro-emblem"><img src="{avatar}" width="132" height="132" alt="">
        <svg viewBox="0 0 144 144" aria-hidden="true"><circle cx="72" cy="72" r="69" pathLength="100"/><circle cx="72" cy="72" r="65" pathLength="100"/></svg>
       </div>
       <strong>XALPHYN</strong>
       <span>My Existence is My Silent Era</span>
    </div><script>{(root/"src/assets/intro.js").read_text()}</script>"""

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
    <div class="fine"><span>© <span data-year>2027</span> XALPHYN</span>
    <a href="/profile/#links">All profiles</a><a href="/articles/xalphyn/">Overview</a><a href="/book/">Book</a><a href="/map/">Wiki map</a><a href="/xverse/">XVERSE</a><a href="/writing/">Writing</a><a href="{sbw}/">SynthBeatsWaves</a><a href="/communities/#programming-hub">Programming Hub</a><a href="/privacy/">Privacy</a><a href="#main">Back to top</a></div></div></footer>
    <dialog id="finder" aria-label="Search site"><div class="dialogtop">{icon('search')}<input type="search" aria-label="Search site" placeholder="Search the XALPHYN wiki" autocomplete="off">{b("close","Close search","close")}</div><div class="hits"></div></dialog>
    <div class="copy-toast" role="status" aria-live="polite"></div>"""


MOVED={'xinx': 'zeox', 'zix': 'mirox', 'zintro': 'zina', 'assistant': 'xino', 'terminal': 'mex'}
SECTION_ALIASES={'gemma': {'one-language-across-two-versions': 'the-middle-of-the-story',
           'what-the-boy-made-with-it': 'which-kind-of-language',
           'where-a-technical-account-has-to-stop': 'the-route-forward',
           'why-a-second-version-is-revealing': 'a-private-measure-of-progress'},
 'mex': {'a-terminal-for-readers': 'try-the-reader',
         'commands-and-code': 'when-a-command-and-a-request-are-different',
         'the-interface-he-chooses': 'a-place-for-a-line-of-text',
         'the-last-word': 'the-place-he-returns-to',
         'what-comes-out-by-accident': 'the-smallest-question'},
 'mirox': {'following-a-request-back-up': 'two-kinds-of-organization',
           'two-names-for-one-kernel': 'what-the-name-identifies',
           'what-his-fluency-tells-us': 'a-language-close-to-the-machine',
           'where-the-kernel-enters-the-picture': 'several-things-at-once',
           'why-this-detail-matters-to-xalphyn': 'why-he-keeps-going-down'},
 'nova': {'the-ordinary-part-of-an-extraordinary-idea': 'the-satisfaction-of-an-uneventful-day',
          'the-tools-he-reaches-for': 'what-happens-inside-nova',
          'the-work-behind-the-screen': 'what-happens-inside-nova',
          'what-the-writer-has-chosen-to-describe': 'the-exception-to-vexa',
          'where-it-sits': 'the-part-called-mirox'},
 'xearch': {'a-question-before-a-page': 'what-he-wants-from-a-search',
            'a-small-distinction-for-visitors': 'what-visitors-can-search',
            'privacy-during-a-search': 'his-own-search-engine',
            'two-jobs-in-one-familiar-action': 'a-search-that-keeps-going'},
 'xilo': {'a-local-part-of-his-world': 'from-a-family-to-one-request',
          'a-tool-he-made-with-another-tool-he-made': 'two-kinds-of-language',
          'the-organization-of-work': 'work-that-continues-out-of-sight',
          'what-stays-his': 'work-that-continues-out-of-sight',
          'what-the-letters-stand-for': 'the-name-inside-the-name'},
 'xino': {'a-voice-in-a-quiet-room': 'a-voice-in-a-very-quiet-room',
          'the-part-he-can-address': 'a-voice-in-a-very-quiet-room',
          'the-part-that-remains-manual': 'what-he-keeps-for-himself',
          'what-happens-to-the-work': 'what-happens-after-he-asks'},
 'xverse': {'giving-some-work-away': 'what-there-is-to-hear',
            'looking-outward': 'what-there-is-to-hear',
            'the-part-of-home-that-travels': 'the-question-that-leaves-the-room',
            'three-names-at-the-same-desk': 'what-there-is-to-see',
            'when-he-leaves-the-room': 'the-question-that-leaves-the-room'},
 'zeox': {'a-keyboard-he-knows-by-feel': 'three-ways-to-enter-his-work',
          'a-spare-a-tablet-and-a-phone': 'three-ways-to-enter-his-work',
          'built-for-this-machine': 'what-he-built-himself',
          'one-setup-with-two-names': 'start-at-the-desk',
          'the-main-laptop': 'count-the-screens'},
 'zina': {'a-private-person-who-loves-open-software': 'a-closed-window-and-an-open-one',
          'looking-through-the-browser': 'where-the-search-ends-and-the-reading-starts',
          'one-program-among-many': 'the-value-of-the-pair',
          'the-name-and-its-origin': 'two-names-for-one-browser'}}

SECTION_ALIASES['zina'].update({'the-name-and-its-origin':'a-closed-window-and-an-open-one',
                                'two-names-for-one-browser':'following-a-question'})
SECTION_ALIASES['xino']['a-name-he-shares']='the-assistant-on-his-computer'

def read_stories():
    collection={}
    text='\n'.join((root/'src'/file).read_text() for file in ('overview.txt','stories.txt','xverse.txt'))
    # Preserve the supplied version as a separate archival text alongside the maintained article.
    source=(root/'src/encyclopedia.md').read_text().splitlines()
    assert source[0]=='# XALPHYN'
    lines=[]
    for row in source[1:]:
        if row=='|---|---|':continue
        if row.startswith('|'):row=row.rstrip('|')
        if row.startswith('https://'):row='['+row+']('+row+')'
        lines.append(row)
    text+='\n@@ original-encyclopedia|History|XALPHYN · Original encyclopedia article|xalphyn,person-behind-xalphyn,credits,timeline\n'
    text+='The original 24-section text, including the preliminary discography and early project descriptions. The linked edition includes later clarifications.\n'
    text+='!<p class="edition-choice"><a href="/articles/xalphyn/">Current edition →</a> <a href="/downloads/XALPHYN-Encyclopedia.md" download>Original Markdown ↓</a></p>\n'
    text+='\n'.join(lines)
    for entry in text.strip().split('@@ ')[1:]:
        head,desc,*lines=entry.strip().splitlines()
        slug,cat,title,related=head.split('|')
        assert slug not in collection
        parts=[]
        block=''
        for line in lines+['']:
            line=line.strip()
            kind='table' if line.startswith('|') else 'ul' if line.startswith('- ') else ''
            if block!=kind:
                if block:parts.append('</'+block+'>')
                if kind:parts.append('<'+kind+'>')
                block=kind
                first=True
            if kind=='ul':
                parts.append('<li>'+fmt(line[2:])+'</li>')
                continue
            if kind=='table':
                tag='th' if first else 'td'
                parts.append('<tr>'+''.join(f'<{tag}>{fmt(c)}</{tag}>' for c in line[1:].split('|'))+'</tr>')
                first=False
                continue
            if line.startswith('### '):
                parts.append(f'<h3 id="{slugify(line[4:])}">{h(line[4:])}</h3>')
                continue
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
    updates={
        13:('The music archive at the end of December','The video catalog now matches across all three platforms.', 'three-channels'),
        14:('Instagram has caught up','Every video on YouTube is also on Instagram and Threads.', 'three-channels'),
        15:('Credits now','XALPHYN is the artist. SynthBeatsWaves presents the music.', 'credits'),
        17:('Year-end update','The three video collections now match. The next step is to publish each new video on all three platforms together.', 'three-channels'),
        24:('The 2027 break','The creator has stepped away. SBW may publish material already in reserve, with no fixed schedule.', 'plans-2027'),
        25:('What actually happened','The video backlog is complete. The planned original release remained unfinished at the end of December.', 'bandlab')}
    for number,(tag,detail,ref) in updates.items():
        target=f'<h2 id="sbw-section-{number}">'
        cut=part.index('</h2>',part.index(target))+5
        note=f'<aside class="archive-update"><b>{tag}</b> {detail} {a(article_url(ref),"Read the update →")}</aside>'
        part=part[:cut]+note+part[cut:]
    return '<hr><p class="eyebrow">Original feature · November 13, 2026</p>'+part

def figure(img,alt,caption):
    return f'<figure><img src="/assets/{img}.webp" loading="lazy" alt="{h(alt)}"><figcaption>{h(caption)}</figcaption></figure>'
def announcements(source,who):
    links = ''.join(a(url, name, 'btn', 'out') for name,url in config['announcements'][source].items())
    return f'<div class="news-links" role="group" aria-label="{who} announcements"><b>{who}</b>{links}</div>'

extras={
 '!personalnews':announcements('x','XALPHYN'),
 '!labelnews':announcements('sbw','SynthBeatsWaves'),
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

# The narrative can be followed on its own. The original headings remain addressable.
serial={}
for entry in (root/'src/serial.txt').read_text().split('@@ ')[1:]:
    label,*lines=entry.strip().splitlines()
    key,heading=label.split('|')
    assert key in stories and key not in serial
    serial[key]=heading
    prose=[]
    for line in lines:
        if not line:continue
        prose.append('<blockquote>'+fmt(line[2:])+'</blockquote>' if line.startswith('> ') else '<p>'+fmt(line)+'</p>')
    scene='<h2 id="scene">'+h(heading)+'</h2>'+'\n'.join(prose)
    stories[key]['scene']=scene
    stories[key]['body']=scene+'\n'+stories[key]['body']

for key,story in stories.items():
    for tag,value in extras.items():story['body']=story['body'].replace(tag,value)
    story['time']=max(1,round(len(plain(story['body']).split())/210))
    for related in story['related']:assert related in stories,related
# Only published prose goes into these records. Leave navigation and suggested
# reading out of both the section search and the list of real incoming links.
def text_of(html):
    html=re.sub(r'</(?:p|blockquote|li|td|th|h[2-5]|figcaption|section)>',' ',html)
    return ' '.join(unescape(re.sub('<[^>]+>','',html)).split())

def sections_of(body):
    result=[]
    starts=list(re.finditer(r'<h2 id="([^"]+)">(.*?)</h2>',body))
    edges=[0]+[m.start() for m in starts]+[len(body)]
    for n,(a0,b0) in enumerate(zip(edges,edges[1:])):
        part=body[a0:b0]
        anchor=title=''
        if n:
            anchor,title=starts[n-1].groups()
            part=body[starts[n-1].end():b0]
        if text_of(part) or title:
            links=dict.fromkeys(unescape(href) for href in re.findall(r'<a [^>]*href="([^"]+)"',part))
            result.append(dict(id=anchor,heading=plain(title),text=text_of(part),links=list(links)))
    return result

documents={article_url(key):sections_of(story['body']) for key,story in stories.items()}
documents['/persona/']=sections_of(persona)
documents['/about/']=sections_of((root/'src/pages/about.html').read_text().replace('{{SBW}}',sbw))
incoming={}
for source,sections in documents.items():
    for part in sections:
        for href in part['links']:
            dest=href.split('#')[0].split('?')[0]
            if dest!=source and dest in documents:
                incoming.setdefault(dest,{}).setdefault(source,part)
def cited_in(slug):
    dest='/'+slug+'/' if slug in ('about','persona') else article_url(slug)
    links=[]
    for source,part in incoming.get(dest,{}).items():
        story=stories.get(source.rstrip('/').split('/')[-1],{})
        title=story.get('title',{'/persona/':'The XALPHYN Persona','/about/':'About XALPHYN'}.get(source,''))
        url=source+('#'+part['id'] if part['id'] else '')
        links.append(f'<a href="{h(url)}">{h(title)}<span>{h(part["heading"])}</span></a>')
    if not links:return ''
    return f'<details class="mentions"><summary>Referenced in {len(links)} other '+('articles' if len(links)>1 else 'article')+'</summary>'+''.join(links)+'</details>'

def knowledge(pages,origin):
    export={'name':'XALPHYN Wiki','site':origin,'language':'en','format':1,
            'collections':[dict(name=name,chapters=[article_url(item[0]) for item in items]) for name,items in world_groups],
            'articles':[],'answers':[],'pages':[]}
    for url,sections in documents.items():
        key=url.rstrip('/').split('/')[-1]
        entry=stories.get(key)
        if entry:
            export['articles'].append(dict(url=url,title=entry['title'],category=entry['cat'],summary=entry['desc'],
                sections=sections,related=[article_url(k) for k in entry['related']]))
    for url,title,kind,body in json.loads(search_data(pages)):
        if kind=='FAQ':
            export['answers'].append(dict(url=url,question=title,answer=body))
        elif kind in ('Page','Medium'):
            sections=documents.get(url,[])
            if url=='/book/':
                import publication
                sections=publication.sections()
            desc=next((p['description'] for p in pages if p['slug']==url.strip('/')),body) if sections else body
            export['pages'].append(dict(url=url,title=title,category=kind,summary=desc,sections=sections))
    return json.dumps(export,ensure_ascii=False,separators=(',',':'))


def reading(slug,title,dek,body,category,related,minutes):
    toc=''.join(a('#'+k,plain(v)) for k,v in re.findall('<h2 id="(.*?)">(.*?)</h2>',body))
    toc=f'<details class="contents"><summary>On this page</summary><div>{toc}</div></details>'
    nextlinks=''.join(a(article_url(k),stories[k]['title']) for k in related)
    if category in ('XVERSE','Fiction'):
        nextlinks=a('/xverse/','XVERSE · World index and MEX terminal')+nextlinks
    if slug not in ('about','persona') and category in ('Fiction','Roleplay','XVERSE'):
        nextlinks=a('/persona/','The complete persona')+nextlinks
    # Keep previously shared section URLs working after headings and examples move.
    aliases = {
        'plans-2027': {'a-december-2026-update':'from-july-10-2025-to-december-31-2026'},
        archive: {'december-2026-update':'december-31-2026-update'},
        'private-world': {'three-places-technology-comes-up':'where-the-reader-can-go'},
        'story-world': {'the-difference-between-a-scene-and-a-fact':'what-counts-as-a-detail-of-his-world'}
    }
    aliases.update(SECTION_ALIASES)
    for prior,new in aliases.get(slug,{}).items():
        tag = f'<h2 id="{new}">'
        assert tag in body
        body = body.replace(tag, tag+f'<span id="{prior}"></span>')
    if slug=='story-world':
        nextlinks+='<a id="two-ways-to-speak-with-the-persona" href="/articles/conversations/#entering-a-scene">Roleplay and fictional scenes</a>'
    if slug in serial:
        scene,body=body.split('</h2>',1)
        cut=body.index('<h2 ')
        scene+='</h2>'+body[:cut]
        body=body[cut:]
    panel=guide_panel(slug)
    if panel:
        if slug=='mex':
            body=body.replace('<blockquote>$ WHOAMI</blockquote>',a('/xverse/?cmd=whoami#console','$ WHOAMI ↗','cmd-link'))
        # Pause after the opening paragraphs, before the second section.
        cut=body.find('<h2 ',body.find('<h2 ')+1)
        if cut>0: body=body[:cut]+panel+body[cut:]
    if slug in serial:
        keys=list(serial)
        pos=keys.index(slug)
        prev=keys[pos-1] if pos else ''
        nxt=keys[pos+1] if pos+1<len(keys) else ''
        path=a(article_url(prev)+'#scene','Previous · '+serial[prev]) if prev else a('/xverse/','Chapter index')
        path+=a(article_url(nxt)+'#scene','Next · '+serial[nxt]) if nxt else a('/articles/story-world/','Afterword · Where the fiction begins')
        stamp=f'<div class="serial-num">The Place He Kept · Fiction · {pos+1} of {len(keys)}</div>'
        body=(f'<section class="scene">{stamp}{scene}</section><nav class="serial-path" aria-label="Story navigation">{path}</nav>'
              f'<details class="reference" id="reference"><summary>{icon("book")} Read the full article and notes</summary>{body}</details>')
        toc=toc.replace('<div>','<div>'+a('#reference','Article and notes'),1)
    if slug=='xalphyn':
        body+='<div class="serial-path">'+a('/book/','Read the profile book')+a('/map/','Explore the wiki map')+'</div>'
    lead=''
    if slug=='persona':
        lead=(root/'src/pages/persona.html').read_text()
    references=[]
    for entry in config['medium_articles']:
        if entry['related']==slug:
            references.append(a('/writing/#'+entry['id'],entry['title']+' · '+entry['display']))
    if references:
        nextlinks+='<h3>From Medium</h3>'+''.join(references)
    if category=='Roleplay' or slug=='persona':
        nextlinks+='<h3>Roleplay on Character.AI</h3>'
        if slug!='character-ai' and 'character-ai' not in related:
            nextlinks+=a('/articles/character-ai/','How the bot and its scenes work')
        if slug=='persona':
            nextlinks+='<a id="the-wrong-door" href="/articles/listening/#the-wrong-room">The wrong door · Illustrative scene</a>'
        nextlinks+=a(chat['share'],'Meet XALPHYN on Character.AI','chat-link','out')
    trail = a('/xverse/','XVERSE') if category=='XVERSE' else (a('/articles/?topic='+category,category) if slug!='about' else h(category))
    return f"""<div class="wrap reading">
      <div class="readhead"><div class="eyebrow">{a('/articles/','Articles')} <span>/</span> {trail}{' <span>/</span> Fiction' if category=='XVERSE' and slug!='foss' else ''}</div>
      <h1>{h(title)}</h1><p class="lead">{h(dek)}</p>
      <div class="readmeta"><img src="/assets/xalphyn-pfp.webp" width="34" height="34" alt=""><a href="/profile/">XALPHYN</a><span>{'Nov 2026 · Archived' if slug==archive else 'Jan 2027'}</span><span>{minutes} min read</span></div></div>
      {lead}<div class="readgrid"><aside>
        <div class="actions">{b('mark','Save article on this device','mark','aria-pressed="false"') if slug not in ('about','persona') else ''}{b('copy-page','Copy link','link')}{b('size','Larger text','type','aria-pressed="false"')}</div>
        <a href="/map/?node={('a-'+slug) if slug not in ('about','persona') else ('persona' if slug=='persona' else 'identity')}" class="graph-link">{icon("network")}View connections</a>{toc}</aside>
        <article class="prose">{body}{reading_path(slug)}{cited_in(slug)}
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
def writings():
    entries=config['medium_articles']
    markup=choices(['History','Identity','Community','Music'],'Search Medium posts')
    for n,entry in enumerate(entries,1):
        related=entry['related']
        group={'synthbeatswaves':'Community','artist':'Community','credits':'Community','ai-and-distribution':'Music',
               'a-side-project':'Music','person-behind-xalphyn':'Identity','digital-identity':'Identity'}.get(related,'History')
        label=entry['title']
        if group=='History':
            label+=' · '+entry['display']
        else:
            label+=' · '+entry['display']+', 2026'
        markup+=f"""<article id="{entry['id']}" data-category="{group}" data-item="{entry['id']}" class="writing-entry">
          <span class="eyebrow"><span>{n:02}</span> {group}</span><div>
          <h2><a href="{h(entry['url'])}"{ext(entry['url'])}>{h(label)} {icon('out')}</a></h2>
          <p>{h(entry['summary'])}</p>
          <a class="wiki-companion" href="{article_url(related)}"><span>In the wiki</span>{h(stories[related]['title'])} {icon('arrow')}</a></div>
        </article>"""
    return markup
world_groups=[
    ('The boy',[
        ('whoami','$ WHOAMI','Who is XALPHYN?','identity who'),
        ('xverse','XVERSE','The computer and his imagination','world'),
        ('avatar','Avatar','The face of the identity','portrait pfp'),
        ('cyber-psycho','Cyber-psycho','What the nickname means','obsession cyberpsycho'),
        ('self-reliance','Self-reliance','Why he builds everything himself','independence self build alone'),
        ('character','The character','His character and temperament','persona'),
        ('signature','The silent era','The words he lives by','bio motto'),
    ]),
    ('His room',[
        ('room','The room','Closed curtains and screen light','home apartment'),
        ('private-world','At the screen','The work he keeps to himself','secrets'),
        ('attention','Attention','The cost of staying absorbed','focus adhd'),
        ('headphones','Headphones','Synthwave and NAVJAXX','music navjaxx'),
        ('receiving-care','Receiving care','What happens when someone helps','help kindness'),
        ('coffee','Coffee','A few minutes of quiet','solitude'),
        ('curiosity','Curiosity','What keeps him learning','questions'),
    ]),
    ('Hardware',[
        ('zeox','ZEOX','His entire setup','hardware setup desk'),
        ('max','MAX','The PC at the center','computer pc desktop'),
        ('displays','Two LED displays','His two screens','led monitors display screens'),
        ('laptop','Laptops','The connected laptop and the spare','laptops ram storage backup'),
        ('tablet','Tablet and pen','His journal and a dedicated OS','tab pen stylus journal'),
        ('phone','Phone','His own mobile OS and music','mobile smartphone'),
    ]),
    ('The system',[
        ('nova','NOVA','The operating system','os system'),
        ('mirox','MIROX','The kernel','kernel'),
        ('machine-code','Assembly & binary','Writing the system by hand','assembly binary asm'),
        ('mex','MEX','His favorite terminal','terminal cli shell'),
        ('everyday-tools','Everyday tools','Software he writes for himself','tools software apps'),
    ]),
    ('The web',[
        ('one-search','One search','From a question to the kernel','walkthrough journey'),
        ('zina','ZINA','Private web browser','browser zintro z-internet'),
        ('xearch','XEARCH','Private search engine','x-search search engine'),
        ('anonymity','Anonymity','Why he wants to leave no trace','privacy'),
    ]),
    ('His language',[
        ('language','Three versions','The history of his programming language','code programming languages'),
        ('neo','NEO','First version','v1'),
        ('gemma','GEMMA','Second version','v2'),
        ('vexa','VEXA','Final version','v3'),
    ]),
    ('Local AI',[
        ('xino','XINO','His personal AI assistant','assistant voice'),
        ('xilo','XILO','His family of language models','llm models ai'),
        ('agents','Agents','Coordinating work in the background','agent reports tasks'),
    ]),
    ('Origins',[
        ('story-world','The fiction','The boundary between stories and roles','fiction'),
        ('name','The name','How he got his name','xalphyn surname'),
        ('creator-and-character','The creator','The person behind the fiction','creator writer'),
        ('arch-linux','Arch Linux','What inspired NOVA','arch linux'),
        ('foss','FOSS','Free and open-source software','opensource'),
        ('human-creativity','Human creativity','The author’s approach to AI','creativity'),
    ]),
]
atlas=[(key,label,number,group) for number,(group,items) in enumerate(world_groups,1)
       for key,label,_,_ in items]
# A local field guide on each chapter. The current term stays highlighted and
# each related item links directly to its own article, even without JavaScript.
guide=[
    ('whoami','Identity',('whoami','xverse','cyber-psycho','self-reliance','name')),
    ('status','At his desk',('zeox','max','displays','laptop','tablet','phone')),
    ('stack','Inside MAX',('mirox','nova','machine-code','mex','everyday-tools')),
    ('stack','A search',('one-search','zina','xearch','vexa','anonymity')),
    ('versions','Language history',('language','neo','gemma','vexa')),
    ('agents','Local AI',('xilo','xino','agents')),
    ('ls','Inspiration',('arch-linux','foss','creator-and-character')),
]
assert list(serial)==[k for k,*_ in atlas[:len(serial)]]
def guide_panel(slug):
    matches=[r for r in guide if slug in r[2]]
    if not matches:return ''
    command,heading,topics=matches[-1]
    details={key:(name,detail) for _,items in world_groups for key,name,detail,_ in items}
    rows=''
    for key in topics:
        name,detail=details[key]
        if key=='whoami':name='WHOAMI'
        label=f'<b>{h(name)}</b><span>{h(detail)}</span>'
        rows+=f'<div aria-current="page">{label}</div>' if key==slug else f'<a href="{article_url(key)}">{label}</a>'
    return f"""<nav class="field-guide" aria-label="Related XVERSE articles">
    <div class="guide-head"><span>{h(heading)}</span>{a('/xverse/?cmd='+command+'#console','MEX  $ '+command.upper()+' ↗')}</div>
    <div class="guide-body">{rows}</div></nav>"""


def reading_path(slug):
    for i,(key,label,number,group) in enumerate(atlas):
        if slug==key:
            nav=a('/xverse/#group-'+str(number),f'{i+1} of {len(atlas)} · {group}')
            if i:
                prev,prev_title,_,_=atlas[i-1]
                nav+=a(article_url(prev),'← '+prev_title)
            nav+=a('/xverse/?entry='+key+'#console','Open in MEX')
            if i+1<len(atlas):
                after,title,_,_=atlas[i+1]
                nav+=a(article_url(after),'Next · '+title+' →')
            else:nav+=a('/xverse/','Back to the index ↑')
            return f'<nav class="chapter-path" aria-label="XVERSE reading order">{nav}</nav>'
    return ''

def signal():
    # A small, motion-optional landscape of interpolated Bézier curves.
    curves=[]
    for n in range(33):
        t=n/32
        points=[(0,84),(65,84),(89,60+80*t),(151,77-19*t),
                (226,98-59*t),(251,-34+217*t),(343,69+20*t),
                (402,135-24*t),(437,101-105*t),(515,91-45*t),
                (562,85-7*t),(590,77),(654,77)]
        path='M'+' '.join(f'{x} {y:.1f}' for x,y in points[:1])+'C'+' '.join(f'{x} {y:.1f}' for x,y in points[1:])
        curves.append(f'<path opacity="{.25+.60*(1-t):.2f}" d="{path}"/>')
    return '<svg viewBox="0 0 654 157" class="verse-signal" fill="none" stroke="currentColor" aria-hidden="true">'+''.join(curves)+'</svg>'

def world_index():
    symbols=[
        'M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0zM4 21v-2a6 6 0 0 1 6-5.5h4A6 6 0 0 1 20 19v2',
        'M3 21V4h18v17M1 21h22M8 21V8h8v13M13 14h.1',
        'M3 4h18v13H3zM12 17v4M8 21h8',
        'M3 7l9-5 9 5-9 5zM3 12l9 5 9-5M3 17l9 5 9-5',
        'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2q-8 10 0 20 8-10 0-20',
        'M6 7l-5 5 5 5M18 7l5 5-5 5M15 3 9 21',
        'M5 5h14v14H5zM9 9h6v6H9zM9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3',
        'M3 11a9 9 0 1 1 2 7M3 5v6h6M12 7v5l3 2']
    links=sections=options=''
    for number,(group,items) in enumerate(world_groups,1):
        label=h(group)
        anchor='group-'+str(number)
        options+=f'<option value="{anchor}">{label}</option>'
        links+=f'<a href="#{anchor}"><span>{number:02}</span>{label}<small>{len(items)}</small></a>'
        glyph=f'<svg class="icon" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.6" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="{symbols[number-1]}"/></svg>'
        sections+=f'<section class="chapter-set" id="{anchor}"><h3>{glyph}{label}<small>{number:02}</small></h3><div>'
        for key,name,detail,aliases in items:
            story=stories[key]
            sections+=(f'<a href="{article_url(key)}" data-subject="{key}" data-alias="{h(aliases)}" data-description="{h(story["desc"])}" data-title="{h(story["title"])}">'
                       f'<strong>{h(name)}</strong><span>{h(detail)}</span>{icon("arrow")}</a>')
        sections+='</div></section>'
    result=f"""<div class="chapter-layout">
       <nav class="chapter-topics" aria-label="World index sections">
          <div class="eyebrow">Collections</div>{links}
          <a class="under" href="/articles/one-search/">Follow one search {icon('arrow')}</a>
          <select hidden aria-label="Jump to collection"><option value="">Jump to collection</option>{options}</select>
       </nav>
       <div class="chapter-list">{sections}
       <div class="no-chapters" hidden><p>No matching chapter. Try a different name or search the entire wiki.</p>
       <button class="btn small" id="all-chapters">Reset filter</button> <a class="under" href="/articles/">All articles →</a></div></div>
    </div>"""

    result+=f'''<div class="offline-edition" id="offline">
       <img alt="" src="{avatar}" width="90" height="90" loading="lazy">
       <div><span class="eyebrow">Offline edition · EPUB</span><h2>Take XVERSE with you</h2>
       <p>The full persona and {len(atlas)} linked chapters in one book. Open it in your favorite ebook reader.</p></div>
       <a class="btn white" href="/downloads/XVERSE.epub" download="XVERSE.epub">{icon("book")}Download EPUB</a></div>'''
    return result


def menu_pages():
    return {
     '{{WORLD}}':world_index(), '{{TOTAL}}':str(len(atlas)), '{{SIGNAL}}':signal(), '{{SEARCH}}':icon('search'),
     '{{SOCIALS}}':profile_links(['YouTube','Instagram','Threads','Discord','Linktree']),
     '{{BIO}}':'\n'.join(f'<span>{h(line)}</span>' for line in bio),
     '{{DESTINATIONS}}':destinations(),
     '{{SBW}}':sbw,'{{SBW_CHAT}}':invitations[0],'{{HUB_CHAT}}':invitations[1],
     '{{NGL_URL}}':config['ngl_url'],'{{COPY}}':icon('copy'),'{{PERSON}}':icon('person'),'{{BOOK}}':icon('book'),
     '{{NETWORK}}':icon('network'),'{{CUBE}}':icon('cube'),'{{WAVE}}':icon('wave'),'{{ARROW}}':icon('arrow'),'{{OUT}}':icon('out'),
     '{{CHAT}}':chat['share'],'{{WRITING}}':writings(),'{{MEDIUM}}':accounts['Medium'],'{{INDEX}}':index(),'{{FAQ}}':faqs(),
    }
tokens=menu_pages()
def fragment(page,host):
    slug=page['slug']
    if slug=='book':
        import publication
        return publication.html()
    if slug=='map':return map_page
    if slug.startswith('articles/'):return story_html(slug.split('/')[1])
    s=(root/'src/pages'/page['src']).read_text()
    if slug=='persona':
        return reading('persona','The XALPHYN Persona','At fifteen, XALPHYN lives in a room lit only by his screens. His world reaches from the computer in front of him to the storm of ideas in his head.',persona,'Fiction',['character','creator-and-character','attention','coffee','room','private-world','story-world'],max(1,round(len(plain(persona).split())/210)))
    if slug=='about':
        s=s.replace('{{SBW}}',sbw)
        return reading('about','About XALPHYN','A digital identity, a fictional boy and a music project that began with one video in July 2025.',s,'About me',['digital-identity','artist','character','person-behind-xalphyn','plans-2027'],max(1,round(len(plain(s).split())/210)))
    for k,v in tokens.items():s=s.replace(k,v)
    if host:s=s.replace('data-enquiry-form>', 'data-enquiry-form data-netlify-form-host="true">')
    assert '{{' not in s
    return s
def make_pages(base):
    base=[p for p in base if not p['slug'].startswith('articles/')]
    return base+[dict(slug=article_url(k).strip('/'),title=(v['title'] if k!='whoami' else '$ WHOAMI · The boy at the keyboard')+' | XALPHYN',description=v['desc']) for k,v in stories.items()]
def search_data(pages):
    rows=[]
    for p in pages:
        if p.get('noindex'):continue
        k=p['slug']
        story=stories.get(k.split('/')[-1]) if k.startswith('articles/') else None
        link='/'+k+'/' if k else '/'
        if story:
            body=text_of(re.sub(r'<details class="spoiler".*?</details>', '', story['body'], flags=re.S))
            rows.append([link,story['title'],story['cat'],story['desc']+' '+body])
        else:
            body=p['description']
            if k=='persona':body+=' '+plain(persona)+' '+plain((root/'src/pages/persona.html').read_text())
            if k=='profile':body+=' '+plain(destinations())+' My Existence is My Silent Era Alone by Choice Introvert Alpha OverThinker 5-Teen'
            if k=='xverse':body+=' '+plain(world_index())
            if k=='writing':body+=' Medium essays by XALPHYN'
            if k=='about':body+=' '+plain((root/'src/pages/about.html').read_text())
            rows.append([link,p['title'].split(' | ')[0],'Page',body])
    for entry in config['medium_articles']:
        rows.append(['/writing/#'+entry['id'],entry['title']+' · '+entry['display'],'Medium',entry['summary']+' 2026'])
    for q in faq:rows.append(['/qa/#'+q['id'],q['q'],'FAQ',plain(q['a'])])
    return json.dumps(rows,ensure_ascii=False)
