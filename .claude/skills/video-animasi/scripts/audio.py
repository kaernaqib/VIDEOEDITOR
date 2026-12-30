# python audio.py <folder job> <dur>: vo.wav + sfx.json -> mix.wav (semua SFX dan muzik dijana, bebas hak cipta)
import sys,json,numpy as np,soundfile as sf
J,D=sys.argv[1],float(sys.argv[2]);sr=44100;N=int(D*sr);rng=np.random.default_rng(3)
vo,_=sf.read(J+'/vo.wav');fx=np.zeros(N)
def lp(x,k): return np.convolve(x,np.hanning(k)/np.hanning(k).sum(),'same')
def add(b,t,x,g):
    i=max(0,int(t*sr));n=min(len(x),N-i)
    if n>0:b[i:i+n]+=x[:n]*g
def tt(d): return np.arange(int(d*sr))/sr
def pop():
    t=tt(.12);return np.sin(2*np.pi*(420*t+1500*t*t))*np.exp(-t*38)
def stamp():
    t=tt(.4);return np.sin(2*np.pi*(55*t+4*(1-np.exp(-t*30))))*np.exp(-t*13)+.5*lp(rng.normal(size=len(t)),25)*np.exp(-t*45)
def whoosh():
    t=tt(.38);n=rng.normal(size=len(t));return (lp(n,9)-lp(n,60))*np.sin(np.pi*t/.38)**2
def pen(d):
    t=tt(d);n=rng.normal(size=len(t));h=lp(n,4)-lp(n,16);e=np.abs(np.sin(2*np.pi*3.1*t+1.3*np.sin(2.3*t)))**1.5;return h*(.25+.75*e)*np.minimum(1,np.minimum(t/.05,(d-t)/.08).clip(0))
for s in json.load(open(J+'/sfx.json')):
    k=s['k'];add(fx,s['t'],{'pop':pop,'stamp':stamp,'whoosh':whoosh}[k]() if k!='pen' else pen(s['d']),{'pop':.10,'stamp':.34,'whoosh':.16,'pen':.035}[k])
# muzik: pluck lembut 92 BPM, C-G-Am-F
m=np.zeros(N);b=60/92;hz=lambda n:440*2**((n-69)/12);ch=[[48,60,64,67],[43,59,62,67],[45,60,64,69],[41,60,65,69]]
for i in range(int(D/(b/2))+1):
    c=ch[(i//8)%4];n=c[[1,3,2,3,1,3,2,3][i%8]];t=tt(.9);add(m,i*b/2,(np.sin(2*np.pi*hz(n)*t)+.25*np.sin(4*np.pi*hz(n)*t))*np.exp(-t*6)*np.minimum(1,t/.004),.05)
    if i%4==0:t=tt(1.2);add(m,i*b/2,np.sin(2*np.pi*hz(c[0])*t)*np.exp(-t*2.5)*np.minimum(1,t/.01),.09)
m*=np.minimum(1,(D-np.arange(N)/sr)/1.5)
x=fx+m*.55;x[:len(vo)]+=vo[:N]
sf.write(J+'/mix.wav',x/max(1,abs(x).max()/.98),sr)
