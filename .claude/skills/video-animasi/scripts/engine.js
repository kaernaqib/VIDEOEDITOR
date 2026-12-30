// Enjin: semua gerakan ialah fungsi masa, seek(t) -> satu frame.
const NS='http://www.w3.org/2000/svg',gen=rough.generator(),$=(h)=>{const d=document.createElement('div');d.innerHTML=h;return d.firstElementChild};
const C=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ease=x=>1-Math.pow(1-C(x),3),back=x=>{x=C(x);const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const anims=[],tone={red:'#d3202b',gray:'#9a9a9a',dark:'#3a3a3a',skin:'#d9d9d9'},base={red:'#ef4a50',gray:'#e4e4e4',dark:'#5a5a5a',skin:'#fafafa',white:'#fff'};
const TH=JOB.theme||{};for(const k in TH.css||{})document.documentElement.style.setProperty('--'+k,TH.css[k]);Object.assign(tone,TH.tone);Object.assign(base,TH.base);const PEN=TH.pen||'#c8101c',PENG=TH.penGaris||'#8d1016';
let seed=7;
function drawing(svg,shapes,t0,dur){ // lukis strok demi strok dengan pen
  const segs=[];
  for(const s of shapes){const g=document.createElementNS(NS,'g');g.setAttribute('transform',`translate(${s.tx||0},${s.ty||0}) scale(${s.s||1})`);svg.append(g);
    if(s.text){const e=document.createElementNS(NS,'text');e.textContent=s.text;e.setAttribute('x',s.x);e.setAttribute('y',s.y);e.setAttribute('text-anchor','middle');e.setAttribute('style',`font:900 ${s.size}px N;fill:${s.col||'#333'}`);g.append(e);segs.push({e,txt:1,w:90,s,x:s.x,y:s.y});continue}
    let b=null;if(s.fill){b=document.createElementNS(NS,'path');b.setAttribute('d',s.d);b.setAttribute('fill',base[s.fill]);g.append(b)}
    const o={seed:seed++,roughness:s.r??.9,bowing:.8,stroke:s.stroke||'#2f2f2f',strokeWidth:s.sw||3.4};
    if(s.fill&&tone[s.fill])Object.assign(o,{fill:tone[s.fill],fillStyle:'hachure',hachureGap:s.gap||8,fillWeight:1.5,hachureAngle:s.ang??-50});
    let paths=gen.toPaths(gen.path(s.d,o));paths=[...paths.filter(p=>p.stroke!=o.stroke||p.strokeWidth==1.5),...paths.filter(p=>!(p.stroke!=o.stroke||p.strokeWidth==1.5))];
    let first=true;for(const p of paths){const hatch=p.strokeWidth==1.5;for(const m of p.d.split(/(?=M)/)){if(m.trim().length<4)continue;const e=document.createElementNS(NS,'path');
      e.setAttribute('d',m);e.setAttribute('fill','none');e.setAttribute('stroke',p.stroke);e.setAttribute('stroke-width',p.strokeWidth);e.setAttribute('stroke-linecap','round');g.append(e);
      const L=e.getTotalLength();if(L<.5){e.remove();continue}e.style.strokeDasharray=L+' '+(L+9);segs.push({e,L,w:L*(s.s||1)*(hatch?.12:1),s,b:first?b:null});first=false}}}
  let tot=0;for(const q of segs){q.a=tot;tot+=q.w}
  const pen=document.createElementNS(NS,'g');pen.innerHTML='<path d="M0 0L10 -34L30 -22Z" fill="'+PEN+'"/><path d="M10 -34L46 -96L68 -82L30 -22Z" fill="#fff" stroke="'+PENG+'" stroke-width="4"/><path d="M34 -50C20 -74 36 -112 70 -140C104 -168 142 -150 134 -116C126 -82 92 -58 72 -46C58 -38 42 -38 34 -50Z" fill="#fff" stroke="'+PENG+'" stroke-width="4"/>';svg.append(pen);
  const at=u=>{u=C(u)*tot;let q=segs.find(q=>u<=q.a+q.w)||segs.at(-1);const f=C((u-q.a)/q.w);const p=q.txt?{x:q.x+(f-.5)*80,y:q.y}:q.e.getPointAtLength(f*q.L);const k=q.s;return[(k.tx||0)+(k.s||1)*p.x,(k.ty||0)+(k.s||1)*p.y]};
  anims.push(t=>{const u=(t-t0)/dur;for(const q of segs){const f=C((u*tot-q.a)/q.w);if(q.txt)q.e.style.opacity=f;else{q.e.style.strokeDashoffset=q.L*(1-f);q.e.style.opacity=f>0?1:0}if(q.b)q.b.style.opacity=C(f*3)}
    if(u>-.02&&u<1.06){let x=0,y=0,n=0;for(let i=-6;i<=6;i++){const p=at(u+i*.007);x+=p[0];y+=p[1];n++}pen.style.opacity=u>1?C(1-(u-1)/.06):1;pen.setAttribute('transform',`translate(${x/n},${y/n})`)}else pen.style.opacity=0})}
const words=JOB.words,W=(s,after=0)=>{const w=words.find(w=>w.s>=after-.01&&w.w.toLowerCase().includes(s.toLowerCase()));if(!w)throw'tiada '+s;return w.s};
const root=document.getElementById('root'),sfx=[];
function scene(a,b,build){const el=$('<div class=sc></div>');root.append(el);build({el,a,b,
  text(html,top,size,at,o={}){const e=$(`<div class=t style="top:${top}px;font-size:${size}px;${o.css||''}">${html}</div>`);el.append(e);if(at!=null){pop(e,at,o);sfx.push({t:at,k:'pop'})}return e},
  pic(top,shapes,at,dur,h=600){const e=$(`<div class=pic style="top:${top}px;height:${h}px"><svg viewBox="0 0 860 ${h}" width=860 height=${h}></svg></div>`);el.append(e);pop(e,at,{y:40});drawing(e.firstElementChild,shapes,at+.12,dur);if(at+dur>0)sfx.push({t:Math.max(0,at+.12),k:'pen',d:dur+Math.min(0,at+.12)});return e},
  stamp(txt,x,y,at,rot=-9,size=104){const e=$(`<div class=stamp style="left:${x}px;top:${y}px;font-size:${size}px">${txt}</div>`);el.append(e);sfx.push({t:at+.12,k:'stamp'});anims.push(t=>{const p=C((t-at)/.16);e.style.opacity=C(p*2);e.style.transform=`rotate(${rot}deg) scale(${1+1.1*(1-p)*(1-p)})`})}});
  if(a>0)sfx.push({t:a-.12,k:'whoosh'});
  anims.push(t=>{const v=(a<=0?1:C((t-a)/.25))*(b>=JOB.dur?1:C((b-t)/.2));el.style.opacity=v;el.style.display=v>0?'':'none';el.style.transform=`scale(${1+.045*C((t-a)/(b-a))})`})}
function pop(e,at,o={}){anims.push(t=>{const p=(t-at)/.32;e.style.opacity=C(p*2);e.style.transform=`translateY(${(o.y??26)*(1-ease(p))}px) scale(${.86+.14*back(p)})`})}
SCENES();
const sub=document.getElementById('sub');document.getElementById('disc').textContent=JOB.disc;
const groups=JOB.groups.map(g=>({...g,el:null}));for(const g of groups){g.el=$('<div></div>');g.sp=words.slice(g.i,g.j).map(w=>{const s=document.createElement('span');s.textContent=w.w+' ';g.el.append(s);return{s,w}})}
let cur=null;
anims.push(t=>{let g=groups.findLast(g=>t>=words[g.i].s-.25)||groups[0];if(g!==cur){sub.replaceChildren(g.el);cur=g}
  for(const{s,w}of g.sp){const p=C((t-w.s+.04)/.12);s.style.opacity=.38+.62*p;s.style.color=p>0&&JOB.kuning.includes(w.w.toLowerCase().replace(/[^a-z-]/g,''))?'#ffe08a':'#fff'}
  document.getElementById('bg').style.transform=`translate(${(t*9)%48}px,0)`;document.querySelector('#bar i').style.width=100*C(t/JOB.dur)+'%'});
window.seek=t=>anims.forEach(f=>f(t));window.SFX=sfx;
window.ready=Promise.all([document.fonts.load('900 40px N'),document.fonts.load('600 40px N'),...[...document.images].map(i=>i.decode())]).then(()=>seek(0));
