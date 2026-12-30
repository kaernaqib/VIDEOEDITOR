// Babak B-roll gaya hitam-emas. frame(babak,t,d,o): t saat dalam babak, d panjang, o = pilihan dari reel.json
// Babak: banding, denyut, graf, produk, foto, penutup. Babak baru: tulis S.nama=(t,d,o)=>{...} dalam broll/scenes.js projek.
const W=1080,H=1920,c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),out=x=>1-Math.pow(1-cl(x),3),io=x=>(x=cl(x),x*x*(3-2*x)),back=x=>{x=cl(x);const s=1.5;return 1+(s+1)*Math.pow(x-1,3)+s*Math.pow(x-1,2)};
const lin=(x0,y0,x1,y1,...s)=>{const q=g.createLinearGradient(x0,y0,x1,y1);s.forEach((k,i)=>q.addColorStop(Array.isArray(k)?k[0]:i/(s.length-1),Array.isArray(k)?k[1]:k));return q};
const rad=(x,y,r,...s)=>{const q=g.createRadialGradient(x,y,0,x,y,r);s.forEach((k,i)=>q.addColorStop(i/(s.length-1),k));return q};
const fill=f=>{g.fillStyle=f;g.fillRect(0,0,W,H)};
function txt(t,x,y,size,font,col,o={}){g.save();g.translate(x,y);g.scale(o.s||1,o.s||1);g.globalAlpha=o.a??1;g.font=`${size}px ${font}`;g.textAlign='center';g.textBaseline='middle';g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=18;g.shadowOffsetY=6;g.fillStyle=col;g.fillText(t,0,0);g.restore()}
const rnd=i=>{const x=Math.sin(i*127.1)*43758.5;return x-Math.floor(x)};
function cup(x,y,k,level,t,label='KOPI'){g.save();g.translate(x,y);g.scale(k,k);
 g.fillStyle='rgba(0,0,0,.4)';g.filter='blur(22px)';g.beginPath();g.ellipse(0,322,190,30,0,0,7);g.fill();g.filter='none';
 // straw
 g.save();g.rotate(.1);g.fillStyle=lin(-14,0,14,0,'#d9d3c8','#fff','#cfc7ba');g.fillRect(-14,-470,28,730);g.restore();
 const body=()=>{g.beginPath();g.moveTo(-190,-300);g.lineTo(190,-300);g.lineTo(146,300);g.quadraticCurveTo(142,322,118,322);g.lineTo(-118,322);g.quadraticCurveTo(-142,322,-146,300);g.closePath()};
 body();g.fillStyle='rgba(255,255,255,.13)';g.fill();g.save();body();g.clip();
 const top=310-level*540;g.fillStyle=lin(0,top,0,320,'#d9a066','#9a5a2c','#5b2f16');g.beginPath();g.moveTo(-220,top);
 for(let i=-220;i<=220;i+=10)g.lineTo(i,top+8*Math.sin(i/38+t*7)+(5*Math.sin(i/17-t*5)));g.lineTo(220,340);g.lineTo(-220,340);g.fill();
 if(level>.12)for(let i=0;i<5;i++){g.save();g.translate(-110+i*55,top+26+14*Math.sin(t*3+i*2));g.rotate(.4*Math.sin(t*1.5+i)+i);g.fillStyle='rgba(255,244,226,.38)';g.strokeStyle='rgba(255,255,255,.5)';g.lineWidth=3;g.beginPath();g.roundRect(-34,-34,68,68,14);g.fill();g.stroke();g.restore()}
 g.fillStyle=lin(-190,0,190,0,[0,'rgba(255,255,255,.35)'],[.12,'rgba(255,255,255,.05)'],[.8,'rgba(255,255,255,0)'],[1,'rgba(255,255,255,.22)']);g.fillRect(-200,-300,400,640);g.restore();
 body();g.strokeStyle='rgba(255,255,255,.45)';g.lineWidth=4;g.stroke();
 g.fillStyle='rgba(255,255,255,.2)';g.beginPath();g.moveTo(-196,-306);g.bezierCurveTo(-180,-430,180,-430,196,-306);g.closePath();g.fill();g.stroke();
 g.fillStyle='rgba(255,255,255,.75)';g.beginPath();g.roundRect(-206,-318,412,26,13);g.fill();
 g.fillStyle='rgba(255,248,236,.92)';g.beginPath();g.roundRect(-92,-60,184,150,18);g.fill();g.fillStyle='#4A2A17';g.font='900 50px Mont';g.textAlign='center';g.textBaseline='middle';g.fillText(label,0,18);g.restore()}
const S={},I={};
window.init=async(imgs)=>{for(const k in imgs){await new Promise((r,j)=>{I[k]=new Image();I[k].onload=r;I[k].onerror=()=>j(new Error('gambar '+k));I[k].src=imgs[k]})}await Promise.all([500,700,800,900].map(w=>document.fonts.load(w+' 60px Mont')))};
window.frame=(n,t,d,o)=>{if(!S[n])throw new Error('babak tiada: '+n);g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';g.shadowColor='transparent';S[n](t,d,o||{});return c.toDataURL('image/jpeg',.95).split(',')[1]};
const GOLD=(y0,y1)=>lin(0,y0,0,y1,'#FFE59A','#F2C14E','#D9982F');
function dark(t,tone='#3a2c10'){fill('#0a0907');fill(rad(540,820,1050,tone,'#15110a','#080706'));g.strokeStyle='rgba(255,220,140,.045)';g.lineWidth=2;for(let x=((t*14)%108)-108;x<W;x+=108){g.beginPath();g.moveTo(x,0);g.lineTo(x,H);g.stroke()}for(let y=0;y<H;y+=108){g.beginPath();g.moveTo(0,y);g.lineTo(W,y);g.stroke()}
 for(let i=0;i<16;i++){const x=rnd(i)*W,y=(rnd(i+50)*H-t*40*(.4+rnd(i+9))+H)%H;g.globalAlpha=.10+.18*rnd(i+3);g.fillStyle='#ffd27a';g.beginPath();g.arc(x,y,2+rnd(i+20)*4,0,7);g.fill()}g.globalAlpha=1}
function big(s,x,y,size,col,k=1){if(k<=0)return;const q=out(k);g.save();g.translate(x,y);g.scale(1.18-.18*q,1.18-.18*q);g.globalAlpha=q;if(q<1)g.filter=`blur(${(1-q)*18}px)`;g.font=`900 ${size}px Mont`;g.textAlign='center';g.textBaseline='middle';g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=30;g.shadowOffsetY=8;g.fillStyle=col==='gold'?GOLD(-size/2,size/2):col;g.fillText(s,0,0);g.restore()}
function small(s,x,y,size,col='#fff',al='left',w=700){g.save();g.font=`${w} ${size}px Mont`;g.textAlign=al;g.textBaseline='middle';g.fillStyle=col;g.fillText(s,x,y);g.restore()}
function bar(y,label,v,col,right){small(label,110,y-46,38);g.fillStyle='rgba(255,255,255,.13)';g.beginPath();g.roundRect(110,y,860,30,15);g.fill();if(v>.01){g.save();g.shadowColor=col;g.shadowBlur=26;g.fillStyle=col;g.beginPath();g.roundRect(110,y,Math.max(30,860*v),30,15);g.fill();g.restore()}if(right)small(right,970,y-46,38,col,'right',800)}
S.banding=(t,d,o)=>{dark(t,'#4a2f14');const lv=.95-.93*io((t-.15)/(d-.5));cup(540,820,.98,lv,t,o.label);big(o.l1,540,215,o.s1||112,'#fff',t/.2);big(o.l2,540,335,o.s2||132,'gold',(t-.12)/.2);
 bar(1270,o.bar1,lv/.95,'#F2C14E');bar(1400,o.bar2,1,'#E5484D',o.nota)};
S.denyut=(t,d,o)=>{fill('#0b0606');fill(rad(540,800,980,'#6b1618','#2a0b0c','#0b0606'));const P=.42,b=(t%P)/P,k=1+.17*Math.exp(-b*7)+.09*Math.exp(-Math.pow((b-.32)/.07,2));
 for(let j=0;j<3;j++){const q=(t/(P*2)+j/3)%1;g.strokeStyle=`rgba(255,120,110,${.4*(1-q)})`;g.lineWidth=5;g.beginPath();g.arc(540,740,220+q*400,0,7);g.stroke()}
 g.save();g.translate(540,740);g.scale(2.25*k,2.25*k);const h=()=>{g.beginPath();g.moveTo(0,92);g.bezierCurveTo(-150,-10,-96,-118,-34,-96);g.bezierCurveTo(-14,-90,-4,-74,0,-62);g.bezierCurveTo(4,-74,14,-90,34,-96);g.bezierCurveTo(96,-118,150,-10,0,92);g.closePath()};
 g.shadowColor='rgba(255,60,50,.55)';g.shadowBlur=90;h();g.fillStyle=rad(-35,-55,190,'#ff8a78','#e2302d','#7d0b12');g.fill();g.shadowColor='transparent';g.save();h();g.clip();g.filter='blur(6px)';g.fillStyle='rgba(255,255,255,.5)';g.beginPath();g.ellipse(-48,-62,26,13,-.6,0,7);g.fill();g.restore();g.restore();
 const x1=cl(t/(d-.35))*W*1.05,e=x=>{const m=((x+60)%270)/270;return m<.36?0:m<.42?-40*(m-.36)/.06:m<.48?-40+80*(m-.42)/.06:m<.53?40-270*(m-.48)/.05:m<.59?-230+340*(m-.53)/.06:m<.64?110-110*(m-.59)/.05:0};
 g.save();g.beginPath();for(let x=0;x<=x1;x+=4)g.lineTo(x,1215+e(x)*.7);g.strokeStyle='#ff8f85';g.lineWidth=9;g.lineJoin='round';g.shadowColor='#ff3b30';g.shadowBlur=36;g.stroke();g.beginPath();g.arc(x1,1215+e(x1)*.7,15,0,7);g.fillStyle='#fff';g.fill();g.restore();
 big(o.l1,540,215,o.s1||118,'#fff',t/.2);big(o.l2,540,345,o.s2||140,'gold',(t-(o.t2??.5))/.2)};
S.graf=(t,d,o)=>{const T=o.jatuh??.6,fell=t>T+.25;dark(t,fell?'#4a1512':'#3f3010');const x0=130,x1=950,yb=1250,Y=u=>yb-50-500*Math.exp(-Math.pow((u-.4)/(u<.4?.17:.13),2));
 g.fillStyle='rgba(255,220,140,.045)';g.strokeStyle='rgba(255,215,130,.35)';g.lineWidth=3;g.beginPath();g.roundRect(70,520,940,830,46);g.fill();g.stroke();small(o.tajuk,130,590,40);small('ilustrasi',950,590,32,'rgba(255,255,255,.45)','right',500);
 g.strokeStyle='rgba(255,255,255,.08)';for(let i=0;i<4;i++){g.beginPath();g.moveTo(x0,yb-i*165);g.lineTo(x1,yb-i*165);g.stroke()}
 const v=t<T?.40*out(t/T):.40+.6*io((t-T)/.75),X=q=>x0+q*(x1-x0),col=fell?'#E5484D':'#F2C14E';
 g.beginPath();g.moveTo(X(0),yb);for(let q=0;q<=v;q+=.005)g.lineTo(X(q),Y(q));g.lineTo(X(v),yb);g.closePath();g.fillStyle=lin(0,640,0,yb,'rgba(242,193,78,.45)','rgba(242,193,78,0)');g.fill();
 g.save();g.beginPath();for(let q=0;q<=v;q+=.005)g.lineTo(X(q),Y(q));g.strokeStyle=lin(x0,0,x1,0,[0,'#F2C14E'],[.45,'#FFD978'],[.62,'#E5484D'],[1,'#E5484D']);g.lineWidth=15;g.lineCap=g.lineJoin='round';g.shadowColor=col;g.shadowBlur=34;g.stroke();g.beginPath();g.arc(X(v),Y(v),24,0,7);g.fillStyle='#fff';g.fill();g.restore();
 big(o.l1,540,265,o.s1||128,'#fff',(t-T)/.2);big(o.l2,540,410,o.s2||150,'gold',(t-T-(o.t2??.38))/.2)};
S.produk=(t,d,o)=>{const im=I[o.gambar],k_=o.potong||[0,0,im.width,im.height],R=o.dedah??.8,a=cl(t/R),r=t-R;dark(t,'#1c1608');
 if(r<0){fill(rad(540,860,200+620*a,`rgba(255,200,90,${.10+.35*a*a})`,'rgba(255,170,60,.05)','rgba(0,0,0,0)'))}
 else{fill(rad(540,830,900,'rgba(255,205,110,.62)','rgba(200,130,40,.20)','rgba(0,0,0,0)'));g.save();g.translate(540,830);g.rotate(t*.12);for(let i=0;i<14;i++){g.rotate(Math.PI/7);g.fillStyle=lin(0,0,0,-1100,'rgba(255,215,130,.13)','rgba(255,215,130,0)');g.beginPath();g.moveTo(-10,0);g.lineTo(-85,-1100);g.lineTo(85,-1100);g.lineTo(10,0);g.fill()}g.restore()}
 const p=r<0?0:back(r/.3),bw=o.lebar||600,bh=bw*k_[3]/k_[2],z=r<0?.9+.04*a:.94+.06*p+.03*r;
 g.save();g.globalAlpha=r<0?.25+.5*a:.8;g.filter='blur(30px)';g.fillStyle='#000';g.beginPath();g.ellipse(540,1185,360,34,0,0,7);g.fill();g.restore();
 g.save();g.translate(540,840+8*Math.sin(t*3));g.scale(z,z);g.rotate(-.03+.02*t);g.translate(-bw/2,-bh/2);if(r<0)g.filter=`brightness(${.02+.10*a*a})`;g.shadowColor=r<0?'transparent':'rgba(255,200,90,.6)';g.shadowBlur=80;g.drawImage(im,...k_,0,0,bw,bh);g.filter='none';g.shadowColor='transparent';
 if(r>=0){g.beginPath();g.rect(0,0,bw,bh);g.clip();const s=-400+io((r-.15)/.7)*1400;g.fillStyle=lin(s,0,s+240,80,'rgba(255,255,255,0)','rgba(255,255,255,.6)','rgba(255,255,255,0)');g.fillRect(0,0,bw,bh)}g.restore();
 if(r>.3&&o.gambar2){const i2=I[o.gambar2],k2=o.potong2||[0,0,i2.width,i2.height],q=back((r-.3)/.3);g.save();g.translate(1300-500*q,1130);g.rotate(-.3);g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=35;g.shadowOffsetY=16;g.drawImage(i2,...k2,-230,-230*k2[3]/k2[2],460,460*k2[3]/k2[2]);g.restore()}
 big(o.l1,540,225,o.s1||88,'#fff',(r-.02)/.2);big(o.l2,540,370,o.s2||168,'gold',(r-.12)/.22);if(r>=0&&r<.18){g.globalAlpha=1-r/.18;fill('#fff3d0');g.globalAlpha=1}};
S.foto=(t,d,o)=>{const im=I[o.gambar],n=im.width,z=1.02+.08*t/d,s=W*z,x=(W-s)/2,y=330-(s-W)/2;g.drawImage(im,0,0,n,2,x,0,s,y+3);g.drawImage(im,0,im.height-3,n,2,x,y+s-3,s,H-y-s+3);g.drawImage(im,x,y,s,s);fill(lin(0,0,0,H,[0,'rgba(5,10,12,.8)'],[.22,'rgba(5,10,12,.1)'],[.62,'rgba(5,10,12,0)'],[.8,'rgba(5,10,12,.75)'],[1,'rgba(5,8,10,.95)']));const b=(t/d)*1700-500;g.save();g.globalCompositeOperation='soft-light';fill(lin(b,0,b+500,300,'rgba(255,220,150,0)','rgba(255,230,170,.75)','rgba(255,220,150,0)'));g.restore()};
S.penutup=(t,d,o)=>{const im=I[o.gambar],k_=o.potong||(im?[0,0,im.width,im.height]:[0,0,1,1]);fill('#070605');const q=out(t/.5);fill(rad(540,860,820,`rgba(230,165,60,${.42*q})`,`rgba(120,80,25,${.16*q})`,'rgba(0,0,0,0)'));const bw=430*(.95+.05*q+.02*t),bh=bw*k_[3]/k_[2];if(im){g.save();g.globalAlpha=q;g.shadowColor='rgba(255,200,90,.45)';g.shadowBlur=70;g.drawImage(im,...k_,540-bw/2,820-bh/2,bw,bh);g.shadowColor='transparent';g.beginPath();g.rect(540-bw/2,820-bh/2,bw,bh);g.clip();const s=200+io((t-.35)/.8)*900;g.fillStyle=lin(s,700,s+160,760,'rgba(255,255,255,0)','rgba(255,255,255,.5)','rgba(255,255,255,0)');g.fillRect(0,0,W,H);g.restore()}big(o.teks,540,im?1195:900,o.s||92,'gold',(t-.2)/.25);if(t>d-.3){g.globalAlpha=cl((t-d+.3)/.27);fill('#000');g.globalAlpha=1}};

