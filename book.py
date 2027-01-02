"""Build a self-contained EPUB 3 edition from the published character chapters."""
from html import escape as h, unescape
import posixpath
import re
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_STORED, ZIP_DEFLATED
import ui

NAME = 'XVERSE.epub'
TITLE = 'XVERSE · The World of XALPHYN'
XML = '<?xml version="1.0" encoding="utf-8"?>\n'
CONTAINER = XML+"""<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="EPUB/content.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>"""
CSS = """
body{margin:5%;line-height:1.6;font-family:serif}
h1,h2,nav,.label,.intro,.back{font-family:sans-serif}
h1,h2{line-height:1.18;break-after:avoid;page-break-after:avoid}
h1{font-size:1.85em;margin:.75em 0}
h2{font-size:1.25em;margin:1.7em 0 .55em}
p{margin:.8em 0;orphans:2;widows:2}
a{color:inherit;text-decoration:underline}
.label{text-transform:uppercase;letter-spacing:.1em;font-size:.78em}
.intro{margin-bottom:1.7em;line-height:1.5}
.back{border-top:1px solid;padding-top:.8em;margin-top:2em;font-size:.85em}
blockquote{font-style:italic;margin:1.5em 0;padding-left:1em;border-left:2px solid}
figure{margin:1.5em auto;page-break-inside:avoid}
figcaption{font-size:.9em;text-align:center}
img{display:block;width:85%;max-width:23em;height:auto;margin:1em auto}
.title{text-align:center}.title h1{font-size:2.3em;letter-spacing:.03em}
nav ol{list-style-type:none;padding:0}nav ol ol{padding-left:1em}nav li{margin:.68em 0}
"""
def page(title, body):
    return XML+f"""<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"
      lang="en" xml:lang="en"><head><title>{h(title)}</title>
<link rel="stylesheet" type="text/css" href="style.css"/></head><body>{body}</body></html>"""


def build(out):
    folder=out/'downloads'
    folder.mkdir(exist_ok=True)
    base=ui.config['site_url'].rstrip('/')+'/'
    local={ui.article_url(k):k+'.xhtml' for k,_,_,_ in ui.atlas}
    local['/persona/']='persona.xhtml'

    def convert_link(m):
        ref=unescape(m[1])
        u=urlsplit(ref)
        if not u.scheme and not u.netloc and u.path in local and not u.query:
            link=local[u.path]+('#'+u.fragment if u.fragment else '')
        else:
            link=urljoin(base,ref)
        return 'href="'+h(link)+'"'

    def chapter(key, label, title, desc, body):
        body=re.sub(r'href="([^"]+)"',convert_link,body)
        body=body.replace(' target="_blank" rel="noopener noreferrer"','')
        body=re.sub(r'<img src="/assets/xalphyn-pfp.webp" loading="lazy" alt="([^"]+)">',
                    r'<img src="portrait.png" alt="\1"/>',body)
        body=body.replace('<details class="spoiler" id="inside">','<section id="inside">')
        body=body.replace('</details>','</section>').replace('<summary>','<h2>').replace('</summary>','</h2>')
        body=re.sub(r'<blockquote>(.*?)</blockquote>',r'<blockquote><p>\1</p></blockquote>',body)
        return page(title,f"""<section epub:type="chapter"><p class="label">{h(label)}</p>
<h1>{h(title)}</h1><p class="intro">{h(desc)}</p>{body}
<p class="back"><a href="contents.xhtml">Contents</a> · <a href="{h(base)}xverse/">XVERSE online</a></p></section>""")

    cover=page(TITLE,f"""<section class="title" epub:type="titlepage">
<p class="label">The World of XALPHYN</p><h1>XVERSE</h1>
<img src="portrait.png" alt="XALPHYN in his black top, seated with a hand resting on his knee"/>
<p><em>My Existence is My Silent Era</em></p><p class="label">January 2027 · XALPHYN</p>
<p><a href="contents.xhtml">Open the book</a></p></section>""")
    toc='<li><a href="persona.xhtml">The complete persona</a></li>'
    spine=[('title',cover),('contents',''),('persona',chapter('persona','The character','The XALPHYN Persona',
           'A boy of fifteen, a room lit by screens and a world that travels with him.',ui.persona))]
    number=0
    for i,(section,items) in enumerate(ui.world_groups,1):
        toc+=f'<li><span>{i:02} · {h(section)}</span><ol>'
        for key,_,_,_ in items:
            number+=1
            s=ui.stories[key]
            title=s['title']
            toc+=f'<li><a href="{key}.xhtml">{h(title)}</a></li>'
            body=s['body']
            if key in ui.serial:
                order=list(ui.serial)
                next_index=order.index(key)+1
                destination=order[next_index] if next_index<len(order) else 'story-world'
                ref=ui.article_url(destination)+('#scene' if destination in ui.serial else '')
                label='Next scene · '+ui.serial[destination] if destination in ui.serial else 'Afterword · Origins of the fiction'
                scene=s['scene']
                assert body.startswith(scene)
                body=scene+'<p class="back"><a href="'+ref+'">'+h(label)+' →</a></p><h2>From the XVERSE archive</h2>'+body[len(scene):]
            spine.append((key,chapter(key,f'{number:02} / {section}',title,s['desc'],body)))
        toc+='</ol></li>'
    spine[1]=('contents',page('Contents',f"""<h1>Contents</h1>
<p>Read the portrait first, or begin at <a href="whoami.xhtml">$ WHOAMI</a>. The last section returns to the anonymous creator and the real experiences behind his fiction.</p>
<p>The chapters on isolation and self-image touch on distress and self-harm. The story of the boy belongs to the fiction. The creator describes his own experiences separately.</p>
<p>Links within these chapters work offline. The interactive MEX terminal, the wider wiki and external profiles open online.</p>
<nav epub:type="toc" aria-label="Contents"><ol>{toc}</ol></nav>"""))
    manifest='<item id="styles" href="style.css" media-type="text/css"/><item id="portrait" href="portrait.png" media-type="image/png" properties="cover-image"/>'
    order=''
    for key,_ in spine:
        prop=' properties="nav"' if key=='contents' else ''
        manifest+=f'<item id="ch-{key}" href="{key}.xhtml" media-type="application/xhtml+xml"{prop}/>\n'
        order+=f'<itemref idref="ch-{key}"/>\n'
    package=XML+f"""<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="uid">{h(base)}downloads/{NAME}</dc:identifier>
<dc:title>{h(TITLE)}</dc:title><dc:language>en</dc:language><dc:creator>XALPHYN</dc:creator>
<meta property="dcterms:modified">2027-01-01T00:00:00Z</meta>
</metadata><manifest>{manifest}</manifest><spine>{order}</spine></package>"""
    with ZipFile(folder/NAME,'w') as z:
        def write(name,content,mode=ZIP_DEFLATED):
            info=ZipInfo(name,date_time=(2027,1,1,0,0,0))
            info.compress_type=mode
            z.writestr(info,content)
        write('mimetype','application/epub+zip',ZIP_STORED)
        write('META-INF/container.xml',CONTAINER)
        write('EPUB/content.opf',package)
        write('EPUB/portrait.png',(out/'assets/icon-512.png').read_bytes())
        write('EPUB/style.css',CSS)
        for key,markup in spine:
            write('EPUB/'+key+'.xhtml',markup)


def check(out):
    with ZipFile(out/'downloads'/NAME) as z:
        assert z.testzip() is None
        assert z.namelist()[0]=='mimetype' and z.read('mimetype')==b'application/epub+zip'
        assert z.getinfo('mimetype').compress_type==ZIP_STORED
        opf=ET.fromstring(z.read('META-INF/container.xml')).find('.//{*}rootfile').get('full-path')
        meta=ET.fromstring(z.read(opf))
        files={item.get('id'):'EPUB/'+item.get('href') for item in meta.findall('.//{*}item')}
        assert set(z.namelist())=={'mimetype','META-INF/container.xml',opf,*files.values()}
        spine=[files[item.get('idref')] for item in meta.findall('.//{*}itemref')]
        assert len(spine)==len(set(spine))==3+len(ui.atlas)
        assert set(spine[3:])=={'EPUB/'+k+'.xhtml' for k,_,_,_ in ui.atlas}
        docs={name:ET.fromstring(z.read(name)) for name in spine}
        for name,doc in docs.items():
            ids=[e.get('id') for e in doc.iter() if e.get('id')]
            assert len(ids)==len(set(ids)),name
            assert len(doc.findall('.//{*}h1'))==1,name
            for item in doc.iter():
                link=item.get('href') or item.get('src')
                if not link:continue
                ref=urlsplit(link)
                if ref.scheme:
                    assert ref.scheme=='https',link
                    continue
                path=posixpath.normpath(posixpath.join('EPUB',ref.path)) if ref.path else name
                assert path in files.values(),(name,link)
                if ref.fragment:
                    assert ref.fragment in [e.get('id') for e in docs[path].iter()],(name,link)
        print('PASS EPUB, full persona and',len(ui.atlas),'chapters, contents, assets and links')
