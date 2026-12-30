"""Gambar -> klip 8 s (zoom perlahan 1.0->1.08, audio senyap) untuk doc_reel. Nama keluar: P<kunci>.mp4"""
import sys,os,subprocess
from PIL import Image,ImageOps
import pillow_heif; pillow_heif.register_heif_opener()
src,dst=sys.argv[1],sys.argv[2]
for n in sys.argv[3:]:
    key=n.split('.')[0].replace('IMG_','')[:8]
    out=os.path.join(dst,f"P{key}.mp4")
    if os.path.exists(out): continue
    im=ImageOps.exif_transpose(Image.open(os.path.join(src,n))).convert('RGB')
    w,h=im.size; k=2160/max(w,h); im=im.resize((round(w*k/2)*2,round(h*k/2)*2))
    jpg=out[:-4]+'.jpg'; im.save(jpg,quality=92)
    W,H=im.size; nf=240
    subprocess.run(["ffmpeg","-v","error","-y","-loop","1","-framerate","30","-i",jpg,"-f","lavfi","-i","anullsrc=r=48000:cl=stereo",
      "-filter_complex",f"[0:v]scale={W*2}:{H*2},zoompan=z='1+0.08*on/{nf}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30,scale=out_range=tv,format=yuv420p[v]",
      "-map","[v]","-map","1:a","-frames:v",str(nf),"-t","8","-c:v","libx264","-preset","veryfast","-crf","16","-c:a","aac","-shortest",out],check=True)
    os.remove(jpg); print(out,flush=True)
