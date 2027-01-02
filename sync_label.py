"""Refresh the wiki map from an already built copy of the label. Usage: python3 sync_label.py ../sbw/dist"""
import json, sys
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from html.parser import HTMLParser

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links={}
        self.main=False
        self.href=''
    def handle_starttag(self,tag,attrs):
        if tag=='main':self.main=True
        if tag=='a' and self.main:
            self.href=dict(attrs).get("href","")
            self.parts=[]
    def handle_data(self,data):
        if self.href:self.parts.append(data)
    def handle_endtag(self,tag):
        if tag=='main':self.main=False
        if tag=='a' and self.href:
            self.links.setdefault(self.href," ".join("".join(self.parts).split()))
            self.href=""

def snapshot(folder):
    source=json.loads((folder/'wiki.json').read_text())
    pages={}
    for entry in source['pages']:
        url=entry['url']
        assert url.startswith('https://synthbeatswaves.netlify.app/')
        parser=Links()
        parser.feed((folder/urlsplit(url).path.strip('/')/'index.html').read_text())
        links={}
        for ref,text in parser.links.items():
            target=urljoin(url,ref)
            u=urlsplit(target)
            if u.scheme!='https' or u.path.startswith(('/audio/','/assets/')): continue
            if u.hostname=='synthbeatswaves.netlify.app':
                if u.path=='/app/' and u.query=='view=lyrics':pass
                elif u.path=='/app/' and u.query.startswith('track='):pass
                elif u.path=='/music/' or not u.fragment.startswith("lyrics-"):target=u._replace(query='',fragment='').geturl()
            if u.hostname=='xalphyn.netlify.app' and u.path=='/map/':target=target.split('?')[0]
            if url!=target:links[target]=text[:155]
        pages[url]=dict(title=entry['title'],links=links)
    for film in source['recordings']:
        rec=pages[film['url']]
        rec['title']=film['title']+' · recording'
        rec['key']=film['id']
        rec['summary']=film['notes']
        assert set(film['videos'].values())<=set(rec['links'])
    return pages

if __name__=='__main__':
    pages=snapshot(Path(sys.argv[1]))
    (Path(__file__).parent/'src'/'sbw.json').write_text(json.dumps(pages,ensure_ascii=False,indent=1)+'\n')
    print(len(pages),'label pages in the XALPHYN wiki map')
