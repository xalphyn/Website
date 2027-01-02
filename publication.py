"""The author's complete edition. A single manuscript feeds HTML, EPUB, search and text."""
from pathlib import Path
from html import escape as h
from urllib.parse import urljoin
import base64, json, shutil, re
from zipfile import ZipFile,ZIP_DEFLATED
from xml.etree import ElementTree as ET
root=Path(__file__).parent/'src'
lib=root/'library'
items=json.loads((lib/'manuscript.json').read_text())
title='My Existence is My Silent Era'
for e in items:
    e['title']=' · '.join(e['title'].splitlines())
    if e['id']=='writing2':e['title']+=' · II'
    assert not any(ord(c)<32 and c not in '\n\r\t' for p in e['blocks'] for c in p)
def paragraphs(e):
    out=''
    pending=e['links'][:]
    def linked(label):
        name,url=pending.pop(0)
        return f'<a href="{h(url)}">{h(label)}</a>'
    for index,p in enumerate(e['blocks']):
        if p=='*': out+='<hr/>';continue
        if p.startswith('$ '):
            out+='<p class="cmd"><code>'+h(p if p=='$ WHOAMI' else p[2:])+'</code></p>'
        elif p.startswith('>'):out+='<blockquote><p>'+h(p[1:])+'</p></blockquote>'
        else:
            t=h(p)
            if pending:
                if p==pending[0][0]:t=linked(p)
                elif e['id'] in ('communities','notice') and len(pending)>1 and p==pending[0][0]+' '+pending[1][0]:
                    t=linked(pending[0][0])+' '+linked(pending[0][0])
                elif e['id'] in ('writing','writing2','access') and index%3==2:t=linked(p)
            if e['id'] in ('index','index2','mex'):
                def page(m):
                    n=int(m[0])
                    dest=next((v for v in items if v['page']==n),None)
                    return '<a href="#'+dest['id']+'">'+m[0]+'</a>' if dest else m[0]
                t=re.sub(r'\b[0-9]{3}\b',page,t)
            out+='<p>'+t+'</p>\n'
    if pending:
        out+='<ul class="references">'+''.join(f'<li><a href="{h(url)}">{h(name)}</a></li>' for name,url in pending)+'</ul>'
    return out
def sections():
    return [dict(id=e['id'],heading=e['tag']+' · '+e['title'],text=' '.join(p.lstrip('>') for p in e['blocks'] if p!='*'),links=[l[1] for l in e['links']]) for e in items]
def plain():
    return 'XALPHYN\n'+title+'\n\n'+'\n\n'.join(e['tag']+'  /  '+e['title']+'\n\n'+'\n\n'.join(p.lstrip('>') if p!='$ XALPHYN' else 'XALPHYN' for p in e['blocks'])+'\n'+'\n'.join(name+'  '+url for name,url in e['links']) for e in items)
def journal(out):
    import book
    folder=out/'downloads'
    shutil.copyfile(root/'encyclopedia.md',folder/'XALPHYN-Encyclopedia.md')
    for file in lib.iterdir():
        if file.suffix in ['.pdf','.zip']:shutil.copyfile(file,folder/file.name)
    (folder/'XALPHYN.txt').write_text(plain())
    (folder/'XALPHYN.json').write_text(json.dumps(dict(title=title,author='XALPHYN',language='en',sections=items),ensure_ascii=False))
    # A fully portable, printable browser copy. All images are embedded and navigation is local.
    cover=base64.b64encode((out/'assets/book.jpg').read_bytes()).decode()
    contents=''.join(f'<li><a href="#{e["id"]}">{h(e["tag"])} · {h(e["title"])}</a></li>' for e in items)
    chapters=''.join(f'<section id="{e["id"]}"><small>{h(e["tag"])}</small><h2>{h(e["title"])}</h2>{paragraphs(e)}<a href="#toc">Contents ↑</a></section>' for e in items)
    (folder/'XALPHYN.html').write_text(f'''<!doctype html><html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>XALPHYN · {h(title)}</title><link rel="canonical" href="https://xalphyn.netlify.app/book/">
<style>body{{color-scheme:light dark;color:CanvasText;background:Canvas;margin:4rem auto;padding:0 6%;max-width:38em;font:1.16rem/1.82 Georgia,serif;overflow-wrap:anywhere}}
h1,h2{{line-height:1.14;font-weight:400;font-size:2.3rem}}a{{color:inherit;text-underline-offset:.2em}}img{{max-width:100%;height:auto}}small,nav,section>a{{font:1rem/1.8 system-ui,sans-serif}}
section{{padding:3rem 0;border-top:1px solid #888;break-before:page}}nav{{margin-bottom:4rem}}blockquote{{font-style:italic}}@media print{{body{{margin:0;font-size:11pt}}section>a{{display:none}}}}</style>
</head><body><header><img width="320" height="480" src="data:image/jpeg;base64,{cover}" alt="XALPHYN book cover"><h1>{h(title)}</h1><p>XALPHYN</p></header>
<nav id="toc"><h2>Contents</h2><ul>{contents}</ul></nav><main>{chapters}</main></body></html>''')
    md=['# XALPHYN','*'+title+'*']
    for e in items:
        md.append('## '+e['tag']+' · '+e['title'])
        for para in e['blocks']:
            md.append('---' if para=='*' else '`'+para+'`' if para.startswith('$ ') else para)
        if e['links']:md.append('\n'.join(f'- [{n}](<{u}>)' for n,u in e['links']))
    (folder/'XALPHYN.md').write_text('\n\n'.join(md)+'\n')
    with ZipFile(folder/'XALPHYN.epub','w') as z:
        z.writestr('mimetype','application/epub+zip')
        def write(f,t):
            if f.endswith(('.xhtml','.opf','.xml')):ET.fromstring(t)
            z.writestr(f,t,compress_type=ZIP_DEFLATED)
        write('META-INF/container.xml',book.CONTAINER)
        write('EPUB/style.css',book.CSS+'p{overflow-wrap:anywhere} .cmd{font-family:monospace}hr{width:15%;margin:2em auto}li{margin-bottom:.4em}')
        write('EPUB/cover.jpg',(out/'assets/book.jpg').read_bytes())
        write('EPUB/cover.xhtml',book.page(title,'<div epub:type="cover"><img src="cover.jpg" alt="XALPHYN · My Existence is My Silent Era"/></div>'))
        toc='';spine='';manifest=''
        for i,e in enumerate(items):
            k=e['id']
            toc+=f'<li><a href="{k}.xhtml">{h(e["tag"])} · {h(e["title"])}</a></li>'
            paras=re.sub('href="#([a-z0-9-]+)"',r'href="\1.xhtml"',paragraphs(e))
            write(f'EPUB/{k}.xhtml',book.page(e['title'],f'<section epub:type="chapter"><p class="label">{h(e["tag"])}</p><h1>{h(e["title"])}</h1>{paras}<p class="back"><a href="contents.xhtml">Contents</a></p></section>'))
            spine+=f'<itemref idref="s{i}"/>'
            manifest+=f'<item id="s{i}" href="{k}.xhtml" media-type="application/xhtml+xml"/>'
        write('EPUB/contents.xhtml',book.page('Contents',f'<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>{toc}</ol></nav>'))
        write('EPUB/content.opf',book.XML+f'''<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="uid">https://xalphyn.netlify.app/book/</dc:identifier><dc:title>XALPHYN · {title}</dc:title><dc:creator>XALPHYN</dc:creator><dc:language>en</dc:language><meta property="dcterms:modified">2027-01-02T00:00:00Z</meta></metadata>
<manifest><item id="cover" href="cover.xhtml" media-type="application/xhtml+xml"/><item id="picture" href="cover.jpg" media-type="image/jpeg" properties="cover-image"/><item id="toc" href="contents.xhtml" media-type="application/xhtml+xml" properties="nav"/><item id="style" href="style.css" media-type="text/css"/>{manifest}</manifest><spine><itemref idref="cover"/><itemref idref="toc"/>{spine}</spine></package>''')
    with ZipFile(folder/'XALPHYN-Digital-Editions.zip','w',compression=ZIP_DEFLATED) as bundle:
        for filename in ('XALPHYN.epub','XALPHYN.html','XALPHYN.md','XALPHYN.txt','XALPHYN.json','XVERSE.epub','XALPHYN-Encyclopedia.md'):
            bundle.write(folder/filename,filename)

def schema(base):
    url=base+'/book/'
    return {'@context':'https://schema.org','@type':'Book','@id':url+'#book','url':url,'author':{'@id':base+'/profile/#artist','name':'XALPHYN','@type':'Person'},'name':'XALPHYN · '+title,'inLanguage':'en','image':base+'/assets/book.jpg','isPartOf':{'@id':base+'/#website'},
      'hasPart':[{'@type':'Chapter','name':e['title'],'position':i,'url':url+'#'+e['id']} for i,e in enumerate(items,1)],
      'workExample':[{'@type':'Book','name':title,'bookFormat':'https://schema.org/'+f,'url':base+'/downloads/'+name,**({'numberOfPages':n}if n else {})}for f,name,n in [('Hardcover','XALPHYN-Hardcover.pdf',170),('Paperback','XALPHYN-Paperback.pdf',180),('EBook','XALPHYN.epub',0)]]}
def html():
    import ui
    toc='';opts='';body=''
    for i,e in enumerate(items):
        k=e['id'];t=h(e['title']);tag=h(e['tag'])
        toc+=f'<a href="#{k}"><small>{tag}</small>{t}</a>'
        opts+=f'<option value="{k}">{tag} · {t}</option>'
        im='<img class="reading-avatar" src="/assets/xalphyn-pfp.webp" width="138" height="138" alt="XALPHYN" loading="lazy">' if k in ('portrait','profile') else ''
        body+=f'<section id="{k}" class="leaf{" compact" if k in ["profile","mex","portrait"] or i>items.index(next(j for j in items if j["id"]=="epilogue")) else ""}"><div class="eyebrow">{tag}<a aria-label="Permalink to {t}" href="#{k}">#</a></div><h2>{t}</h2>{im}{paragraphs(e)}</section>'
    options=[('XALPHYN-Hardcover.pdf','Hardcover','PDF · 170 pages'),('XALPHYN-Paperback.pdf','Paperback','PDF · 180 pages'),('XALPHYN.epub','Ebook','EPUB · Reflowable'),('XALPHYN.html','Offline reader','HTML · Single file'),('XALPHYN.md','Markdown','MD · Linked text'),('XALPHYN.txt','Plain text','TXT · Full text'),('XALPHYN.json','Structured text','JSON · Chapters'),('XALPHYN-Print-Kit.zip','Print kit','ZIP · Covers and interiors'),('XVERSE.epub','XVERSE','EPUB · Fiction companion')]
    downloads=''.join(f'<a href="/downloads/{f}" download="{f}"><span>{n}<small>{info}</small></span>{ui.icon("download")}</a>' for f,n,info in options)
    return f'''<div class="wrap library-page"><div class="book-intro">
    <div class="binding"><a href="#prologue" aria-label="Start reading"><img src="/assets/book.jpg" alt="XALPHYN, the personal profile book" width="720" height="1080"></a></div>
    <div><div class="eyebrow rule">XALPHYN · A personal profile</div><h1>My Existence is<br> <i>My Silent Era</i></h1>
    <p>How an anonymous artist chose a name, built two communities and imagined a fifteen-year-old boy who could make every tool on his desk.</p>
    <p class="underlink"><a href="/articles/xalphyn/">Read the complete wiki overview {ui.icon('arrow')}</a> · <a href="/articles/original-encyclopedia/">Original article</a></p>
    <div class="row"><a class="btn white" href="#prologue" id="begin-book">{ui.icon('book')} Read the book</a><a class="btn" href="#downloads">{ui.icon('download')} Download</a></div>
    <div class="paperlinks">Preview the print layout <a target="_blank" rel="noopener" href="/downloads/XALPHYN-Hardcover.pdf">Hardcover ↗</a> <a target="_blank" rel="noopener" href="/downloads/XALPHYN-Paperback.pdf">Paperback ↗</a></div></div></div>
    <section id="downloads"><h2>Choose an edition</h2><div class="formats">{downloads}</div><p class="note"><a download="XALPHYN-Digital-Editions.zip" href="/downloads/XALPHYN-Digital-Editions.zip">Get all seven digital files in one ZIP ↓</a></p><p class="note">The print kit includes both cover wraps and interiors. Confirm the spine width with your printer. <a href="/xverse/">XVERSE</a> is the companion volume of fiction and reference articles.</p></section></div>
    <div class="book-body" id="read"><div class="readbar"><div class="wrap"><span>Contents</span><select aria-label="Go to chapter">{opts}</select>
    <button data-font aria-label="Larger book text" aria-pressed="false">Aa</button><button data-light aria-label="Light reading mode" aria-pressed="false">{ui.icon('sun')}</button><a href="#main">Top ↑</a></div></div>
    <div class="wrap folio"><nav aria-label="Book contents">{toc}</nav>
    <article aria-label="Full book text">{body}</article></div></div>'''

