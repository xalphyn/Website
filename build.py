#!/usr/bin/env python3
"""Dependency-free static builder for the XALPHYN identity wiki."""
from pathlib import Path
from html import escape
from urllib.parse import urlparse
import json
import shutil
import os
import ui, hashlib, book, publication, graph

ROOT = Path(__file__).resolve().parent
config = json.loads((ROOT / 'site.config.json').read_text(encoding='utf-8'))
pages = json.loads((ROOT / 'pages.json').read_text(encoding='utf-8'))
pages=ui.make_pages(pages)
SITE_NAME = str(config.get('site_name') or 'XALPHYN')
raw_url = str(os.environ.get('XALPHYN_SITE_URL') or config.get('site_url') or os.environ.get('URL') or '').strip().rstrip('/')
# Netlify's URL environment variable is the production site's stable primary origin.
# Branch deploys are not accidentally indexed as the official identity site.
IS_PREVIEW = os.environ.get('CONTEXT', '').lower() in ('deploy-preview', 'branch-deploy')
parsed = urlparse(raw_url)
if raw_url and (parsed.scheme != 'https' or not parsed.netloc or parsed.path not in ('', '/')):
    raise SystemExit('site_url must be an HTTPS origin without any path')
SITE_URL = raw_url
OUT = ROOT / 'dist'
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
shutil.copytree(ROOT / 'src' / 'assets', OUT / 'assets')
shutil.copy2(OUT/'assets/favicon.ico', OUT/'favicon.ico')
book.build(OUT)
publication.journal(OUT)
ui.map_page=graph.build(OUT,pages,IS_PREVIEW)

nav_items = [('', 'Home'), ('profile', 'Profile'), ('xverse','XVERSE'), ('articles', 'Articles'), ('book','Book'), ('map','Wiki map')]
more_items = [('about','About'),('persona','Persona'),('writing','Writing'),('communities','Communities'),('qa','FAQ')]
assets=OUT/'assets'
(assets/'search.json').write_text(ui.search_data(pages))
(OUT/'wiki.json').write_text(ui.knowledge(pages,SITE_URL),encoding='utf-8')
graph.archive(OUT,SITE_URL)
version=hashlib.sha256((OUT/'wiki.json').read_bytes()+b''.join((assets/k).read_bytes() for k in ['edition.css','edition.js','map.js','site.css','site.js','terminal.js','intro.js','search.json','xalphyn-pfp.webp'])).hexdigest()[:12]
for file in ROOT.glob('google*.html'):
    shutil.copy2(file,OUT/file.name)

def social_json():
    return [str(i['url']) for i in config.get('socials', []) if i.get('schema')]+[config['directories']['MusicBrainz artist'],ui.sbw+'/community/xalphyn/']

def nav(slug):
    elements = []
    for href, label in nav_items:
        active = slug == href or (href == 'articles' and slug.startswith('articles/'))
        classes = 'nav-link' + (' is-active' if active else '')
        aria = ' aria-current="page"' if active else ''
        elements.append(f'<a class="{classes}" href="/{href + "/" if href else ""}"{aria}>{label}</a>')
    other=''.join('<a href="/'+u+'/"'+(' aria-current="page"' if slug==u else '')+'>'+label+'</a>' for u,label in more_items)
    return '\n'.join(elements)+'<details class="more-pages"><summary class="nav-link">More</summary><div>'+other+'</div></details>'

def url_of(slug):
    return SITE_URL + '/' + (slug + '/' if slug else '')

def layout(page, main):
    slug = page['slug']
    title = escape(page['title'])
    desc = escape(page['description'],quote=True)
    page_url = escape(url_of(slug),quote=True) if SITE_URL else ''
    canonical = f'<link rel="canonical" href="{page_url}">' if SITE_URL and not page.get('noindex') and not IS_PREVIEW else ''
    og_url = f'<meta property="og:url" content="{page_url}">' if SITE_URL else ''
    gtoken = str(config.get('google_site_verification') or '').strip()
    google_verify = f'<meta name="google-site-verification" content="{escape(gtoken,quote=True)}">' if gtoken else ''
    og_image = f'''<meta property="og:image" content="{escape(SITE_URL,quote=True)}/assets/icon-512.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="512">
<meta property="og:image:height" content="512">
<meta property="og:image:alt" content="The official XALPHYN avatar">
<meta name="twitter:image" content="{escape(SITE_URL,quote=True)}/assets/icon-512.png">''' if SITE_URL else ''
    robot = '<meta name="robots" content="noindex, nofollow">' if page.get('noindex') or IS_PREVIEW else '<meta name="robots" content="index, follow, max-image-preview:large">'
    site_id = url_of('') + '#website'
    person_id = url_of('profile') + '#artist'
    person_data = {'@context':'https://schema.org','@type':'Person','@id':person_id,
        'name':'XALPHYN','alternateName':['@XALPHYN','XALPHYN XINO'],'description':'Pseudonymous digital identity, emerging synthwave artist and founder of SynthBeatsWaves and Programming Hub.',
        'url':url_of('profile'),'image':SITE_URL+'/assets/xalphyn-pfp.webp',
        'knowsAbout':['synthwave','SynthBeatsWaves','Programming Hub'],
        **({'sameAs':social_json()} if social_json() else {})} if SITE_URL and slug in ('','profile') else None
    site_data = {'@context':'https://schema.org','@type':'WebSite','@id':site_id,'name':SITE_NAME,
        'url':url_of(''),'inLanguage':'en'} if SITE_URL and not slug else None
    profile_data = {'@context':'https://schema.org','@type':'ProfilePage','@id':url_of('profile')+'#profile',
        'url':url_of('profile'),'mainEntity':{'@id':person_id},'about':{'@id':person_id},
        'name':page['title']} if SITE_URL and slug == 'profile' else None
    article_data = {'@context':'https://schema.org','@type':'Article','@id':url_of(slug)+'#article',
        'headline':page['title'].split(' | ')[0],'description':page['description'],
        'mainEntityOfPage':{'@type':'WebPage','@id':url_of(slug)},'inLanguage':'en',
        'author':{'@type':'Person','@id':person_id,'name':SITE_NAME,'url':url_of('profile')}} if SITE_URL and (slug.startswith('articles/') or slug in ('about', 'persona')) else None
    if person_data:
        person_data['subjectOf']=[{'@id':url_of('articles/xalphyn')+'#article'},{'@id':url_of('book')+'#book'}]
        person_data['affiliation']={'@type':'Organization','@id':ui.sbw+'/#label','name':'SynthBeatsWaves','url':ui.sbw+'/'}
    if article_data and slug.startswith('articles/'):
        key=slug.split('/')[-1]
        if key in ui.serial:
            article_data['position']=list(ui.serial).index(key)+1
        elif key in ('original-encyclopedia','xalphyn','artist','digital-identity','public-profiles'):
            article_data['about']={'@id':person_id}
            if key=='xalphyn':
                article_data['isBasedOn']={'@id':url_of('articles/original-encyclopedia')+'#article'}

        elif key=='synthbeatswaves':
            article_data['about']={'@id':ui.sbw+'/#label'}
    if article_data and slug=='persona':
        article_data['about']={'@type':'Person','@id':url_of('persona')+'#character','name':'XALPHYN','description':'Fictional digital character. A fifteen-year-old boy fascinated by technology.','image':SITE_URL+'/assets/xalphyn-pfp.webp'}
    collection=None
    if article_data:
        entry=ui.stories.get(slug.split('/')[-1],{})
        sections=ui.documents['/'+slug+'/']
        article_data.update({
            'url':url_of(slug),'image':SITE_URL+'/assets/xalphyn-pfp.webp',
            'articleSection':entry.get('cat','Fiction' if slug=='persona' else 'Identity'),
            'wordCount':sum(len(section['text'].split()) for section in sections),
            'isPartOf':{'@id':site_id},
            'hasPart':[{'@type':'WebPageElement','name':part['heading'],'url':url_of(slug)+'#'+part['id']}
                       for part in sections if part['id']]})
        if slug.split('/')[-1] in ui.serial:
            article_data['genre']='Fiction'
            article_data['about']={'@type':'Person','name':'XALPHYN','@id':url_of('persona')+'#character',
                                   'description':'Fictional character in XVERSE'}
            article_data['hasPart'][0]['@type']='Chapter'
            article_data['hasPart'][0]['isPartOf']={'@type':'CreativeWork','@id':url_of('xverse')+'#story','name':'The Place He Kept','url':url_of('xverse')}
        if entry.get('related'):
            article_data['mentions']=[{'@type':'Article','url':SITE_URL+ui.article_url(key),'headline':ui.stories[key]['title']} for key in entry['related']]
    if SITE_URL and slug in ('xverse','articles'):
        keys=[k for k,*_ in ui.atlas] if slug=='xverse' else list(ui.stories)
        collection={'@context':'https://schema.org','@type':'CollectionPage',
            '@id':url_of(slug),'isPartOf':{'@id':site_id},'name':page['title'].split(' | ')[0],
            'description':page['description'],'inLanguage':'en','url':url_of(slug),
            'mainEntity':{'@type':'ItemList','numberOfItems':len(keys),
                'itemListElement':[{'@type':'ListItem','position':n,'name':ui.stories[key]['title'],
                                    'url':SITE_URL+ui.article_url(key)} for n,key in enumerate(keys,1)]}}
    writings=None
    if SITE_URL and slug=='writing':
        writings={'@context':'https://schema.org','@type':'ItemList','name':'XALPHYN on Medium',
               'itemListElement':[{'@type':'ListItem','position':n,'name':e['title']+' · '+e['display'],'url':e['url']}
                   for n,e in enumerate(config['medium_articles'],1)]}
    faq_data = None
    if SITE_URL and slug == 'qa':
        faq_pairs=[(i['q'],ui.plain(i['a'])) for i in ui.faq]
        faq_data={'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in faq_pairs]}
    breadcrumb_data = None
    if SITE_URL and slug and not page.get('noindex'):
        parts = slug.split('/')
        crumbs=[{'@type':'ListItem','position':1,'name':'Home','item':url_of('')}]
        if len(parts)==2:
            crumbs.append({'@type':'ListItem','position':2,'name':'Articles','item':url_of('articles')})
        crumbs.append({'@type':'ListItem','position':len(crumbs)+1,'name':page['title'].split(' | ')[0],'item':url_of(slug)})
        breadcrumb_data={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':crumbs}
    if slug=='persona':
        article_data['about']['subjectOf']={'@type':'CreativeWork','name':'XALPHYN on Character.AI','url':ui.chat['details']}
    if slug=='book':collection=publication.schema(SITE_URL)
    if slug=='map':collection=graph.schema(SITE_URL)
    ld = '\n'.join('<script type="application/ld+json">'+json.dumps(d,ensure_ascii=False).replace('<','\\u003c')+'</script>' for d in (site_data,person_data,profile_data,article_data,collection,writings,faq_data,breadcrumb_data) if d)
    extra_script=f'<script defer src="/assets/terminal.js?v={version}"></script>' if slug=='xverse' else ''
    if slug=='map':extra_script=f'<script defer src="/assets/map.js?v={version}"></script>'
    preload = '<link rel="preload" href="/assets/xalphyn-pfp.webp" as="image" fetchpriority="high">' if slug in ('','profile','persona') else ''
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#050505">
<meta name="description" content="{desc}">
<title>{title}</title>
{canonical}
{google_verify}
{robot}
<meta property="og:type" content="{'article' if slug.startswith('articles/') else 'website'}">
<meta property="og:site_name" content="{escape(SITE_NAME,quote=True)}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
{og_url}
{og_image}
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="{'summary' if SITE_URL else 'summary'}">
<meta name="author" content="XALPHYN">
<link rel="icon" type="image/x-icon" href="/assets/favicon.ico?v={version}">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png?v={version}">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png?v={version}">
<link rel="icon" type="image/png" sizes="48x48" href="/assets/favicon-48.png?v={version}">
<link rel="alternate" type="application/json" href="/wiki.json" title="XALPHYN Wiki data">
<link rel="manifest" href="/site.webmanifest">
{preload}
<link rel="stylesheet" href="/assets/site.css?v={version}">
<link rel="stylesheet" href="/assets/edition.css?v={version}">
<link rel="alternate" type="text/plain" href="/llms.txt" title="Archive index">
{ld}
<script defer src="/assets/edition.js?v={version}"></script>
<script defer src="/assets/site.js?v={version}"></script>{extra_script}
</head>
<body data-section="{slug.split('/')[0] or 'home'}">
{ui.preloader() if not slug else ''}
<a class="skip-link" href="#main">Skip to content</a>
<div class="scroll-progress" aria-hidden="true"></div>
{ui.mast(nav(slug))}
<main id="main" tabindex="-1">{main}</main>
{ui.footer()}
</body>
</html>'''

for page in pages:
    slug = page['slug']
    fragment=ui.fragment(page,os.environ.get('NETLIFY','').lower()=='true')
    out_dir = OUT/slug
    out_dir.mkdir(parents=True,exist_ok=True)
    (out_dir/'index.html').write_text(layout(page,fragment),encoding='utf-8')
    if slug == '404':
        (OUT/'404.html').write_text(layout(page,fragment),encoding='utf-8')
# Static mirrors also need a working route for every earlier article URL.
for prior,current in ui.MOVED.items():
    folder = OUT/'articles'/prior
    folder.mkdir(parents=True,exist_ok=True)
    target = ui.article_url(current)
    label = escape(ui.stories[current]['title'])
    (folder/'index.html').write_text(f"""<!doctype html><html lang="en"><head>
    <meta charset="utf-8"><meta name="robots" content="noindex">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{label} | XALPHYN</title><link rel="canonical" href="{target}">
    <style>body{{color:white;background:#080808;font:1rem system-ui;padding:8vw}}a{{color:inherit}}</style>
    <script>location.replace('{target}'+location.search+location.hash)</script>
    <noscript><meta http-equiv="refresh" content="0;url={target}"></noscript></head>
    <body><a href="{target}">Continue to {label}</a></body></html>""",encoding='utf-8')
robots='User-agent: *\nAllow: /\n'
if SITE_URL and not IS_PREVIEW:
    robots+=f'Sitemap: {SITE_URL}/sitemap.xml\n'
    locs='\n'.join(f'  <url><loc>{escape(url_of(p["slug"]))}</loc></url>' for p in pages if not p.get('noindex'))
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+locs+'\n</urlset>\n',encoding='utf-8')
(OUT/'robots.txt').write_text(robots,encoding='utf-8')
(OUT/'site.webmanifest').write_text(json.dumps({'name':'XALPHYN — Official Website','short_name':'XALPHYN','start_url':'/','display':'standalone','background_color':'#050505','theme_color':'#050505','icons':[{'src':'/assets/icon-192.png','sizes':'192x192','type':'image/png'},{'src':'/assets/icon-512.png','sizes':'512x512','type':'image/png'}]},indent=2),encoding='utf-8')
if IS_PREVIEW:
    (OUT/'robots.txt').write_text('User-agent: *\nDisallow: /\n',encoding='utf-8')
print(f'Built {len(pages)} pages in {OUT}')
print('SEO site origin:', SITE_URL or 'NOT SET: add the actual deployed HTTPS origin to site.config.json or XALPHYN_SITE_URL')
print('Search-indexing mode:', 'NOINDEX preview' if IS_PREVIEW else 'production (pending deployment and indexing)')
