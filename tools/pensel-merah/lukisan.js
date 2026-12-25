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
