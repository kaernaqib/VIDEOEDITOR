"""Config + masa. Semua masa dalam reel.json boleh ditulis sebagai:
  "211:13.15"  saat dalam klip sumber 211 (digalakkan: ikut sendiri bila potongan berubah)
  "geng<" / "geng>"  mula / tamat pause bernama geng ;  "akhir" = tamat footage
  boleh campur offset: "211:13.15-0.05", "geng<+0.1" ;  nombor biasa = saat dalam video siap"""
import json,re,os,sys
FPS=30; W,H=1080,1920; SR=48000
SKILL=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def cfg(): return json.load(open('reel.json',encoding='utf8'))
def tl(): return json.load(open('tl.json',encoding='utf8'))
def font_file(): return os.path.join(SKILL,'fonts','Montserrat-VF.ttf')
class Masa:
    def __init__(s,T): s.segs=T['segs']; s.total=T['total']
    def src(s,c,t):
        q=[g for g in s.segs if not g['mute'] and g['c']==c]
        if not q: raise SystemExit(f'klip {c} tiada dalam segs')
        g=min(q,key=lambda g:max(g['a']-t,t-g['b'],0)); return min(max(g['s']+(t-g['a'])/g['v'],g['s']),g['e'])
    def __call__(s,x):
        if isinstance(x,(int,float)): return float(x)
        m=re.fullmatch(r'(.+?)([+-]\d*\.?\d+)?',x.strip()); k,o=m[1],float(m[2] or 0)
        if k=='akhir': return s.total+o
        if k[-1] in '<>':
            g=next((g for g in s.segs if g['name']==k[:-1]),None)
            if not g: raise SystemExit(f'pause {k[:-1]} tiada')
            return g['s' if k[-1]=='<' else 'e']+o
        c,t=k.rsplit(':',1); return s.src(c,float(t))+o
