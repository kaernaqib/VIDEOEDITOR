// Lukisan yang dikongsi semua video. fill "red" = warna aksen (ikut JOB.theme).
const R=(x,y,w,h,r=0)=>r?`M${x+r} ${y}L${x+w-r} ${y}Q${x+w} ${y} ${x+w} ${y+r}L${x+w} ${y+h-r}Q${x+w} ${y+h} ${x+w-r} ${y+h}L${x+r} ${y+h}Q${x} ${y+h} ${x} ${y+h-r}L${x} ${y+r}Q${x} ${y} ${x+r} ${y}Z`:`M${x} ${y}L${x+w} ${y}L${x+w} ${y+h}L${x} ${y+h}Z`;
const O=(x,y,a,b=a)=>`M${x-a} ${y}C${x-a} ${y-b*1.33} ${x+a} ${y-b*1.33} ${x+a} ${y}C${x+a} ${y+b*1.33} ${x-a} ${y+b*1.33} ${x-a} ${y}Z`;
const plus=(x,y,s)=>`M${x-s} ${y-3*s}L${x+s} ${y-3*s}L${x+s} ${y-s}L${x+3*s} ${y-s}L${x+3*s} ${y+s}L${x+s} ${y+s}L${x+s} ${y+3*s}L${x-s} ${y+3*s}L${x-s} ${y+s}L${x-3*s} ${y+s}L${x-3*s} ${y-s}L${x-s} ${y-s}Z`;
// kad: asal di penjuru kiri atas, 300x190
const kad=(tx,ty,s,label,merah)=>[{d:R(0,0,300,190,20),fill:'white',sw:4},{d:R(4,4,292,46,16),fill:merah?'red':'dark',gap:5},{d:plus(48,112,10),fill:'red',gap:5},{text:label,x:190,y:108,size:32},{d:'M100 134L280 134'},{d:'M100 158L230 158'}].map(o=>({tx,ty,s,...o}));
// orang: kaki di y=0, tinggi ~400
function kepala(mood){return[{d:'M-14 -300L-14 -268L14 -268L14 -300',fill:'skin',gap:12},{d:'M-40 -352C-42 -306 -22 -286 0 -286C22 -286 42 -306 40 -352C38 -392 -38 -392 -40 -352Z',fill:'white'},
 {d:'M-43 -346C-56 -402 -20 -418 6 -412C40 -414 54 -382 43 -344C38 -358 34 -368 26 -374C6 -366 -18 -366 -30 -376C-36 -366 -40 -358 -43 -346Z',fill:'dark',gap:4,ang:-70},
 {d:O(-15,-340,2.6),fill:'dark',gap:3,sw:2.6,r:.3},{d:O(15,-340,2.6),fill:'dark',gap:3,sw:2.6,r:.3},
 {d:mood=='sedih'?'M-24 -350L-9 -355':'M-24 -354Q-16 -360 -8 -354',sw:2.8,r:.4},{d:mood=='sedih'?'M9 -355L24 -350':'M8 -354Q16 -360 24 -354',sw:2.8,r:.4},{d:'M0 -336L-4 -322L3 -321',sw:2.2,r:.4},
 {d:mood=='sedih'?'M-11 -303Q0 -312 11 -303':'M-14 -311Q0 -296 14 -311',sw:3,r:.4}]}
function orangKotak(tx,ty,s){return[
 {d:'M-38 -150L-34 -12L-6 -12L0 -120L6 -12L34 -12L38 -150Z',fill:'gray',gap:7},{d:'M-36 -12L-6 -12L-6 0L-52 0Q-52 -10 -36 -12Z',fill:'dark',gap:4},{d:'M6 -12L36 -12Q52 -10 52 0L6 0Z',fill:'dark',gap:4},
 {d:'M-20 -274Q-58 -268 -62 -240L-42 -140L42 -140L62 -240Q58 -268 20 -274L0 -256Z',fill:'red',gap:7},...kepala('sedih'),
 {d:'M-60 -238L-74 -180L-52 -160L-40 -176',fill:'red',gap:7},{d:'M60 -238L74 -180L52 -160L40 -176',fill:'red',gap:7},
 {d:'M22 -204L30 -246',sw:3},{d:'M30 -246C14 -250 14 -268 24 -270C34 -266 36 -254 30 -246Z',fill:'gray',gap:6},{d:'M30 -246C46 -246 50 -262 44 -268C32 -266 30 -256 30 -246Z',fill:'gray',gap:6},
 {d:R(-32,-240,32,40),fill:'white',sw:2.8},{d:'M-58 -206L58 -206L50 -120L-50 -120Z',fill:'gray',gap:10,ang:40},{d:O(-52,-160,9),fill:'white'},{d:O(52,-160,9),fill:'white'}].map(o=>({tx,ty,s,...o}))}
function orangJalan(tx,ty,s){return[
 {d:'M-46 -262Q-84 -258 -84 -220L-80 -150Q-60 -142 -44 -150Z',fill:'dark',gap:6},
 {d:'M-34 -146L-60 -76L-96 -20L-72 -6L-30 -66L-2 -130Z',fill:'gray',gap:7},{d:'M-96 -20L-72 -6L-80 6Q-104 2 -112 -14Z',fill:'dark',gap:4},
 {d:'M-10 -146L26 -76L42 -14L70 -14L56 -86L36 -150Z',fill:'gray',gap:7},{d:'M42 -14L70 -14Q92 -10 94 0L42 0Z',fill:'dark',gap:4},
 {d:'M-18 -274Q-50 -268 -52 -240L-40 -140L40 -140L52 -240Q48 -268 18 -274L0 -258Z',fill:'red',gap:7},...kepala('happy'),
 {d:'M-46 -240L-72 -190L-50 -150L-36 -160L-50 -190L-32 -220Z',fill:'red',gap:7},{d:'M44 -246L84 -218L122 -240L132 -226L86 -194L40 -214Z',fill:'red',gap:7}].map(o=>({tx,ty,s,...o}))
 .concat(kad(tx+118*s,ty-330*s,s*.62,'PERSONAL',1)).concat([{d:O(127,-234,11),fill:'white',tx,ty,s}])}
function bangunan(tx,ty){const a=[{d:R(0,0,250,400),fill:'gray',gap:16},{d:R(24,-34,202,34),fill:'red',gap:7}];for(let r=0;r<4;r++)for(let c=0;c<3;c++)a.push({d:R(28+c*72,34+r*68,46,42),fill:'white',sw:2.8});a.push({d:R(95,318,60,82),fill:'dark',gap:5});return a.map(o=>({tx,ty,...o}))}
const tick='<svg width=62 height=62 viewBox="0 0 62 62" style="vertical-align:-8px;margin-right:18px"><path d="M8 34L24 50L55 12" fill=none stroke=#fff stroke-width=9 stroke-linecap=round /></svg>';
const silang='<svg width=54 height=54 viewBox="0 0 54 54" style="vertical-align:-4px;margin-right:20px"><path d="M8 8L46 46M46 8L8 46" fill=none stroke=#fff stroke-width=9 stroke-linecap=round /></svg>';
const kiri='text-align:left;left:150px';

// --- pembantu dan lukisan tambahan (makanan, perut, sitrus)
const T=(tx,ty,s,a)=>a.map(o=>({...o,tx:tx+(o.tx||0)*s,ty:ty+(o.ty||0)*s,s:s*(o.s||1)}));
const pinggan=[{d:O(0,0,128),fill:'white',sw:4},{d:O(0,0,100),sw:2.4}];
const timun=(x,y)=>[{d:O(x,y,25),fill:'red',gap:5,sw:3},{d:O(x,y,17),fill:'white',sw:2},{d:`M${x-6} ${y-5}l3 5M${x+5} ${y-6}l-2 5M${x} ${y+5}l1 5`,sw:2,r:.3}];
const roti=[...pinggan,{d:'M-62 -52Q0 -70 60 -54Q74 0 62 54Q0 70 -60 56Q-74 0 -62 -52Z',fill:'gray',gap:7},{d:'M-36 -30Q0 -44 36 -28Q46 6 30 32Q-4 42 -30 28Q-40 2 -20 -14Q2 -24 18 -10Q22 10 2 14',sw:3}];
const kandar=[...pinggan,{d:'M-78 10Q-70 -62 -10 -62Q40 -58 44 2Q0 34 -78 10Z',fill:'white'},{d:'M-50 -14l8 -6M-26 -34l8 4M-4 -14l8 -6M-30 0l9 3M14 -30l6 6',sw:2.4},{d:'M-60 26Q-10 54 60 22Q70 56 20 74Q-40 76 -60 26Z',fill:'dark',gap:5},{d:'M22 -22Q50 -62 78 -30Q88 2 56 12L38 34L26 26L36 6Q18 0 22 -22Z',fill:'gray',gap:6}];
const maggi=[...pinggan,{d:'M-74 6Q-60 -58 0 -62Q70 -56 76 4Q64 62 0 66Q-66 60 -74 6Z',fill:'gray',gap:12},{d:'M-60 -8Q-30 -40 0 -10T56 -14M-62 14Q-34 -14 -4 14T62 12M-46 38Q-20 12 6 38T48 36M-34 -36Q-10 -56 14 -36T44 -36',sw:3.4},{d:O(20,-6,26,22),fill:'white',sw:3},{d:O(22,-6,10),fill:'dark',gap:4,sw:2}];
const lemak=[...pinggan,{d:'M-60 0Q-52 -66 0 -68Q50 -62 52 -2Q0 24 -60 0Z',fill:'white'},{d:'M-34 -24l8 -6M-10 -46l8 4M10 -22l8 -6M-12 -8l9 3M28 -38l6 6',sw:2.4},{d:'M-70 22Q-30 10 -14 30Q-10 62 -46 64Q-78 52 -70 22Z',fill:'dark',gap:4},{d:O(14,50,24,19),fill:'white',sw:3},{d:O(14,50,10),fill:'gray',gap:4,sw:2}];
const teh=[{d:'M0 0L78 0L68 128L10 128Z',fill:'gray',gap:9},{d:'M2 22Q38 34 76 22'},{d:'M78 24Q112 28 104 62Q96 88 72 84',sw:5}];
const daun=(x,y,s,f='red')=>T(x,y,s,[{d:'M-14 150Q-70 90 -62 20L-44 14Q-34 80 0 130Z',fill:'white'},{d:'M-46 34Q-124 40 -122 -28Q-112 -84 -66 -84Q-24 -60 -46 34Z',fill:f,gap:7},{d:'M14 150Q70 90 62 20L44 14Q34 80 0 130Z',fill:'white'},{d:'M46 34Q124 40 122 -28Q112 -84 66 -84Q24 -60 46 34Z',fill:f,gap:7},{d:'M-12 150Q-22 60 -8 0L10 0Q22 60 14 150Z',fill:'white'},{d:'M0 30Q-74 10 -66 -62Q-58 -128 0 -140Q60 -128 68 -62Q74 10 0 30Z',fill:f,gap:7},{d:'M0 28L0 -110M0 -20L-36 -52M0 -20L36 -52M0 -62L-26 -90M0 -62L26 -90',sw:3}]);
// bakteria baik: kapsul berwajah
const bakteria=(x,y,s,m)=>T(x,y,s,[{d:'M-78 10Q-104 -8 -112 14T-138 20M78 10Q104 28 112 6T138 2',sw:3.4},{d:'M-40 -46L40 -46Q86 -46 86 0Q86 46 40 46L-40 46Q-86 46 -86 0Q-86 -46 -40 -46Z',fill:'red',gap:8,sw:4},{d:O(-24,-8,12),fill:'white',sw:2.6,r:.4},{d:O(24,-8,12),fill:'white',sw:2.6,r:.4},{d:O(-22,-7,4.5),fill:'dark',gap:3,sw:2.4,r:.3},{d:O(26,-7,4.5),fill:'dark',gap:3,sw:2.4,r:.3},m=='lapar'?{d:O(0,22,10,9),fill:'dark',gap:3,sw:3}:{d:'M-16 14Q0 34 16 14',sw:4,r:.4}]);
const mangkuk=(x,y,s,f)=>T(x,y,s,[...(f?[{d:'M-54 0Q-50 -34 -22 -30Q-6 -54 16 -32Q48 -38 54 0Z',fill:'red',gap:6}]:[]),{d:'M-70 0L70 0Q62 58 24 62L-24 62Q-62 58 -70 0Z',fill:'gray',gap:9}]);
const badan=(x,y,s,mood,angkat)=>T(x,y,s,[{d:'M-24 -274Q-84 -266 -90 -210L-84 -90L84 -90L90 -210Q84 -266 24 -274L0 -254Z',fill:'dark',gap:8},...kepala(mood),...(angkat?[{d:'M62 -256L104 -330L132 -318L92 -210Z',fill:'dark',gap:7},{d:O(122,-338,16),fill:'white'}]:[])]);
const foto=(e,src,x,y,w,h,t,o={})=>{const i=$(`<img src="${src}" style="position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;object-fit:cover;object-position:${o.pos||'50% 50%'};border-radius:${o.r??22}px">`);e.prepend(i);if(t!=null){pop(i,t,{y:40});sfx.push({t:Math.max(0,t),k:'pop'})}return i};
// buah sitrus separuh
const sitrus=(x,y,s)=>T(x,y,s,[{d:O(0,0,90),fill:'red',gap:7,sw:4},{d:O(0,0,70),fill:'white',sw:3},...[0,60,120,180,240,300].map(a=>{const p=(r,d)=>`${(r*Math.cos((a+d)*Math.PI/180)).toFixed(1)} ${(r*Math.sin((a+d)*Math.PI/180)).toFixed(1)}`;return{d:`M${p(12,0)}L${p(58,-22)}Q${p(68,0)} ${p(58,22)}Z`,fill:'red',gap:6,sw:2.6}})]);
const biji=(x,y,s,f='red')=>T(x,y,s,[{d:O(0,0,46,28),fill:f,gap:6,sw:4}]);
const tandas=(x,y,s)=>T(x,y,s,[{d:R(40,-230,110,190,14),fill:'white',sw:4.4},{d:'M78 -196L112 -196',sw:6},{d:'M-120 -40L150 -40Q150 40 70 76L84 150L-34 150L-24 78Q-112 48 -120 -40Z',fill:'gray',gap:11,sw:4.4},{d:'M-134 -62L156 -62L156 -40L-134 -40Z',fill:'white',sw:4.4}]);
const anak=(x1,y1,x2,y2)=>({d:`M${x1} ${y1}L${x2} ${y2}M${x2-28} ${y2-24}L${x2} ${y2}L${x2-28} ${y2+24}`,sw:7});
const putih=(s,y,h)=>{const e=$(`<div class=pic style="top:${y}px;height:${h}px;overflow:hidden"></div>`);s.el.append(e);return e};
// kad nama 3D di hujung + butang. t = masa kad masuk, tb = masa butang keluar
function kadNama(s,o){const wajah=JOB.photo?`<img src="${JOB.photo}">`:`<div style="width:250px;height:323px;margin:56px 30px 34px;border-radius:24px;border:5px solid #fff;background:#f4f4f4;color:var(--aksen);font-size:190px;line-height:300px;letter-spacing:0">${o.nama[0]}</div>`;
 const wa='<svg width=58 height=58 viewBox="0 0 58 58" style="vertical-align:-9px;margin-right:14px"><circle cx=29 cy=29 r=29 fill=#22c25e /><path d="M20 15C15 18 16 26 24 34C32 42 40 43 43 38L36 31L32 34C29 33 25 29 24 26L27 22Z" fill=#fff /></svg>';
 const c=$(`<div id=card><div class=l>${wajah}<span style="font-size:27px;letter-spacing:1px">${o.gelaran}</span></div><div class=r><div style="font-weight:900;font-size:76px;line-height:1;white-space:nowrap">${o.nama}</div><div style="width:100px;height:8px;border-radius:8px;background:${tone.red};margin:22px 0 28px"></div><div style="font-weight:600;font-size:33px;color:#666;white-space:nowrap">${o.baris}</div><div style="font-weight:900;font-size:58px;margin:44px 0 18px;white-space:nowrap">${wa}${o.telefon}</div><div style="font-weight:600;font-size:31px;color:#666">${o.nota}</div></div></div>`);s.el.append(c);
 anims.push(t=>{const p=ease((t-o.t)/.7),w=C((t-o.t-.7)/.6);c.style.opacity=C((t-o.t)*8);c.style.transform=`perspective(1700px) translateX(${900*(1-p)}px) rotateY(${-75*(1-p)+w*5*Math.sin((t-o.t)*1.6)}deg) rotateX(${w*2*Math.sin(t*1.1)}deg)`});
 const b=$(`<div id=btn>${o.butang}</div>`);s.el.append(b);sfx.push({t:o.tb,k:'pop'});anims.push(t=>{const p=(t-o.tb)/.32;b.style.opacity=C(p*2);b.style.transform=`scale(${(.8+.2*back(p))*(1+.025*Math.sin(Math.max(0,t-o.tb)*5))})`})}
