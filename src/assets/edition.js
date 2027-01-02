(() => {
 const holder=document.querySelector('.hub-tree');
 if(!holder)return;
 const canvas=holder.querySelector('canvas'),ctx=canvas.getContext('2d');
 const still=matchMedia('(prefers-reduced-motion: reduce)');
 const branches=JSON.parse(holder.dataset.branches);
 let dx=0,dy=0;
 function draw(){
   const w=holder.clientWidth,ht=holder.clientHeight,px=Math.min(2,devicePixelRatio);
   canvas.width=w*px;canvas.height=ht*px;ctx.setTransform(px,0,0,px,w*px/2,ht*px/2);
   const pos=(a,r,x=0,y=0)=>[x+r*w*Math.cos(a)+dx*r*28,y+r*ht*Math.sin(a)+dy*r*28];
   function line(a,b,alpha){
     ctx.strokeStyle='rgba(220,220,220,'+alpha+')';ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.stroke()
   }
   function point(p,r){ctx.fillStyle=r>=4?'#fff':'#c9c9c9';ctx.beginPath();ctx.arc(...p,r,0,Math.PI*2);ctx.fill()}
   const roots=branches.map((len,i)=>pos(2*i*Math.PI/branches.length+.16,.275));
   roots.forEach((p,i)=>{
     line([0,0],p,.63);
     const count=branches[i],a=i*2*Math.PI/branches.length+.16;
     for(let j=0;j<count;j++){
       const t=a+j*2.399,r=.16*Math.sqrt((j+1)/count);
       const next=pos(t,r,...p);
       line(p,next,.34);point(next,1.45+j%4*.42);
       if(j%5===0)line(next,roots[(i+1)%roots.length],.17)
     }
     point(p,4.9)
   })
 }
 new ResizeObserver(draw).observe(holder);
 holder.onpointermove=e=>{
   if(still.matches||e.pointerType==='touch')return;
   const b=holder.getBoundingClientRect();dx=(e.clientX-b.left)/b.width-.5;dy=(e.clientY-b.top)/b.height-.5;
   requestAnimationFrame(draw)
 };
 holder.onpointerleave=()=>{dx=dy=0;draw()};
})();
(() => {
 const more=document.querySelector('header .more-pages');
 document.addEventListener('click',e=>{if(more && !more.contains(e.target))more.open=false});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&more?.open)more.open=false});
 const book=document.querySelector('.book-body');
 if(!book)return;
 const chapters=[...book.querySelectorAll('.leaf')],sel=book.querySelector('select'),links=[...book.querySelectorAll('nav a')];
 function get(k){try{return localStorage.getItem('xalphyn:book:'+k)}catch{}}
 function set(k,v){try{localStorage.setItem('xalphyn:book:'+k,v)}catch{}}
 sel.onchange=()=>{
   if(location.hash==='#'+sel.value)document.getElementById(sel.value).scrollIntoView();
   else location.hash=sel.value;
 };
 for(const [name,key] of [['font','large'],['light','light']]){
   const b=book.querySelector('[data-'+name+']');
   function apply(value){book.classList.toggle(key,value);b.setAttribute('aria-pressed',String(value))}
   apply(get(key)==='true');
   b.onclick=()=>{
     const line=110;
     const section=chapters.find(c=>c.getBoundingClientRect().bottom>line)||chapters.at(-1);
     const marker=Array.from(section.children).find(c=>c.getBoundingClientRect().bottom>line)||section;
     const before=marker.getBoundingClientRect();
     const ratio=Math.max(0,Math.min(1,(line-before.top)/Math.max(1,before.height)));
     const y=before.top+ratio*before.height;
     apply(!book.classList.contains(key));set(key,book.classList.contains(key));
     const after=marker.getBoundingClientRect();
     window.scrollTo({top:scrollY+after.top+ratio*after.height-y,behavior:'instant'});
     read()
   }
 }
 const last=chapters.find(e=>e.id===get('section'));
 if(last){
   const a=document.createElement('a');a.href='#'+last.id;a.className='resume-link';
   a.textContent='Resume · '+last.querySelector('h2').textContent;
   document.querySelector('.paperlinks').after(a)
 }
 let n=-1,scheduled=false;
 function read(){
    scheduled=false;
    const line=Math.min(200,innerHeight*.3);
    if(book.getBoundingClientRect().top>line)return;
    let i=0;while(i+1<chapters.length&&chapters[i+1].getBoundingClientRect().top<=line)i++;
    if(n!==i){
      links[n]?.removeAttribute('aria-current');n=i;sel.selectedIndex=i;
      const l=links[n],nav=l.parentElement;l.setAttribute('aria-current','location');
      const r=l.getBoundingClientRect(),frame=nav.getBoundingClientRect();
      if(r.top<frame.top||r.bottom>frame.bottom)nav.scrollTop+=r.top-frame.top-frame.height/3;
      set('section',chapters[n].id)
    }
 }
 addEventListener('scroll',()=>{if(!scheduled){scheduled=true;requestAnimationFrame(read)}},{passive:true});
 const initial=chapters.find(c=>'#'+c.id===location.hash);
 let userAction=false;
 if(initial){
   for(const type of ['wheel','pointerdown','keydown','touchstart'])addEventListener(type,()=>{userAction=true},{once:true,passive:true});
   const settle=()=>{if(!userAction&&location.hash==='#'+initial.id)initial.scrollIntoView({behavior:'instant'});read()};
   document.fonts.ready.then(()=>requestAnimationFrame(settle));
   addEventListener('load',settle,{once:true});
 }
 addEventListener('pageshow',read);read()
})();
