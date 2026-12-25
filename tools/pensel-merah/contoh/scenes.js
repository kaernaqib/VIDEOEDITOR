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
