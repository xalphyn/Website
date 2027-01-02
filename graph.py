"""Static link atlas. No external requests, client credentials or runtime database."""
from pathlib import Path
from html import escape as h
import json, re
from urllib.parse import urlsplit
import ui, publication

def schema(base):
    return {'@context':'https://schema.org','@type':'Dataset','name':'XALPHYN Wiki map',
            'url':base+'/map/','description':'Connections between XALPHYN, the profile book, XVERSE, communities and the SynthBeatsWaves archive.',
            'distribution':{'@type':'DataDownload','encodingFormat':'application/json','contentUrl':base+'/graph.json'}}

def archive(out,base):
    data=json.loads((out/'wiki.json').read_text())
    index=['# XALPHYN','> Public history, a profile book and fiction. The fictional boy and his machines belong to XVERSE. The creator remains anonymous.','',
           '## Archive']+['- ['+title+']('+base+url+')' for title,url in [('Full text','/llms-full.txt'),('Linked data','/graph.json'),('Wiki','/wiki.json'),('Profile book','/downloads/XALPHYN.txt'),('Sitemap','/sitemap.xml')]]
    body=index[:]
    for name,k in [('Pages','pages'),('Articles','articles'),('Questions','answers')]:
        index+=['','## '+name]
        for r in data[k]:
            u=base+r['url']; t=r.get('title') or r['question']
            index.append('- ['+t+']('+u+')')
            body+=['','# '+t,u,r.get('summary') or r.get('answer','')]
            for s in r.get('sections',[]):body+=['','## '+s['heading'] if s['heading'] else '',s['text']]
    (out/'llms.txt').write_text('\n'.join(index)+'\n')
    (out/'llms-full.txt').write_text('\n'.join(body)+'\n')

def build(out,pages,preview=False):
    nodes={};urls={};edges={};children={}
    sbw=ui.sbw
    def normalize(u):
        return u.removeprefix(ui.config['site_url']) if u.startswith(ui.config['site_url']+'/') else u
    def connect(a,b,rel='references'):
        if a in nodes and b in nodes and a!=b:
            edges.setdefault((a,b),rel)
    def add(key,name,parent='',url='',info=''):
        assert key not in nodes and (not parent or parent in nodes),key
        url=normalize(url)
        if url and url in urls:
            connect(parent,urls[url])
            return urls[url]
        nodes[key]=dict(id=key,label=name,parent=parent,url=url,description=info)
        if parent:
            children.setdefault(parent,[]).append(key)
            connect(parent,key,'contains')
        if url:urls[url]=key
        return key
    def link(a,url,rel='references'):
        u=normalize(url)
        k=urls.get(u) or urls.get(u.split('#')[0].split('?')[0])
        if k:connect(a,k,rel)
    def article(key,parent,short=None):
        doc=ui.stories[key]
        return add('a-'+key,short or doc['title'],parent,ui.article_url(key),doc['title']+' · '+doc['desc'] if short else doc['desc'])
    def external(root,name,u):
        return add('link-'+str(len(nodes)),name,root,u,urlsplit(u).hostname)
    add('home','XALPHYN','','/','Digital identity and upcoming synthwave artist')
    for key,name,url,info in [
        ('identity','Public record','/about/','Identity, history and music'),
        ('fiction','Fiction','/xverse/','XVERSE and the boy at the desk'),
        ('library','Book','/book/',publication.title),
        ('communities','Communities','/communities/','Two communities founded by XALPHYN'),
        ('socials','Socials','/profile/','Profiles, directories and artist accounts'),
        ('sbw','SBW archive',sbw+'/','SynthBeatsWaves · music, people and publications'),
        ('index','Website','/map/','Wiki resources, site pages and data')]:
        add(key,name,'home',url,info)
    add('setup','His setup','fiction','','ZEOX · hardware and software')
    add('roleplay','Roleplay','fiction')
    label={'avatar':'Appearance','character':'Personality','zeox':'ZEOX','story-world':'Origins of the fiction'}
    add('persona','Persona','fiction','/persona/')
    for j,(title,stories) in enumerate(ui.world_groups):
        par='setup' if 2<=j<=6 else 'fiction'
        group=add('group-'+str(j),title,par)
        for k,short,*_ in stories:
            article(k,'fiction' if k in ('character','avatar') else group,label.get(k,short))
    for cat in ['History','Music','Updates']:add(cat.lower(),cat,'identity')
    for k,v in ui.stories.items():
        if 'a-'+k not in nodes:
            parent={'Communities':'communities','Roleplay':'roleplay','Identity':'identity'}.get(v['cat'],v['cat'].lower())
            article(k,parent,{'xalphyn':'Encyclopedia','digital-identity':'Who is XALPHYN?','programming-hub':'Programming Hub','synthbeatswaves':'SynthBeatsWaves'}.get(k))
    for p in pages:
        if p.get('noindex'):continue
        k=p['slug'];u='/'+k+'/' if k else '/'
        if u not in urls:add('page-'+k,p['title'].split(' | ')[0],'index',u,p['description'])
    for title,url in (ui.accounts|ui.config['directories']|{'Anonymous messages':ui.config['ngl_url']}).items():
        external('socials',title,url)
    gh='https://github.com/xalphyn/XALPHYN-Wiki'
    add('github','GitHub Wiki','index',gh)
    external('index','XALPHYN site source','https://github.com/xalphyn/Website')
    external('index','SBW site source','https://github.com/SynthBeatsWaves/Website')
    external('page-writing','About XALPHYN on Medium',ui.accounts['Medium']+'/about')
    for i,t in enumerate(('SBW Discord','Programming Hub Discord')):
        k=external('socials',t,ui.invitations[i]);connect(['a-synthbeatswaves','a-programming-hub'][i],k,'join')
    for k,u in ui.chat.items():external('roleplay','Character.AI · '+k,u)
    for e in ui.config['medium_articles']:
        k=external('page-writing',e['title']+' · '+e['display'],e['url'])
        connect('a-'+e['related'],k,'essay')
    for src,posts in ui.config['announcements'].items():
        for name,u in posts.items():
            k=external('updates',('SBW' if src=='sbw' else 'XALPHYN')+' · '+name,u)
            connect('a-plans-2027',k,'announcement')
    part='library'
    for e in publication.items:
        k='book-'+e['id']
        if e['id'].startswith('part-') or e['id']=='record':
            part=add(k,e['title'],'library','/book/#'+e['id'],e['tag']);continue
        add(k,e['title'],part,'/book/#'+e['id'],e['tag'])
    for i,k in enumerate(('name avatar signature person-behind-xalphyn artist synthbeatswaves character attention room listening receiving-care coffee headphones private-world xverse zeox tablet mex nova machine-code language one-search xino agents everyday-tools anonymity arch-linux human-creativity creator-and-character plans-2027').split(),1):
        connect('book-chapter-'+str(i),'a-'+k,'explores')
    connect('book-chapter-6','a-programming-hub','explores')
    connect('book-chapter-6','sbw','label')
    connect('book-chapter-15','fiction','world')
    connect('book-chapter-29','a-story-world','afterword')
    for a,b in zip(ui.serial,list(ui.serial)[1:]):connect('a-'+a,'a-'+b,'next scene')
    add('downloads','Downloads','library','/book/#downloads')
    for p in sorted((out/'downloads').iterdir()):
        if p.is_file():add('file-'+p.name,p.name,'downloads','/downloads/'+p.name)
    connect('a-xalphyn','a-original-encyclopedia','source text')
    connect('library','a-original-encyclopedia','original article')
    add('data','Archive data','index')
    for f in ['wiki.json','graph.json','llms.txt','llms-full.txt','sitemap.xml']:
        if not preview or f!='sitemap.xml':add(f,f,'data','/'+f)
    labeldata=json.loads((ui.root/'src/sbw.json').read_text())
    for section,title in [('music','Tracks'),('articles','SBW articles'),('community','People')]:
        add('sbw-'+section,title,'sbw',sbw+'/'+section+'/')
    for url,r in sorted(labeldata.items(),key=lambda z:z[0].count('/')):
        path=urlsplit(url).path.strip('/').split('/')
        if url not in urls:
            parent='sbw-'+'-'.join(path[:-1]) if len(path)>1 else 'sbw'
            add('sbw-'+'-'.join(path),r['title'],parent,url,r.get('summary','SynthBeatsWaves · '+path[0]))
    for i,(title,path,target) in enumerate(json.loads((ui.root/'src/wiki-links.json').read_text())):
        assert target in nodes,target
        k=add('github-'+str(i),title,'github',gh+'/blob/main/'+path,'GitHub · '+path.split('/')[0])
        connect(k,target,'also on this site')
    add('sbw-data','SBW data','sbw')
    for f in ['wiki.json','llms.txt','llms-full.txt','sitemap.xml']:
        add('sbw-'+f,f,'sbw-data',sbw+'/'+f)
    add('sbw-sleeves','All square covers · ZIP','sbw-artwork',sbw+'/SBW-Square-Covers.zip')
    add('sbw-lyrics','Lyrics','sbw-app',sbw+'/app/?view=lyrics')
    for url,r in labeldata.items():
        if 'key' not in r:continue
        k=r['key']
        rec=urls[url]
        title=r['title'].split(' · ')[0]
        for target,name in r['links'].items():
            if target.startswith(sbw+'/app/?track='):
                entry=add('listen-'+k,title+' · player',rec,target)
                connect('sbw-app',entry,'play')
            elif '#lyrics-' in target:
                entry=add('words-'+k,title+' · lyrics',rec,target)
                connect('sbw-lyrics',entry,'lyrics')
            elif name.rstrip(' ↗') in ('YouTube','Instagram','Threads'):
                add('video-'+k+'-'+name.split()[0].lower(),title+' · '+name.split()[0],rec,target,'Music video · '+urlsplit(target).hostname)
        connect('sbw-videos',rec,'recording')
        connect('a-three-channels',rec,'video')
    connect('a-synthbeatswaves','sbw-wiki','wiki')
    connect('a-artist','sbw-music','discography')
    connect('a-three-channels','sbw-videos','videos')
    connect('a-credits','sbw-usage','usage')
    connect('a-artist','sbw-app','player')
    add('channels','SBW socials','sbw')
    for title,url in (ui.config['sbw_socials']|ui.config['channel_profiles']|{'Bass boosted playlist':ui.config['bass_playlist']}).items():external('channels',title,url)
    connect('a-synthbeatswaves','sbw','website')
    connect('a-artist','sbw-community-xalphyn','artist')
    connect('a-plans-2027','sbw-articles-2027-a-quieter-chapter','announcement')
    connect('a-xalphyn','library','book')
    connect('a-story-world','fiction','world')
    connect('setup','a-zeox','setup')
    for url,r in sorted(labeldata.items(),key=lambda r:-len(r[0])):
        for target,name in r['links'].items():
            if not target.startswith((sbw,ui.config['site_url'])) and target not in urls:
                title=r['title']+' · '+(name or urlsplit(target).hostname)
                external(urls[url],title,target)
            link(urls[url],target)
    for url,sections in ui.documents.items():
        key=urls[url]
        for s in sections:
            for u in s['links']:link(key,u)
        if key.startswith('a-'):
            for other in ui.stories[key[2:]]['related']:connect(key,'a-'+other,'related')
    for e in publication.items:
        for title,url in e['links']:link('book-'+e['id'],url)
    for key,v in nodes.items():
        if v['url'].startswith('/articles/'):connect('page-articles',key,'catalog')
    for v in ui.faq:
        topic='qa-'+ui.slugify(v['topic'])
        if topic not in nodes:add(topic,v['topic'],'page-qa')
        q=add('q-'+v['id'],v['q'],topic,'/qa/#'+v['id'],ui.text_of(v['a']))
        connect('page-qa','a-'+v['link'],'answer')
        connect(q,'a-'+v['link'],'read more')
        for section in ui.sections_of(v['a']):
            for url in section['links']:link(q,url)
    # The encyclopedia has its own table of contents and stable, addressable sections.
    for section in ui.documents['/articles/xalphyn/']:
        if not section['id']:continue
        key=add('wiki-'+section['id'],section['heading'],'a-xalphyn','/articles/xalphyn/#'+section['id'],'XALPHYN · Encyclopedia')
        for url in section['links']:link(key,url)
    for url,r in labeldata.items():
        for target in r['links']:
            if '#' in target:link(urls[url],target)
    for p,title in [('identity','Public record'),('library','Book')]:connect(p,'a-xalphyn','encyclopedia')
    assert set(labeldata)<=set(urls)
    assert len(nodes)==1+sum(map(len,children.values()))
    data=dict(root='home',base=ui.config['site_url'],nodes=list(nodes.values()),edges=[dict(source=a,target=b,relation=r) for (a,b),r in edges.items()])
    (out/'graph.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
    ui.tokens['{{BRANCHES}}']=json.dumps([len(children[k]) for k in children['home']])
    groups=''
    for parent,ids in children.items():
        title=nodes[parent]['label']
        rows=''
        for k in ids:
            node=nodes[k]; url=node['url'] or '#group-'+k
            rows+=f'<li data-target="{h(k)}">{ui.a(url,node["label"])}<button type="button" data-focus="{k}" aria-label="Map connections for {h(node["label"])}">{ui.icon("network")}</button></li>'
        groups+=f'<details id="group-{parent}"><summary>{h(title)} <small>{len(ids)}</small></summary><ul>{rows}</ul></details>'
    return f'''<div class="wrap atlas-page"><div class="atlas-heading"><div><div class="eyebrow rule">XALPHYN · {len(nodes)} nodes · {len(edges):,} connections</div><h1>Wiki map</h1></div>
    <div class="row"><a class="under" href="#directory">Directory ↓</a><a class="under" href="/graph.json" download>Graph JSON {ui.icon('download')}</a></div></div>
    <div id="atlas" hidden><div class="atlas-tools">
    <button id="back-map" aria-label="Previous view">←</button><button id="root-map">Home</button>
    <div class="map-find">{ui.icon('search')}<input type="search" id="map-search" placeholder="Find a node…" aria-label="Find a node" autocomplete="off"><div class="map-results" hidden></div></div>
    <button id="all-map" aria-pressed="false">Full graph</button></div>
    <div class="map-grid"><div class="map-view"><div class="plane"></div><div class="zoom">
    <button type="button" title="Zoom out" aria-label="Zoom out">−</button><button type="button" title="Fit graph" aria-label="Fit graph">Fit</button><button type="button" title="Zoom in" aria-label="Zoom in">+</button></div></div>
    <div class="inspector"><div class="eyebrow" id="map-branch"></div><h2 id="map-name"></h2><p id="map-desc"></p>
    <a class="btn white" id="map-open" href="/">Open page {ui.icon("arrow")}</a>
    <div id="neighbours"></div></div></div>
    <p class="map-note">Select a branch to look inside. A leaf opens its destination. Drag to pan, pinch to zoom or use the controls. The directory’s network icons reveal incoming and outgoing links.</p></div>
    <section id="directory"><h2>Link directory</h2><input type="search" placeholder="Filter links…" aria-label="Filter links" id="list-filter" hidden><p aria-live="polite" id="list-count"></p>
    {groups}</section></div>'''

