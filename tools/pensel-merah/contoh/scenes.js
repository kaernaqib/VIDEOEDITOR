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
function SCENES(){
 const s2=W('ramai')-.3,s3=W('esok')-.28,s4=W('masa',W('situ'))-.3,s5=W('jadi',W('terhad'))-.12,s6=W('nak',W('mana-mana'))-.28;
 scene(0,s2,s=>{s.text('AKU DAH ADA',190,84,-1,{css:'opacity:.9'});s.text('<span class=k>MEDICAL CARD</span>',292,104,-1);s.text('COMPANY.',440,92,-1);
  const n=W('buat');s.pic(610,[{d:'M330 0L400 118',sw:9},{d:'M530 0L460 118',sw:9},{d:R(395,104,70,34,8),fill:'dark',gap:5},...kad(180,136,1.67,'COMPANY',0)],-.75,1.9,500);
  s.text('BUAT APA AMBIL <span class=k>PERSONAL?</span>',1195,57,n)});
 scene(s2,s3,s=>{const q=s.text('RAMAI TANYA NI',112,46,W('ramai')-.1);const jw=W('jawapan');s.text('JAWAPAN DIA:',112,46,jw);anims.push(t=>{if(t>=jw-.05)q.style.opacity=0});s.text('KAD TU',180,88,W('kad',s2));s.text('<span class=k>COMPANY PUNYA</span>',286,100,W('company',s2));
  s.pic(490,[...bangunan(90,130),{d:'M340 260C400 180 440 330 505 262',sw:5},...kad(500,210,1,'COMPANY',0)],s2+.35,2.6);
  s.text('BUKAN AWAK PUNYA',1170,76,W('bukan',s2))});
 scene(s3,s4,s=>{s.text(silang+'BERHENTI KERJA',160,72,W('berhenti'),{css:kiri});s.text(silang+'KENA BUANG',264,72,W('kena',s3),{css:kiri});s.text(silang+'PENCEN',368,72,W('pencen'),{css:kiri});
  s.pic(530,[{d:R(90,70,230,470),fill:'gray',gap:14},{d:'M112 92L250 128L250 560L112 540Z',fill:'white'},{d:O(230,340,8),fill:'dark',gap:4},{d:'M40 545L820 545',sw:4},...orangKotak(520,545,1.18),{d:'M650 330L760 330M735 308L762 330L735 352',sw:6}],s3+.2,2.7);
  s.stamp('KAD HABIS',240,1130,W('habis'),-6)});
 scene(s4,s5,s=>{s.text('BARU NAK CARI',160,76,s4+.12);s.text('<span class=k>PERSONAL?</span>',256,100,W('personal',s4));
  s.pic(450,[{d:R(120,60,330,430,18),fill:'red',gap:9},{d:R(145,100,280,365),fill:'white'},{d:R(225,36,120,50,12),fill:'dark',gap:5},{text:'REKOD SAKIT',x:285,y:160,size:34},{d:plus(285,215,11),fill:'red',gap:5},{d:'M175 285L395 285'},{d:'M175 325L395 325'},{d:'M175 365L340 365'},{d:'M175 405L380 405'},
   {d:'M560 90C540 220 570 290 630 290C690 290 720 220 700 90',sw:8},{d:'M630 290C630 420 700 450 740 390',sw:8},{d:O(752,350,40),fill:'gray',gap:7},{d:O(752,350,22),fill:'white'},{d:O(558,84,10),fill:'dark',gap:4},{d:O(702,84,10),fill:'dark',gap:4}],s4+.3,2.2,530);
  s.text(silang+'UMUR DAH NAIK',1030,68,W('umur'),{css:kiri});s.text(silang+'ADA REKOD SAKIT',1130,68,W('rekod'),{css:kiri});
  s.stamp('PILIHAN TERHAD',150,1235,W('pilihan')+.1,-4,84)});
 scene(s5,s6,s=>{s.text(tick+'GUNA JE KAD COMPANY',165,64,W('guna'));s.text('TAPI AMBIL SATU',275,80,W('tapi'));s.text('<span class=k>YANG IKUT AWAK</span>',385,94,W('ikut'));
  const pin=(x,y,s=1)=>[{d:`M0 0C-14 -30 -34 -46 -34 -72C-34 -118 34 -118 34 -72C34 -46 14 -30 0 0Z`,fill:'red',gap:6,tx:x,ty:y,s},{d:O(0,-72,12),fill:'white',tx:x,ty:y,s}];
  s.pic(570,[{d:'M40 555L820 555',sw:4},{d:'M70 510C130 440 90 380 170 340C230 310 210 260 250 235',sw:4,r:1.4},...pin(75,505,.9),...pin(255,230,.8),...orangJalan(440,552,1.22)],s5+.25,2.7)});
 scene(s6,JOB.dur,s=>{const e=s.text('NAK TAHU <span class=k>CUKUP KE TAK?</span>',260,61,W('nak',s6)-.05);
  const c=$(`<div id=card><div class=l><img src="photo.png">EJEN<br>TAKAFUL</div><div class=r><div style="font-weight:900;font-size:72px;line-height:1">HAIKAL BALL</div><div style="width:100px;height:8px;border-radius:8px;background:#d3202b;margin:20px 0 26px"></div><div style="font-weight:600;font-size:33px;color:#666;white-space:nowrap">Hibah · Sakit Kritikal · Medical</div><div style="font-weight:900;font-size:58px;margin:26px 0 14px;white-space:nowrap"><svg width=58 height=58 viewBox="0 0 58 58" style="vertical-align:-9px;margin-right:14px"><circle cx=29 cy=29 r=29 fill=#22c25e /><path d="M20 15C15 18 16 26 24 34C32 42 40 43 43 38L36 31L32 34C29 33 25 29 24 26L27 22Z" fill=#fff /></svg>01X-XXXX XXXX</div><div style="font-weight:600;font-size:31px;color:#666">WhatsApp, tanya terus</div><img src="logo.png" style="position:absolute;right:16px;top:352px;width:300px;filter:brightness(1.04)"></div></div>`);s.el.append(c);
  const ca=s6+.12;anims.push(t=>{const p=ease((t-ca)/.7),w=C((t-ca-.7)/.6);c.style.opacity=C((t-ca)*8);c.style.transform=`perspective(1700px) translateX(${900*(1-p)}px) rotateY(${-75*(1-p)+w*5*Math.sin((t-ca)*1.6)}deg) rotateX(${w*2*Math.sin(t*1.1)}deg)`});
  const b=$('<div id=btn>WhatsApp Haikal →</div>');s.el.append(b);const wa=W('whatsapp');sfx.push({t:wa,k:'pop'});anims.push(t=>{const p=(t-wa)/.32;b.style.opacity=C(p*2);b.style.transform=`scale(${(.8+.2*back(p))*(1+.025*Math.sin(Math.max(0,t-wa)*5))})`})});
}
