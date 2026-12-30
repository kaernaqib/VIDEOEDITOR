const LK='text-align:left;left:130px';
function SCENES(){
 const s2=W('timun')-.3,s3=W('pagi')-.25,s4=W('masalah')-.28,s5=W('padahal')-.28,s6=W('kat',W('sendiri'))-.28,s7=W('tapi',W('sendiri'))-.3,s8=W('nak',W('lebih!'))-.28;
 scene(0,s2,s=>{s.text('HARI-HARI MAMAK?',170,76,-1,{css:'opacity:.92'});s.text('LAST MAKAN',285,92,-1);s.text('<span class=k>SAYUR BILA?</span>',400,112,-1);
  const e=s.pic(610,[{d:'M352 190Q352 96 432 98Q512 104 500 186Q488 240 432 258L432 318',sw:34,stroke:'#fff'},{d:O(432,398,17),sw:24,stroke:'#fff'},{d:'M352 190Q352 96 432 98Q512 104 500 186Q488 240 432 258L432 318',sw:20,stroke:PEN},{d:O(432,398,14),sw:16,stroke:PEN}],W('last')-.2,.9,570);
  foto(e,'f_maggi2.jpg',14,14,412,542,null);foto(e,'f_teh.jpg',434,14,412,542,null);anims.push(t=>{e.style.opacity=1;e.style.transform='none'})});
 scene(s2,s3,s=>{s.text('TIMUN DALAM',180,84,W('timun')-.1);s.text('NASI LEMAK',285,96,W('nasi',s2));
  const e=s.pic(450,[{d:O(728,470,128,112),sw:13,stroke:'#ffd84a'},{d:'M470 250Q560 262 622 366M560 350L624 370L640 304',sw:13,stroke:'#ffd84a'}],s2+.1,1.2);foto(e,'f_lemak.jpg',0,0,860,600,null,{r:44});
  s.stamp('TAK KIRA EH',190,1120,W('tak',s2),-6,100)});
 scene(s3,s4,s=>{const li=(k,v,y,t)=>s.text(`<span style="display:inline-block;width:330px;opacity:.8;font-size:42px">${k}</span>${v}`,y,64,t,{css:LK});
  li('PAGI','ROTI CANAI',150,W('pagi'));li('TENGAH HARI','NASI KANDAR',250,W('tengah'));li('MALAM','MAGGI GORENG',350,W('malam'));
  const e=s.pic(490,[{text:'PAGI',x:151,y:470,size:34},{text:'TENGAH HARI',x:430,y:470,size:34},{text:'MALAM',x:709,y:470,size:34}],s3+.2,3.6,530);
  foto(e,'f_roti.jpg',18,24,266,380,W('pagi'));foto(e,'f_kandar.jpg',297,24,266,380,W('tengah'),{pos:'100% 50%'});foto(e,'f_maggi.jpg',576,24,266,380,W('malam'));
  s.text('KENYANG. <span class=k>RASA OKAY JE</span>',1170,60,W('kenyang'))});
 scene(s4,s5,s=>{s.text('MASALAH DIA',165,70,W('masalah')-.1,{css:'opacity:.92'});s.text('BUKAN MAMAK',260,96,W('bukan',s4));
  const sy=W('sayur',s4),e=s.pic(430,[...T(300,300,1.75,pinggan),{d:'M60 170L60 430M42 170L42 235Q60 262 78 235L78 170',sw:6},{d:'M530 170Q560 220 540 300L540 430',sw:7},{d:'M590 140L820 460M820 140L590 460',sw:20,stroke:'#d3202b'}],s4+.3,3.1);
  foto(e,'f_sawi.jpg',570,110,272,380,s4+.35);
  s.text('SATU HARI, SAYUR',1085,70,sy-.6);s.stamp('LANGSUNG TAKDA',130,1190,W('takda'),-4,88)});
 scene(s5,s6,s=>{const f=W('makanan',s5),p=W('probiotic',s5);
  s.text('BAKTERIA BAIK',150,86,W('bakteria',s5));s.text('PUN NAK <span class=k>MAKAN</span>',262,86,W('nak',s5));
  s.pic(420,[...bakteria(230,130,1.05,'lapar'),...bakteria(610,150,1.05,'lapar'),...bakteria(420,300,1.05,'x'),...mangkuk(190,420,1.15,1),...mangkuk(430,450,1.15,1),...mangkuk(670,420,1.15,1)],s5+.3,4.6,560);
  s.text('<span class=k>PREBIOTIC</span> = FIBER',1045,68,W('prebiotic'));s.text('<span class=k>PROBIOTIC</span> = BAKTERIA BAIK',1165,51,p)});
 scene(s6,s7,s=>{const f=W('mixed'),p=W('probiotic',f),m=W('satu',p),n=W('satu',m+.2);
  s.text('KAT AMWAY',150,66,W('amway')-.1,{css:'opacity:.95'});s.text('<span class=k>ADA DUA NI</span>',240,96,W('ada',s6));
  const e=s.pic(420,[{d:'M346 230L444 230M418 204L446 230L418 256',sw:7},...mangkuk(95,560,.75,1),{text:'PREBIOTIC',x:255,y:592,size:36},...bakteria(530,582,.5,'lapar'),{text:'PROBIOTIC',x:710,y:592,size:36}],s6+.3,4.2,650);
  for(const[src,x,t]of[['fiber.png',24,f],['probiotic.png',466,p]]){const i=$(`<img src="${src}" style="position:absolute;left:${x}px;top:36px;width:384px;height:443px;mix-blend-mode:multiply">`);e.append(i);pop(i,t-.1,{y:50});sfx.push({t:t-.1,k:'pop'})}
  s.text('SATU <span class=k>BAGI MAKAN</span>',1105,66,m);s.text('SATU LAGI <span class=k>YANG MAKAN</span>',1215,66,n)});
 scene(s7,s8,s=>{s.text('DIA <span class=k>PELENGKAP</span> JE',170,82,W('pelengkap')-.15);s.text('SAYUR TETAP KENA MAKAN',300,58,W('sayur',s7));
  const e=s.pic(430,[...badan(230,640,1.5,'happy',1),...T(0,0,1,[{d:'M470 60L800 60Q826 60 826 90L826 230Q826 260 800 260L560 260L480 310L500 260L470 260Q444 260 444 230L444 90Q444 60 470 60Z',fill:'white',sw:4.4}]),{text:'BOS, SAYUR',x:636,y:148,size:50,col:PEN},{text:'LEBIH!',x:636,y:216,size:58,col:PEN}],s7+.25,3.2);
  foto(e,'f_sawi.jpg',452,330,374,250,W('sayur',s7));
  s.text('KEDAI SAMA. <span class=k>ORDER SAMA.</span>',1130,58,W('lepas',s7))});
 scene(s8,JOB.dur,s=>{s.text('NAK TAHU <span class=k>PERLU KE TAK?</span>',250,60,W('nak',s8)-.05);
  kadNama(s,{t:s8+.12,tb:W('whatsapp'),nama:'KAER NAQIB',gelaran:'YOUR TRUSTED<br>BUDDY',baris:'Probiotic · Prebiotic · Nutrilite',telefon:'01X-XXX XXXX',nota:'WhatsApp, tanya dulu pun boleh',butang:'WhatsApp Kaer →'})});
}
