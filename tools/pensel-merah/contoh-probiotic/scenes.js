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
const LK='text-align:left;left:130px';
function SCENES(){
 const s2=W('timun')-.3,s3=W('pagi')-.25,s4=W('masalah')-.28,s5=W('padahal')-.28,s6=W('yang',W('sendiri'))-.28,s7=W('tapi')-.3,s8=W('nak',W('lebih!'))-.28;
 scene(0,s2,s=>{s.text('HARI-HARI MAMAK?',170,76,-1,{css:'opacity:.92'});s.text('LAST MAKAN',285,92,-1);s.text('<span class=k>SAYUR BILA?</span>',400,112,-1);
  s.pic(610,[...badan(400,560,1.3,'sedih'),{d:'M30 470L830 470L830 545L30 545Z',fill:'white',sw:4},{d:'M60 520L800 520',sw:2.4},...T(215,425,.72,roti.map(o=>({...o}))),...T(610,335,1.05,teh),{d:'M640 130Q640 70 700 72Q756 78 748 132Q738 170 700 180L700 214',sw:11},{d:O(700,250,9),fill:'dark',gap:3,sw:4}],-1.5,3.6,570)});
 scene(s2,s3,s=>{s.text('TIMUN DALAM',180,84,W('timun')-.1);s.text('NASI LEMAK',285,96,W('nasi',s2));
  s.pic(450,[...T(430,300,2,lemak),...T(430,300,2,[...timun(64,20),...timun(74,-16),...timun(52,56)])],s2+.12,1.35);
  s.stamp('TAK KIRA EH',190,1120,W('tak',s2),-6,100)});
 scene(s3,s4,s=>{const li=(k,v,y,t)=>s.text(`<span style="display:inline-block;width:330px;opacity:.8;font-size:42px">${k}</span>${v}`,y,64,t,{css:LK});
  li('PAGI','ROTI CANAI',150,W('pagi'));li('TENGAH HARI','NASI KANDAR',250,W('tengah'));li('MALAM','MAGGI GORENG',350,W('malam'));
  s.pic(490,[...T(160,300,1.05,roti),...T(430,300,1.05,kandar),...T(700,300,1.05,maggi),{text:'PAGI',x:160,y:500,size:34},{text:'TENGAH HARI',x:430,y:500,size:34},{text:'MALAM',x:700,y:500,size:34}],s3+.2,4.2,560);
  s.text('KENYANG. <span class=k>RASA OKAY JE</span>',1170,60,W('kenyang'))});
 scene(s4,s5,s=>{s.text('MASALAH DIA',165,70,W('masalah')-.1,{css:'opacity:.92'});s.text('BUKAN MAMAK',260,96,W('bukan',s4));
  const sy=W('sayur',s4);s.pic(430,[...T(300,300,1.75,pinggan),{d:'M60 170L60 430M42 170L42 235Q60 262 78 235L78 170',sw:6},{d:'M530 170Q560 220 540 300L540 430',sw:7},...daun(700,270,1.05,'white'),{d:'M605 130L795 440M795 130L605 440',sw:9}],s4+.3,3.1);
  s.text('SATU HARI, SAYUR',1085,70,sy-.6);s.stamp('LANGSUNG TAKDA',130,1190,W('takda'),-4,88)});
 scene(s5,s6,s=>{const f=W('makanan',s5),p=W('probiotic',s5);
  s.text('BAKTERIA BAIK',150,86,W('bakteria',s5));s.text('PUN NAK <span class=k>MAKAN</span>',262,86,W('nak',s5));
  s.pic(420,[...bakteria(230,130,1.05,'lapar'),...bakteria(610,150,1.05,'lapar'),...bakteria(420,300,1.05,'x'),...mangkuk(190,420,1.15,1),...mangkuk(430,450,1.15,1),...mangkuk(670,420,1.15,1)],s5+.3,4.6,560);
  s.text('<span class=k>PREBIOTIC</span> = FIBER',1045,68,W('prebiotic'));s.text('<span class=k>PROBIOTIC</span> = BAKTERIA BAIK',1165,51,p)});
 scene(s6,s7,s=>{s.text('NUTRILITE',150,70,W('nutrilite')-.05,{css:'opacity:.95'});s.text('SATU STICK,',240,88,W('satu',s6));s.text('<span class=k>DUA-DUA ADA</span>',350,96,W('dua-dua'));
  s.pic(520,[...T(190,60,1,[{d:'M0 0l13 14l13 -14l13 14l13 -14l13 14l13 -14l13 14l13 -14L104 400l-13 -12l-13 12l-13 -12l-13 12l-13 -12l-13 12l-13 -12L0 400Z',fill:'white',sw:4},{d:'M3 90L101 90L101 300L3 300Z',fill:'red',gap:7},{text:'PRE',x:52,y:150,size:36,col:'#fff'},{text:'+',x:52,y:200,size:40,col:'#fff'},{text:'PRO',x:52,y:250,size:36,col:'#fff'}]),
   {d:'M330 250L440 250M412 224L442 250L412 276',sw:7},{d:'M500 130L760 130L730 460L530 460Z',fill:'white',sw:4.4},{d:'M510 230Q570 214 630 232T752 228L731 458L531 458Z',fill:'gray',gap:16,sw:2.6},...bakteria(620,300,.5,'x'),...bakteria(590,390,.5,'x'),...bakteria(672,370,.42,'x')],s6+.25,2.7,520);
  s.text(tick+'6.3 BILION BAKTERIA BAIK',1080,54,W('6.3'),{css:LK});s.text(tick+'FIBER AKAR CHICORY',1180,54,W('fiber',s6),{css:LK})});
 scene(s7,s8,s=>{s.text('DIA <span class=k>PELENGKAP</span> JE',170,82,W('pelengkap')-.15);s.text('SAYUR TETAP KENA MAKAN',300,58,W('sayur',s7));
  s.pic(430,[...badan(230,640,1.5,'happy',1),...T(0,0,1,[{d:'M470 60L800 60Q826 60 826 90L826 230Q826 260 800 260L560 260L480 310L500 260L470 260Q444 260 444 230L444 90Q444 60 470 60Z',fill:'white',sw:4.4}]),{text:'BOS, SAYUR',x:636,y:148,size:50,col:'#0f7a3f'},{text:'LEBIH!',x:636,y:216,size:58,col:'#0f7a3f'},...daun(560,450,.78),...daun(745,450,.78)],s7+.25,3.2);
  s.text('KEDAI SAMA. <span class=k>ORDER SAMA.</span>',1130,58,W('lepas',s7))});
 scene(s8,JOB.dur,s=>{s.text('NAK TAHU <span class=k>PERLU KE TAK?</span>',250,60,W('nak',s8)-.05);
  const wajah=JOB.photo?`<img src="${JOB.photo}">`:'<div style="width:250px;height:323px;margin:56px 30px 34px;border-radius:24px;border:5px solid #fff;background:#f4f6f3;color:#0f7a3f;font-size:190px;line-height:300px;letter-spacing:0">K</div>';
  const c=$(`<div id=card><div class=l>${wajah}PENGEDAR<br>AMWAY</div><div class=r><div style="font-weight:900;font-size:76px;line-height:1">KAER NAQIB</div><div style="width:100px;height:8px;border-radius:8px;background:#1f9a4d;margin:22px 0 28px"></div><div style="font-weight:600;font-size:33px;color:#666;white-space:nowrap">Probiotic · Prebiotic · Nutrilite</div><div style="font-weight:900;font-size:58px;margin:44px 0 18px;white-space:nowrap"><svg width=58 height=58 viewBox="0 0 58 58" style="vertical-align:-9px;margin-right:14px"><circle cx=29 cy=29 r=29 fill=#22c25e /><path d="M20 15C15 18 16 26 24 34C32 42 40 43 43 38L36 31L32 34C29 33 25 29 24 26L27 22Z" fill=#fff /></svg>01X-XXX XXXX</div><div style="font-weight:600;font-size:31px;color:#666">WhatsApp, tanya dulu pun boleh</div></div></div>`);s.el.append(c);
  const ca=s8+.12;anims.push(t=>{const p=ease((t-ca)/.7),w=C((t-ca-.7)/.6);c.style.opacity=C((t-ca)*8);c.style.transform=`perspective(1700px) translateX(${900*(1-p)}px) rotateY(${-75*(1-p)+w*5*Math.sin((t-ca)*1.6)}deg) rotateX(${w*2*Math.sin(t*1.1)}deg)`});
  const b=$('<div id=btn>WhatsApp Kaer →</div>');s.el.append(b);const wa=W('whatsapp');sfx.push({t:wa,k:'pop'});anims.push(t=>{const p=(t-wa)/.32;b.style.opacity=C(p*2);b.style.transform=`scale(${(.8+.2*back(p))*(1+.025*Math.sin(Math.max(0,t-wa)*5))})`})});
}
