#!/usr/bin/env python3
"""Offline integrity checks for the generated XALPHYN site."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse
from xml.etree import ElementTree
import json
import os
import re
import ui

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist'


class Inspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = []
        self.images = []
        self.headings = 0
        self.canon = []
        self.form = []
        self.schema = []
        self.in_schema = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag in ('a', 'link'):
            self.links.append(a.get('href', ''))
        if 'src' in a:
            self.links.append(a['src'])
        if tag == 'img':
            self.images.append(a)
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canon.append(a['href'])
        if tag == 'h1':
            self.headings += 1
        if tag == 'form':
            self.form.append(a)
            self.links.append(a['action'])
        if tag == 'script':
            self.in_schema = a.get('type') == 'application/ld+json'

    def handle_data(self, data):
        if self.in_schema:
            self.schema.append(json.loads(data))

    def handle_endtag(self, tag):
        if tag == 'script':
            self.in_schema = False


def main():
    import book
    book.check(OUT)
    manifest = ui.make_pages(json.loads((ROOT / 'pages.json').read_text()))
    moved = set()
    for before,after in ui.MOVED.items():
        f = OUT/'articles'/before/'index.html'
        assert after in ui.stories and before not in ui.stories
        assert 'noindex' in f.read_text() and ui.article_url(after) in f.read_text()
        moved.add(f)
    files = sorted(set(OUT.rglob('index.html')) - moved)
    assert len(files) == len(manifest), (len(files), len(manifest))
    preview = os.environ.get('CONTEXT', '').lower() in ('deploy-preview', 'branch-deploy')
    pages = {}
    for name in ('xalphyn-pfp.webp', 'social-preview.png', 'favicon.ico', 'favicon-32.png',
                 'apple-touch-icon.png', 'sbw.webp', 'hub.webp', 'search.json'):
        assert (OUT / 'assets' / name).is_file(), name
    for folder in (ROOT / 'src', OUT):
        for path in folder.rglob('*'):
            assert not any(t in path.name.lower() for t in (
                'avatar.webp', 'favicon.svg', 'selfie', '1000060471', 'personal-portrait')), path
    for page in manifest:
        url = '/' + (page['slug'] + '/' if page['slug'] else '')
        raw = (OUT / page['slug'] / 'index.html').read_text()
        parsed = Inspector()
        parsed.feed(raw)
        parsed.close()
        assert url not in pages and parsed.headings == 1, url
        assert len(parsed.ids) == len(set(parsed.ids)), (url, 'duplicate IDs')
        assert '{{' not in raw and 'avatar.webp' not in raw and '/assets/xalphyn-pfp.webp' in raw, url
        assert all('alt' in i for i in parsed.images), url
        if preview or page.get('noindex'):
            assert not parsed.canon and 'noindex' in raw, url
        else:
            assert len(parsed.canon) == 1 and urlparse(parsed.canon[0]).path == url, url
        pages[url] = parsed

    def check(src, href):
        assert href, (src, 'empty URL')
        u = urlparse(urljoin(src, href))
        if u.scheme or u.netloc:
            assert u.scheme in ('https', 'mailto', 'tel', 'data'), href
            return
        path = unquote(u.path)
        if path in pages:
            if u.fragment:
                assert unquote(u.fragment) in pages[path].ids, (src, href, 'unknown fragment')
        else:
            assert (OUT / path.lstrip('/')).is_file(), (src, href, 'missing destination')

    for src, page in pages.items():
        for href in page.links:
            check(src, href)
    for ref in re.findall(r'url\(([^)]+)\)', (OUT / 'assets/site.css').read_text()):
        check('/assets/site.css', ref.strip("'\""))
    for icon in json.loads((OUT / 'site.webmanifest').read_text())['icons']:
        check('/', icon['src'])
    if not preview:
        sitemap = ElementTree.parse(OUT / 'sitemap.xml')
        assert {e.text for e in sitemap.findall('.//{*}loc')} == {c for p in pages.values() for c in p.canon}
    rows = json.loads((OUT / 'assets/search.json').read_text())
    for url, title, kind, body in rows:
        check('/', url)
        assert title and kind and body, url
    export=json.loads((OUT/'wiki.json').read_text())
    assert len(export['articles'])==len(ui.stories)
    assert len(export['answers'])==len(ui.faq)
    assert len(export['answers'])+len(export['pages'])+len(export['articles'])==len(rows)
    assert [u for c in export['collections'] for u in c['chapters']]==[ui.article_url(row[0]) for row in ui.atlas]
    for record in export['articles']+export['pages']+export['answers']:
        url=record['url']
        check('/',url)
        for section in record.get('sections',[]):
            if section['id']:check('/',url+'#'+section['id'])
            for target in section['links']:check(url,target)
        for target in record.get('related',[]):check('/',target)
    for url in ui.documents:
        entry=next(x for x in pages[url].schema if x['@type']=='Article')
        assert {part['url'].split('#')[-1] for part in entry['hasPart']}=={p['id'] for p in ui.documents[url] if p['id']}
        assert entry['wordCount']>0 and ui.incoming.get(url),url
    for url,count in [('/xverse/',len(ui.atlas)),('/articles/',len(ui.stories))]:
        schema=next(x for x in pages[url].schema if x['@type']=='CollectionPage')
        assert len(schema['mainEntity']['itemListElement'])==count
    world=ui.plain((OUT/'xverse/index.html').read_text().split('<main')[1].split('</main>')[0])
    assert not re.search(r'ZINTRO|XALPHYN XINO|X-Search|ZEOX / MAX|NOVA / MIROX',world,re.I)
    assert [slug for slug,v in ui.stories.items() if 'ZINTRO' in ui.plain(v['body'])]==['zina']
    assert set(ui.SECTION_ALIASES['zina'].values())<=set(pages['/articles/zina/'].ids)
    print('PASS searchable sections, legacy anchors, collection metadata and',sum(map(len,ui.incoming.values())),'internal references')

    entities = next(x for x in pages['/qa/'].schema if x['@type'] == 'FAQPage')['mainEntity']
    assert len(entities) == len(ui.faq) == sum(r[2] == 'FAQ' for r in rows)
    assert (OUT / 'favicon.ico').read_bytes() == (OUT / 'assets/favicon.ico').read_bytes()
    assert (OUT / 'assets/xalphyn-pfp.webp').read_bytes() == (ROOT / 'src/assets/xalphyn-pfp.webp').read_bytes()
    assert '/articles/release-index/' not in pages
    for file in files:
        body = file.read_text()
        assert '<audio' not in body and '/articles/release-index/' not in body, file
        assert 'rel="icon"' in body and '/assets/favicon.ico' in body, file
        assert not re.search(r'/(portrait|night-drive|room|city|debut)\.webp', body), file
    profile = (OUT / 'profile/index.html').read_text()
    assert len(ui.bio) == 3 and all(line in profile for line in ui.bio)
    assert 'class="pfp" src="/assets/xalphyn-pfp.webp"' in profile
    persona = (OUT / 'persona/index.html').read_text()
    assert all(s in persona for s in ('180 cm', 'HTTP/HTTPS', 'he/him', '15 years', 'Extreme tech nerd'))
    assert all(s in pages for s in ('/articles/artist/', '/articles/person-behind-xalphyn/',
                                    '/articles/character/', '/articles/digital-identity/'))
    assert ui.invitations[0] in pages['/articles/synthbeatswaves/'].links
    assert ui.invitations[1] in pages['/articles/programming-hub/'].links
    assert '<dt>Pronouns</dt><dd><a href="#name-age-and-pronouns">HTTP/HTTPS</a>' in persona
    assert '<strong>he/him</strong>' in persona
    for u in ('/', '/profile/', '/persona/', '/articles/character-ai/', '/qa/'):
        assert ui.chat['share'] in pages[u].links, u
    assert all(url in pages['/articles/character-ai/'].links for url in ui.chat.values())
    assert all(ui.accounts[n] in pages['/profile/'].links for n in ('Reddit','Medium','Character.AI'))
    assert 'unconfirmed' not in profile.lower()
    assert 'XALPHYN XINO' in persona and 'roommate' not in persona.lower()
    assert all('roommate' not in v['body'].lower() or v['cat']=='Roleplay' for v in ui.stories.values())
    assert all(q['topic']=='Roleplay' for q in ui.faq if 'roommate' in q['q'].lower())
    catalog = pages['/xverse/'].links
    for group, items in ui.world_groups:
        for key, label, _, aliases in items:
            assert ui.article_url(key) in catalog, key
    assert len([x for x in rows if x[0]=='/xverse/' and x[2]=='Page'])==1
    subjects=[entry[0] for _,items in ui.world_groups for entry in items]
    assert len(set(subjects))==len(subjects)
    assert set(k for k,v in ui.stories.items() if v['cat']=='XVERSE') <= set(subjects)
    for slug in ('xverse','whoami','zeox','max','laptop','displays','tablet','phone','nova','mirox','zina','xearch',
                 'language','neo','gemma','vexa','xilo','xino','agents','mex','everyday-tools','machine-code'):
        assert slug in subjects and len(ui.plain(ui.stories[slug]['body']).split()) > 300,slug
        assert '/xverse/' in pages[ui.article_url(slug)].links, slug
    assert 'terminal.js' in (OUT/'xverse/index.html').read_text()
    assert all(key in subjects for _,_,keys in ui.guide for key in keys)
    assert len(subjects) >= 42
    assert set(k for k,v in ui.stories.items() if v['cat']=='Fiction') <= set(subjects)
    assert '/downloads/XVERSE.epub' in catalog
    assert '/articles/self-reliance/' in pages['/persona/'].links
    for name, article in ui.stories.items():
        assert not re.search(r'\b(?:XINX|ZIX|ZIXEN)\b', ui.plain(article['body'])), name
    for key,mapping in ui.SECTION_ALIASES.items():
        ids=pages[ui.article_url(key)].ids
        assert all(a in ids and b in ids for a,b in mapping.items()), key
    for required in ('/articles/max/','/articles/zeox/','/articles/mex/','/articles/xino/','/articles/arch-linux/'):
        assert required in pages['/persona/'].links
    posts = ui.config['announcements']
    assert len(posts['x'])==5 and len(posts['sbw'])==3
    announcement_links = pages[ui.article_url('plans-2027')].links
    assert all(url in announcement_links for source in posts.values() for url in source.values())
    assert ui.sbw+'/articles/2027-a-quieter-chapter/' in announcement_links
    assert ui.chat['share'] in pages[ui.article_url('character-ai')].links
    entries = ui.config['medium_articles']
    assert len({r['url'] for r in entries}) == len(entries) == sum(row[2]=='Medium' for row in rows)
    for r in entries:
        assert r['url'].startswith(ui.accounts['Medium']+'/') and r['url'] in pages['/writing/'].links
        assert '/writing/#'+r['id'] in pages[ui.article_url(r['related'])].links
    for n in ('YouTube','Threads','Instagram'):
        assert ui.config['sbw_socials'][n] in pages['/articles/three-channels/'].links
    home=(OUT/'index.html').read_text()
    assert 'class="intro-film" hidden' in home and 'xalphyn:intro' in home and 'prefers-reduced-motion' in home
    assert all(url in pages['/profile/'].links for url in ui.accounts.values())
    assert all(url in pages['/communities/'].links for url in ui.invitations)
    contact = pages['/contact/']
    assert ui.config['ngl_url'] in contact.links
    assert contact.form[0]['name'] == 'xalphyn-enquiry' and contact.form[0]['data-netlify'] == 'true'
    assert contact.form[0]['method'].lower() == 'post' and contact.form[0]['action'] == '/contact/thank-you/'
    assert (OUT / '404.html').read_bytes() == (OUT / '404/index.html').read_bytes()
    # Publication parity across the main reader, downloads and machine-readable archive.
    import publication
    from zipfile import ZipFile
    book_html=(OUT/'book/index.html').read_text()
    downloads=OUT/'downloads'
    portable=(downloads/'XALPHYN.html').read_text()
    raw=json.loads((downloads/'XALPHYN.json').read_text())
    indexed=next(x['sections'] for x in export['pages'] if x['url']=='/book/')
    assert indexed==publication.sections() and raw['sections']==publication.items
    assert len([e for e in indexed if e['id'].startswith('chapter-')])==30
    assert (downloads/'XALPHYN.txt').read_text()==publication.plain()
    long=(OUT/'llms-full.txt').read_text()
    with ZipFile(downloads/'XALPHYN.epub') as z:
        assert z.testzip() is None and z.read('mimetype')==b'application/epub+zip'
        names=set(z.namelist())
        for e,section in zip(publication.items,indexed):
            key=e['id']
            assert key in pages['/book/'].ids and section['text'] in long
            body=publication.paragraphs(e)
            assert body in book_html and body in portable,key
            epub=z.read('EPUB/'+key+'.xhtml').decode()
            assert ui.text_of(body) in ui.text_of(epub),key
            for link in ElementTree.fromstring(epub).findall('.//{*}a'):
                target=link.get('href')
                assert target.startswith('https://') or ('EPUB/'+target) in names,target
    with ZipFile(downloads/'XALPHYN-Digital-Editions.zip') as bundle:
        assert len(bundle.namelist())==7 and bundle.testzip() is None
        for filename in bundle.namelist():
            assert bundle.read(filename)==(downloads/filename).read_bytes()
    for file in downloads.iterdir():
        if file.name!='XALPHYN-Encyclopedia.md':
            assert f'download="{file.name}"' in book_html,file.name
    with ZipFile(downloads/'XALPHYN-Print-Kit.zip') as z:
        assert z.testzip() is None
        for version in ('Paperback','Hardcover'):
            assert (downloads/f'XALPHYN-{version}.pdf').read_bytes().startswith(b'%PDF-')
            for part in ('Cover','Interior'):
                assert z.read(f'{version}/XALPHYN-{version}-{part}.pdf').startswith(b'%PDF-')
    print('PASS profile book,',len(indexed),'sections, 30 chapters, reader, EPUB, print kit and full-text index')
    # Check tree coverage, typed edges, downloadable data and the SBW recording leaves.
    graph=json.loads((OUT/'graph.json').read_text())
    nodes={n['id']:n for n in graph['nodes']}
    graph_urls={n['url'] for n in nodes.values()}
    assert len(nodes)==len(graph['nodes'])
    assert all(v in graph_urls for v,p in pages.items() if p.canon)
    assert all('/downloads/'+f.name in graph_urls for f in downloads.iterdir())
    assert len([k for k in nodes if k.startswith('q-')])==len(ui.faq)
    assert len([k for k in nodes if k.startswith('video-')])==81
    assert {n['id'] for n in nodes.values() if n['parent']=='communities'}=={'a-programming-hub','a-synthbeatswaves'}
    label=json.loads((ROOT/'src/sbw.json').read_text())
    assert set(label)<=graph_urls
    assert all(e['source'] in nodes and e['target'] in nodes for e in graph['edges'])
    tree={(e['source'],e['target']) for e in graph['edges'] if e['relation']=='contains'}
    for key in nodes:
        seen=set()
        while key!=graph['root']:
            assert key not in seen,key
            seen.add(key)
            parent=nodes[key]['parent']
            assert (parent,key) in tree
            key=parent
    for slug in ('xalphyn','original-encyclopedia'):
        ids=[s['heading'] for s in ui.documents[ui.article_url(slug)] if re.match(r'^\d+\.',s['heading'])]
        assert [int(title.split('.')[0]) for title in ids]==list(range(1,25)),slug
    assert (downloads/'XALPHYN-Encyclopedia.md').read_bytes()==(ROOT/'src/encyclopedia.md').read_bytes()
    assert len(ui.serial)==36
    for k in ui.serial:
        body=(OUT/'articles'/k/'index.html').read_text()
        assert 'id="scene"' in body and 'class="reference"' in body,k
    print('PASS graph,',len(nodes),'nodes,',len(graph['edges']),'connections,',len(label),'SBW pages and all fiction scenes')
    print('PASS', len(files), 'pages,', len(ui.stories), 'articles,', len(ui.faq), 'answers,',
          len(rows), 'search results. Local links, anchors, assets, forms and metadata checked.')


if __name__ == '__main__':
    main()
