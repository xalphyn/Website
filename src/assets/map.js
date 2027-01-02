// The directory works offline as static HTML. The visual explorer uses the same links.
(() => {
const $=(s,e=document)=>e.querySelector(s), make=(t,c='',v='')=>{const el=document.createElement(t);el.className=c;el.textContent=v;return el};
const filter=$('#list-filter'),sections=[...document.querySelectorAll('#directory details')];
filter.hidden=false;
filter.oninput=()=>{
  const term=filter.value.toLowerCase().trim();let count=0;
  for(const section of sections){
    let found=0;
    const matched=$('summary',section).textContent.toLowerCase().includes(term);
    for(const li of section.querySelectorAll('li')){
      li.hidden=!matched&&!li.textContent.toLowerCase().includes(term)&&!$('a',li).href.toLowerCase().includes(term);
      if(!li.hidden)found++;
    }
    count+=found;section.hidden=!found;section.open=!!term&&!!found;
  }
  $('#list-count').textContent=term?count+' matches':'';
};
function revealGroup(){
  const section=document.getElementById(location.hash.slice(1));
  if(section?.matches('details[id^=group-]')){filter.value='';filter.oninput();section.open=true;section.scrollIntoView()}
}
addEventListener('hashchange',revealGroup);revealGroup();
fetch('/graph.json',{cache:'no-cache'}).then(r=>r.json()).then(({nodes,edges,root})=>{
 const by=new Map(nodes.map(n=>[n.id,n])), atlas=$('#atlas'),view=$('.map-view'),plane=$('.plane'), search=$('#map-search'), results=$('.map-results');
 for(const n of nodes){n.kids=[];n.links=new Map();n.incoming=new Map()}
 for(const e of edges){
   let a=by.get(e.source),b=by.get(e.target);
   if(e.relation==='contains')a.kids.push(b);
   else {a.links.set(b,e.relation);b.incoming.set(a,e.relation)}
 }
 function trail(n){let arr=[];while(n.parent){n=by.get(n.parent);arr.unshift(n.label)}return arr.join(' / ')}
 function navigate(el,n){
   el.href=n.url;
   if(n.url.startsWith('https:')){el.target='_blank';el.rel='noopener noreferrer'}
   else {el.removeAttribute('target');el.removeAttribute('rel')}
 }
 function button(n,part){
   const b=make('button','neighbour',n.label);
   b.append(make('small','',part+' →'));b.title=n.description||n.label;
   b.onclick=()=>select(n);return b
 }
 let page=0,here=by.get(new URLSearchParams(location.search).get('node'))||by.get(root),all=false,historyList=[],scale=1,x=0,y=0,base=1;
 function inspect(){
   $('#back-map').disabled=!historyList.length;
   $('#all-map').setAttribute('aria-pressed',all);
   $('#all-map').textContent=all?'Branch view':'Full graph';
   $('#map-branch').textContent=trail(here)||'Central node';
   $('#map-name').textContent=here.label;$('#map-desc').textContent=here.description;
   const a=$('#map-open');a.hidden=!here.url;
   if(here.url){navigate(a,here);a.firstChild.nodeValue=(here.url.startsWith('https:')?'Open external link':here.url.startsWith('/downloads/')?'Open download':'Open page')+' '}
   const list=$('#neighbours');list.replaceChildren();
   if(here.parent)list.append(button(by.get(here.parent),'parent'));
   for(const [name,entries] of [['Branches',here.kids.map(n=>[n,n.kids.length||'view'])],['Links to',here.links],['Linked from',here.incoming]]){
     const pairs=Array.from(entries);if(!pairs.length)continue;
     list.append(make('h3','',name+' · '+pairs.length));
     for(const [n,rel] of pairs)list.append(button(n,rel))
   }
   $('.inspector').scrollTop=0;
 }
 function select(n,push=true,wide=false){
   if(push&&(here!==n||all!==wide))historyList.push([here,all]);
   page=0;here=n;all=wide;search.value='';results.hidden=true;
   const path=here.id===root?'/map/':'/map/?node='+encodeURIComponent(here.id);
   history.replaceState(null,'',path);inspect();draw();
 }
 function move(){
    plane.style.transform='translate('+x+'px,'+y+'px) scale('+scale+')';
    if(all)paint();
 }
 function reset(){x=0;y=0;scale=base;move()}
 function zoomBy(f,cx=0,cy=0){
    let s=Math.min(all?26:2.75,Math.max(base*.4,scale*f)),r=s/scale;
    x=cx+(x-cx)*r;y=cy+(y-cy)*r;scale=s;move();
 }
 function graphNode(n,X,Y,active,w){
   const branch=n.kids.length>0||!n.url, jump=active?n.url:!branch&&n.url;
   const item=make(jump?'a':'button','point'+(active?' point-focus':'')+(branch?' branch':''));
   if(jump)navigate(item,n);else item.onclick=()=>select(active?by.get(n.parent)||here:n);
   item.style.cssText='left:'+X+'px;top:'+Y+'px;width:'+w+'px';
   if(active&&n.id===root){let im=make('img');im.src='/assets/favicon-48.png';im.alt='';item.append(im)}
   const lbl=make('span','',n.label);item.append(lbl);
   if(!active&&branch)item.append(make('small','',String(n.kids.length)));
   item.title=n.label+' · '+(jump?'Open':'Explore');plane.append(item);
 }
 function draw(){
   plane.replaceChildren();view.querySelector('.map-pages')?.remove();view.classList.toggle('wide',all);
   const W=view.clientWidth,H=view.clientHeight;
   if(all){makeWide(W,H);return}
   const mobile=W<620;
   let targets=here.kids.length?here.kids:[...new Set([...here.links.keys(),...here.incoming.keys()])];
   if(!targets.length&&here.parent)targets=[by.get(here.parent)];
   view.querySelector('.map-pages')?.remove();
   const cap=mobile?8:10;
   if(targets.length>cap){
     const paging=make('div','map-pages'),n=Math.ceil(targets.length/cap);
     const prev=make('button','','‹'),next=make('button','','›');
     page=Math.min(page,n-1);
     prev.setAttribute('aria-label','Previous nodes');next.setAttribute('aria-label','Next nodes');
     prev.onclick=()=>{page=(page+n-1)%n;draw()};next.onclick=()=>{page=(page+1)%n;draw()};
     paging.append(prev,make('small','',(page+1)+' / '+n),next);view.append(paging);
     targets=targets.slice(page*cap,(page+1)*cap);
   }
   const count=targets.length, many=false, width=mobile?Math.min(140,(W-42)/2):Math.min(168,W*.24);
   const lines=make('div','threads');plane.append(lines);
   const pad=mobile?16:26, spanY=H-160;
   let d='',bound=0;
   for(let i=0;i<count;i++){
     const side=i%2?1:-1,rows=Math.ceil((count-i%2)/2),row=Math.floor(i/2);
     let X,Y;
     if(!mobile&&!many){
       const t=(row-(rows-1)/2)/Math.max(1,rows-1);
       X=side*(W/2-width/2-pad)*(1-.84*t*t);Y=t*spanY;
     }else{
       const top=Math.ceil(rows/2),up=row<top;
       X=side*(W/2-width/2-pad);
       Y=(up?-1:1)*(88+(up?top-1-row:row-top)*Math.min(72,(H/2-144)));
     }
     if(many)Y=(Y<0?-1:1)*(88+Math.max(0,(Math.abs(Y)-88)/Math.max(1,Math.min(72,(H/2-144))))*57);
     bound=Math.max(bound,Math.abs(Y)+37);
     d+='M0 0 C '+(mobile?0:X*.58)+' '+(mobile?Y*.6:0)+' '+(X*.42)+' '+Y+' '+X+' '+Y;
     graphNode(targets[i],X,Y,false,width);
   }
   lines.innerHTML='<svg width="1" height="1" overflow="visible" aria-hidden="true"><path d="'+d+'" fill="none" stroke="#656565" stroke-width="1.2"/></svg>';
   graphNode(here,0,0,true,mobile?170:Math.min(189,W*.28));base=Math.min(1,H/(2*bound));reset();
 }
 // The full tree uses leaf-weighted angular sectors. Draw the references below the branches.
 let ctx,canvas,points=[],size,hover=null;
 function makeWide(w,h){
   const old=$('canvas',view);if(old)old.remove();
   canvas=make('canvas');canvas.setAttribute('aria-label','Full network. Select a point to explore its branch or use the directory below.');
   view.prepend(canvas);size=[w,h];const d=Math.min(2,devicePixelRatio||1);
   canvas.width=w*d;canvas.height=h*d;ctx=canvas.getContext('2d');ctx.scale(d,d);
   function weigh(n){return n.weight=n.kids.length?n.kids.reduce((sum,c)=>sum+weigh(c),0):1}
   weigh(by.get(root));
   function place(n,start,span,depth){
     let theta=start+span/2;
     const r=depth===0?0:.105+depth*.174+(n.kids.length?0:.027*Math.sin(93*theta));
     n.gx=Math.cos(theta)*r*w*.56;n.gy=Math.sin(theta)*r*h*.51;
     n.level=depth;
     const cushion=depth===0?span*.073:0;
     for(const c of n.kids){const a=cushion+(span-cushion*n.kids.length)*c.weight/n.weight;place(c,start,a,depth+1);start+=a}
   }
   place(by.get(root),-Math.PI,Math.PI*2,0);
   hover=null;
   const extentX=Math.max(...nodes.map(n=>Math.abs(n.gx))),extentY=Math.max(...nodes.map(n=>Math.abs(n.gy)));
   base=Math.min(1,(w/2-14)/extentX,(h/2-30)/extentY);reset();
   function near(e){
     const rect=canvas.getBoundingClientRect();let min=16,m;
     for(const n of points){const dist=Math.hypot(e.clientX-rect.left-n.px,e.clientY-rect.top-n.py);if(dist<min){min=dist;m=n}}
     return m;
   }
   canvas.onpointermove=e=>{
     const n=near(e);if(hover===n||e.buttons)return;
     canvas.title=n?.label||'';canvas.style.cursor=n?'pointer':'grab';hover=n;paint()
   };
   canvas.onpointerleave=()=>{hover=null;if(all)paint()};
   canvas.onclick=e=>{const n=near(e);if(n)select(n)};
 }
 function paint(){
   const [w,h]=size;
   ctx.clearRect(0,0,w,h);const focus=hover||here;
   for(const n of nodes){n.px=w/2+x+n.gx*scale;n.py=h/2+y+n.gy*scale}
   for(const e of edges){
     const a=by.get(e.source),b=by.get(e.target);
     const along=focus===a||focus===b;
     if(a.px<0&&b.px<0||a.py<0&&b.py<0||a.px>w&&b.px>w||a.py>h&&b.py>h)continue;
     ctx.strokeStyle=along?'#ffffffaa':e.relation==='contains'?(hover?'#dddddd36':'#dddddd68'):(hover?'#ababab06':'#ababab0b');
     ctx.beginPath();ctx.moveTo(a.px,a.py);ctx.lineTo(b.px,b.py);ctx.stroke()
   }
   points=nodes.filter(n=>n.px>0&&n.px<w&&n.py>0&&n.py<h).sort((a,b)=>a.level-b.level);
   const boxes=[];
   for(const n of points){
     const active=focus===n;ctx.fillStyle=active||n.kids.length?'#fff':'#bdbdbd';
     ctx.beginPath();ctx.arc(n.px,n.py,active?7:n.kids.length?4.5:2.35,0,Math.PI*2);ctx.fill();
   }
   for(const n of [focus,...points.filter(n=>n!==focus)]){
     const active=focus===n;
     if(n.px<0||n.px>w||n.py<0||n.py>h)continue;
     if(!active&&n.level>1&&scale<(n.kids.length?1.35:2.5))continue;
     let text=n.label;ctx.font=(active?'bold 14':'12')+'px DM, sans-serif';
     if(ctx.measureText(text).width>Math.min(w-25,220)){
       while(text&&ctx.measureText(text+'…').width>Math.min(w-25,220))text=text.slice(0,-1);
       text+='…'
     }
     const tw=ctx.measureText(text).width+12;
     let L=Math.max(2,Math.min(w-tw-2,n.px-tw/2)),T;
     const trial=n.level===1?[7,-28,26,-48,45,-68]:[7,-28];
     for(const off of trial){
       const y=n.py+off;
       if(y<1||y+20>h||boxes.some(([l,t,r])=>Math.abs(t-y)<22&&l<L+tw&&r>L))continue;
       T=y;break
     }
     if(T==null)continue;
     if(T>n.py+8||T<n.py-29){ctx.strokeStyle='#ffffff8c';ctx.beginPath();ctx.moveTo(n.px,n.py);ctx.lineTo(n.px,T+10);ctx.stroke()}
     boxes.push([L,T,L+tw]);ctx.fillStyle='#0c0c0ce8';ctx.fillRect(L,T,tw,20);ctx.fillStyle='#fff';ctx.fillText(text,L+6,T+14)
   }
 }
 let drag,moved=false,pinch;
 const touches=new Map();
 function geometry(){
   const [a,b]=touches.values(),r=view.getBoundingClientRect();
   return {d:Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1])),cx:(a[0]+b[0]-r.width)/2-r.left,cy:(a[1]+b[1]-r.height)/2-r.top};
 }
 view.onpointerdown=e=>{
   if(e.target.closest('.zoom,.map-pages')||e.button!==0)return;
   touches.set(e.pointerId,[e.clientX,e.clientY]);
   if(touches.size===1){moved=false;drag={id:e.pointerId,sx:e.clientX,sy:e.clientY,x,y}}
   else{drag=null;pinch=geometry();moved=true;for(const id of touches.keys())view.setPointerCapture(id)}
 };
 view.addEventListener('click',e=>{if(moved&&e.detail){e.preventDefault();e.stopPropagation();moved=false}},true);
 view.onpointermove=e=>{
   if(!touches.has(e.pointerId))return;
   touches.set(e.pointerId,[e.clientX,e.clientY]);
   if(touches.size>1){
     const g=geometry();
     x+=g.cx-pinch.cx;y+=g.cy-pinch.cy;zoomBy(g.d/pinch.d,g.cx,g.cy);pinch=g;return
   }
   if(drag?.id!==e.pointerId)return;let dx=e.clientX-drag.sx,dy=e.clientY-drag.sy;if(!moved&&Math.hypot(dx,dy)<6)return;moved=true;view.setPointerCapture(e.pointerId);x=drag.x+dx;y=drag.y+dy;move()};
 view.onpointercancel=view.onpointerup=e=>{
    touches.delete(e.pointerId);drag=null;
    if(touches.size===1){const [id,[sx,sy]]=touches.entries().next().value;drag={id,sx,sy,x,y}}
 };
 view.onwheel=e=>{if(!e.ctrlKey&&!e.metaKey)return;e.preventDefault();const r=view.getBoundingClientRect();zoomBy(Math.exp(-e.deltaY*.003),e.clientX-r.x-r.width/2,e.clientY-r.y-r.height/2)};
 $('.zoom').querySelectorAll('button').forEach((b,i)=>b.onclick=()=>i===1?reset():zoomBy(i===0?.76:1.32));
 $('#root-map').onclick=()=>select(by.get(root));$('#back-map').onclick=()=>{const prev=historyList.pop();if(prev)select(prev[0],false,prev[1])};
 $('#all-map').onclick=()=>select(here,true,!all);
 search.oninput=()=>{
   const term=search.value.trim().toLowerCase();results.hidden=!term;results.replaceChildren();if(!term)return;
   const hits=nodes.map(n=>[n,[n.label,n.description,trail(n),n.url].join(' ').toLowerCase().indexOf(term)]).filter(([,k])=>k>=0).sort((a,b)=>a[1]-b[1]);
   if(hits.length===0)results.textContent='No match. Try a name or a title.';
   for(const [n] of hits.slice(0,45))results.append(button(n,by.get(n.parent)?.label||'Home'))
 };
 search.onkeydown=e=>{if(e.key==='Enter'&&!results.hidden)$('button',results)?.click();if(e.key==='Escape')results.hidden=true};
 search.onfocus=search.oninput;
 document.addEventListener('click',e=>{
   if(!e.target.closest('.map-find'))results.hidden=true;
   const b=e.target.closest('[data-focus]');if(!b)return;
   select(by.get(b.dataset.focus));atlas.scrollIntoView()
 });
 atlas.hidden=false;document.body.classList.add('map-live');inspect();
 let timer=0;new ResizeObserver(()=>{cancelAnimationFrame(timer);timer=requestAnimationFrame(draw)}).observe(view);draw();
}).catch(()=>{ $('#atlas').hidden=true;document.body.classList.remove('map-live') });
})();
