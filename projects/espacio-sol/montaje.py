"""Rótulos y exportación. python3 montaje.py salida.mp4 | --still a,b,c"""
import sys,os,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
import escena as E
FD=E.os.getcwd()+'/../../assets/fonts/'; W,H=1080,1920; F=lru_cache(None)(lambda n,s:ImageFont.truetype(FD+n+'.ttf',s)); A,N,CS='BarlowCondensed-ExtraBold','BarlowCondensed-Bold','ChakraPetch-SemiBold'
G=(255,205,104); B=(255,255,255); XI,XD,Y0=72,1000,235
CAP=[(0,4.7,[('¿HACIA DÓNDE',B,A,118),('VA EL SOL?',G,A,204)]),
(5.3,8.8,[('Nunca se queda quieto:',B,N,88),('va a 828.000 km/h',G,A,124)]),
(9.2,12.9,[('Y a ti',B,N,92),('te lleva con él',G,A,142)]),
(14.6,17.9,[('Está dando la vuelta',B,N,88),('A TODA LA GALAXIA',G,A,132)]),
(18.4,21.4,[('Cada vuelta tarda',B,N,88),('230 MILLONES DE AÑOS',G,A,116)]),
(21.85,24.4,[('Aquí se extinguieron',B,N,88),('los dinosaurios',G,A,142)]),
(24.8,27.0,[('Y en este último pasito',B,N,88),('llegaste TÚ',G,A,170)]),
(27.4,29.85,[('SÍGUEME',G,A,190),('y damos otra vuelta',B,N,96)])]
eo=lambda k:1-(1-min(1,max(0,k)))**3
def pal(w,f,c):
    l=f.getlength(w); P=40; z=f.size; im=Image.new('RGBA',(int(l)+2*P,int(z*1.35)+2*P),(0,0,0,0)); m=Image.new('L',im.size,0); ImageDraw.Draw(m).text((P,P+4),w,font=f,fill=255,stroke_width=8)
    im.putalpha(m.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.92))); ImageDraw.Draw(im).text((P,P),w,font=f,fill=c+(255,)); return im,P,l
@lru_cache(None)
def bloque(i):
    R=[]; y=Y0; n=0
    for s,c,f,z in CAP[i][2]:
        while F(f,z).getlength(s)>XD-XI: z-=2
        x=XI
        for w in s.split(' '): im,P,l=pal(w,F(f,z),c); R.append((im,int(x)-P,int(y)-P,n)); x+=l+F(f,z).getlength(' '); n+=1
        y+=int(z*1.02)
    return R
def fade(im,al):
    if al>=.995: return im
    im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*max(0,al)))); return im
def etiqueta(im,x,y,txt,sub,al,lado,c):
    """marca con aro + línea + rótulo pegado a lo que señala"""
    if al<=.01: return
    S=2; l=Image.new('RGBA',(W*S,H*S),(0,0,0,0)); d=ImageDraw.Draw(l); r=30; f=F(A,62*S); g=F(N,37*S); tw=max(f.getlength(txt),g.getlength(sub) if sub else 0)/S
    x1=x+lado*(r+62); y1=y-74; tx=x1+(14 if lado>0 else -14-tw); tx=min(max(tx,50),W-60-tw); d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],outline=c+(230,),width=4); d.line([(x+lado*r*.72)*S,(y-r*.72)*S,x1*S,y1*S],fill=c+(230,),width=4)
    o=Image.new('RGBA',l.size,(0,0,0,0)); 
    d.text((tx*S,(y1-52)*S),txt,font=f,fill=B+(255,)); 
    if sub: d.text((tx*S,(y1+12)*S),sub,font=g,fill=c+(255,))
    bx=[int(v) for v in ((tx-20),(y1-60),(tx+tw+20),(y1+60))]; l=l.resize((W,H),Image.LANCZOS); m=l.getchannel('A').filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(8)).point(lambda v:int(v*.9)); s=Image.new('RGBA',(W,H),(0,0,0,0)); s.putalpha(m); im.alpha_composite(fade(s,al)); im.alpha_composite(fade(l,al))
def pinta(a,t):
    im=Image.fromarray(a).convert('RGBA')
    for i,(p,q,L) in enumerate(CAP):
        if p<=t<q:
            out=min(1,(q-t)/.22)
            for w,x,y,n in bloque(i):
                k=1 if p==0 else eo((t-p-n*.06)/.3)
                if k>0: im.alpha_composite(fade(w,k*out),(max(0,x),y+int((1-k)*26-(1-out)*12)))
    cam,s,*_=E.camara(t); v=lambda a,b:eo((t-a)/.35)*min(1,max(0,(b-t)/.3))
    if 9.2<t<11.0: x,y,_=E.proy(cam,E.orb(E.PL[2],E.lap(t))); etiqueta(im,x,y,'TÚ ESTÁS AQUÍ','la Tierra',v(9.3,10.95),1,(150,205,255))
    if 18.3<t<26.0:
        l=float(E.lap(t)); M=230*(1-l); x,y,_=E.proy(cam,s); n=f'{M:.0f}' if M>=1 else '0'; etiqueta(im,x,y,f'hace {n} millones',  'primeros dinosaurios' if M>186 else 'dinosaurios gigantes' if M>74 else 'cae el asteroide' if M>61 else 'mandan los mamíferos' if M>6 else 'de años',v(18.4,25.95),1 if x<W*.52 else -1,G)
    if 13.5<t<27: 
        d=Image.new('RGBA',(300,50),(0,0,0,0)); ImageDraw.Draw(d).text((2,8),'no está a escala',font=F(CS,27),fill=(255,255,255,150)); im.alpha_composite(fade(d,v(13.5,27)),(XI,1500))
    return np.asarray(im.convert('RGB'))
fr=lambda n:cv2.imread(f'build/f/{n:04d}.png')[...,::-1]
if __name__=='__main__':
    if sys.argv[1]=='--still':
        for t in map(float,sys.argv[2].split(',')): n=int(t*30); cv2.imwrite(f'build/s_{t:05.2f}.jpg',pinta(fr(n),n/30)[...,::-1],[1,92])
    else:
        a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,900)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','13','-pix_fmt','yuv420p','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',sys.argv[1]],stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(pinta(fr(n),n/30).tobytes())
        p.stdin.close(); p.wait()
