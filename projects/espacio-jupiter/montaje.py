"""Rótulos, contador y exportación para Reels (1080x1920). python3 montaje.py FRAMES audio.wav salida.mp4 | --still a,b DIR"""
import sys,os,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
from escena import alt,FPS,END
HERE=os.path.dirname(os.path.abspath(__file__)); FD=HERE+'/../../assets/fonts/'; W,H=1080,1920
F=lru_cache(None)(lambda n,s:ImageFont.truetype(FD+n,s)); A,N='Anton-Regular.ttf','Nunito-Black.ttf'; G=(255,196,84); B=(255,255,255)
CAP=[(0,3.3,[('SI CAES EN JÚPITER',B,A,124),('¿TOCAS EL SUELO?',G,A,140)],1300),
(3.7,6.0,[('Esa tormenta',B,N,70),('es más grande que la Tierra',G,N,70)],1400),
(6.4,8.7,[('Dentro cabrían',B,N,70),('1.300 Tierras',G,N,86)],1390),
(9.3,11.6,[('ENTRAS A',B,A,84),('170.000 km/h',G,A,140)],1310),
(12.6,15.1,[('Nubes de hielo',B,N,72),('de amoníaco',G,N,72)],1400),
(15.7,18.1,[('Tu cuerpo ya pesa',B,N,70),('2,5 veces más',G,N,86)],1390),
(19.0,21.6,[('Aquí huele',B,N,72),('a huevo podrido',G,N,82)],1390),
(22.3,24.4,[('Y debajo...',B,N,80)],1430),
(24.7,27.6,[('RAYOS Y LLUVIA',G,A,132),('en nubes de agua',B,N,68)],1310),
(31.4,34.0,[('Lo más hondo que',B,N,70),('ha llegado una nave',G,N,70)],1400),
(34.3,36.9,[('Galileo, 1995',B,N,76),('Aguantó 58 minutos',G,N,76)],1390),
(37.7,40.4,[('A partir de aquí,',B,N,70),('nadie ha visto nada',G,N,76)],1390),
(41.0,43.9,[('El gas se vuelve líquido',B,N,70),('sin que lo notes',G,N,70)],1400),
(45.0,47.8,[('HIDRÓGENO',B,A,112),('CONVERTIDO EN METAL',G,A,112)],1320),
(48.3,50.8,[('Más caliente que',B,N,70),('la superficie del Sol',G,N,70)],1400),
(52.0,55.3,[('Ni el núcleo es sólido:',B,N,68),('está difuminado',G,N,82)],1390),
(56.0,58.0,[('NUNCA HUBO SUELO',G,A,132)],1350),
(58.1,60,[('¿En qué planeta',B,N,76),('caemos ahora?',G,N,86)],1370)]
def es(v): return f'{v:,.0f}'.replace(',','.')
TP=[(-146,153,22.7),(-900,1600,4000),(-20000,8000,2.0e6),(-30000,11000,6e6),(-42000,15000,1.6e7),(-69911,24000,4.5e7)]
def datos(t):
    a=alt(t)
    if a>300: return a,None,0
    if a>-146: return a,(-163 if a>50 else np.interp(a,[-146,0,50],[153,-108,-163])),float(np.exp(np.interp(a,[-146,-60,0,50,96],np.log([22.7,5,1,.1,.004]))))
    x=[np.log(-q[0]) for q in TP]; l=np.log(-a); return a,np.interp(l,x,[q[1] for q in TP]),float(np.exp(np.interp(l,x,np.log([q[2] for q in TP]))))
@lru_cache(64)
def bloque(i):
    L,y=CAP[i][2:]; im=Image.new('RGBA',(W,520),(0,0,0,0)); sh=Image.new('L',(W,520),0); ds,d=ImageDraw.Draw(sh),ImageDraw.Draw(im); yy=20; P=[]
    for s,c,f,z in L:
        while F(f,z).getlength(s)>W-110: z-=2
        P.append((s,c,F(f,z),yy)); yy+=int(z*1.25)
    for s,c,f,q in P: ds.text((W//2,q+4),s,font=f,fill=255,anchor='ma',stroke_width=9)
    im.putalpha(sh.filter(ImageFilter.GaussianBlur(9)).point(lambda v:int(v*.80)))
    for s,c,f,q in P: d.text((W//2,q),s,font=f,fill=c+(255,),anchor='ma',stroke_width=2,stroke_fill=(0,0,0,150))
    return im
def hud(im,t):
    a,tc,p=datos(t); o=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(o); up=a>=0; v=abs(a)
    v=round(v,-3) if v>30000 and not up else round(v,-2) if v>3000 and not up else v; lab='ALTURA' if up else 'PROFUNDIDAD'
    rows=[((70,232),lab,F(N,32),G),((70,330),es(v),F(A,96),B),((70+F(A,96).getlength(es(v))+14,330),'km',F(N,42),B)]
    if tc is not None:
        m='≈ ' if a<-146 else ''; ps=('casi vacío' if p<.02 else f'{p:.1f}'.replace('.',',')+' atm' if p<30 else f'≈ {es(round(p,-3))} atm' if p<1e6 else f'≈ {p/1e6:.0f} millones atm'); tt=round(tc,-2) if abs(tc)>1000 else round(tc)
        rows+=[((70,384),f'{m}{es(tt)} °C',F(N,38),B),((70,430),ps,F(N,32),(225,225,225))]
    rows.append(((70,474 if tc is not None else 374),'Recreación 3D' if a>-146 else 'Recreación 3D · según modelos',F(N,24),(205,205,205)))
    # corte del planeta
    cx,cy,R=952,300,62
    for r,c in ((R,(214,168,112)),(int(R*.93),(176,98,48)),(int(R*.68),(150,142,150)),(int(R*.34),(255,206,110))): d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=c+(235,))
    d.ellipse((cx-R,cy-R,cx+R,cy+R),outline=(255,255,255,200),width=2); y=cy-R-(min(38,np.log10(max(1,a))*7.5) if up else 0)+(0 if up else R*v/69911)
    d.line((cx,cy-R-38,cx,y),fill=(255,255,255,170),width=3); d.ellipse((cx-9,y-9,cx+9,y+9),fill=(255,60,50,255),outline=(255,255,255,255),width=3)
    s=Image.new('L',(W,560),0); q=ImageDraw.Draw(s)
    for xy,x,f,c in rows: q.text((xy[0],xy[1]+3),x,font=f,fill=255,anchor='ls',stroke_width=5)
    s=s.filter(ImageFilter.GaussianBlur(6)); k=Image.new('RGBA',(W,560),(0,0,0,0)); k.putalpha(s.point(lambda v:int(v*.75))); im.alpha_composite(k,(0,0)); im.alpha_composite(o)
    d=ImageDraw.Draw(im)
    for xy,x,f,c in rows: d.text(xy,x,font=f,fill=c,anchor='ls')
def comp(p,f):
    t=f/FPS; x=cv2.imread(p); x=cv2.resize(x,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); x+= (x-cv2.GaussianBlur(x,(0,0),2.2))*.45; n=np.random.default_rng(f).normal(0,3.0,(H//2,W//2)).astype(np.float32); x+=cv2.resize(n,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
    im=Image.fromarray(np.clip(x,0,255).astype(np.uint8)[:,:,::-1]).convert('RGBA'); hud(im,t)
    for i,(a,b,L,y) in enumerate(CAP):
        if a<=t<b:
            q=1 if a==0 else min(1,(t-a)/.16+.2); al=min(q,(b-t)/.14 if b<60 else 1); al=max(0,min(1,al)); c=bloque(i); s=1+.10*(1-q)
            if s>1.001: c2=c.resize((int(W*s),int(520*s)),Image.BICUBIC); k=((c2.width-W)//2,(c2.height-520)//2); c=c2.crop((k[0],k[1],k[0]+W,k[1]+520))
            if al<1: c=c.copy(); c.putalpha(c.getchannel('A').point(lambda v:int(v*al)))
            im.alpha_composite(c,(0,y-20))
    return im.convert('RGB')
def job(a): return comp(*a).tobytes()
if __name__=='__main__':
    D=sys.argv[1]; P=lambda f:f'{D}/f{f:04d}.jpg'
    if sys.argv[2]=='--still':
        os.makedirs(sys.argv[4],exist_ok=True)
        for f in map(int,sys.argv[3].split(',')): comp(P(f),f).save(f'{sys.argv[4]}/s{f:04d}.jpg',quality=92)
        sys.exit()
    from multiprocessing import Pool
    os.makedirs(os.path.dirname(sys.argv[3]) or '.',exist_ok=True)
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',sys.argv[2],'-c:v','libx264','-crf','20','-maxrate','14M','-bufsize','24M','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-af','loudnorm=I=-16:TP=-1.5:LRA=14','-ar','48000','-movflags','+faststart','-shortest',sys.argv[3]],stdin=subprocess.PIPE)
    with Pool(3) as p:
        for b in p.imap(job,[(P(f),f) for f in range(END)],chunksize=4): ff.stdin.write(b)
    ff.stdin.close(); sys.exit(ff.wait())
