"""Medidor, rótulos, gráficas y exportación (1080x1920). python3 montaje.py FRAMES audio.wav salida.mp4 | FRAMES --still a,b DIR"""
import sys,os,subprocess,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
from escena import alt,FPS,END,CUTS,sm,wob
HERE=os.path.dirname(os.path.abspath(__file__)); FD=HERE+'/../../assets/fonts/'; W,H=1080,1920
F=lru_cache(None)(lambda n,s:ImageFont.truetype(FD+n+'.ttf',s)); A,N,CH,CS='BarlowCondensed-ExtraBold','BarlowCondensed-Bold','ChakraPetch-Bold','ChakraPetch-SemiBold'
G=(255,200,92); B=(255,255,255); RJ=(255,92,74)
# una idea por rótulo, con descansos para mirar. (ini, fin, líneas[(texto,color,fuente,tamaño)])
CAP=[(0,3.25,[('SI CAES EN JÚPITER',B,A,128),('¿HAY SUELO?',G,A,200)]),
(3.55,6.3,[('Esta tormenta',B,N,92),('es mayor que la Tierra',G,A,108)]),
(8.9,11.7,[('ENTRAS A',B,A,100),('170.000 km/h',G,A,176)]),
(13.0,15.9,[('Nubes de hielo',G,A,128),('a 130 grados bajo cero',B,N,88)]),
(16.7,19.8,[('Tu cuerpo ya pesa',B,N,92),('2,5 veces más',G,A,134)]),
(20.6,23.3,[('Nubes que huelen a',B,N,92),('huevo podrido',G,A,134)]),
(24.6,27.5,[('Tormentas de agua',B,N,92),('CON RAYOS',G,A,160)]),
(31.3,33.9,[('1995: una sonda',B,N,92),('cayó hasta aquí',G,A,124)]),
(34.1,36.9,[('Resistió',B,N,92),('58 minutos',G,A,144)]),
(38.0,40.9,[('Más abajo',B,N,92),('no ha llegado nadie',G,A,116)]),
(41.4,44.2,[('El gas se aprieta tanto',B,N,92),('que se vuelve LÍQUIDO',G,A,112)]),
(45.2,47.9,[('Aquí el hidrógeno',B,N,92),('se vuelve METAL',G,A,132)]),
(48.4,51.0,[('Más caliente que',B,N,92),('la superficie del Sol',G,A,112)]),
(52.0,55.2,[('Ni siquiera el centro',B,N,92),('es sólido',G,A,150)]),
(55.9,57.6,[('NUNCA HUBO SUELO',G,A,158)]),
(57.75,60,[('SÍGUEME',G,A,196),('para ver más allá',B,N,98)])]
# capa en la que estás: (ini, fin, número, nombre)
CAPAS=[(12.6,16.2,1,'HIELO DE AMONÍACO'),(16.5,23.3,2,'NUBES DE AZUFRE'),(23.6,30.8,3,'NUBES DE AGUA'),(37.6,44.3,4,'HIDRÓGENO LÍQUIDO'),(44.7,51.1,5,'HIDRÓGENO METÁLICO'),(51.6,55.4,6,'NÚCLEO')]
YD={1:1400,7:1545,8:1600}   # junto a la sonda el texto baja para no taparla
YC=1330   # centro del bloque de texto: siempre en el mismo sitio, fuera de los botones de Instagram
def es(v): return f'{v:,.0f}'.replace(',','.')
TP=[(-146,153,22.7),(-900,1600,4000),(-20000,8000,2.0e6),(-30000,11000,6e6),(-42000,15000,1.6e7),(-69911,24000,4.5e7)]
def datos(t):
    a=alt(t)
    if a>-146:
        if a>300: return a,-163.,0.
        return a,float(-163 if a>50 else np.interp(a,[-146,0,50],[153,-108,-163])),float(np.exp(np.interp(a,[-146,-60,0,50,96],np.log([22.7,5,1,.1,.004]))))
    x=[np.log(-q[0]) for q in TP]; l=np.log(-a); return a,float(np.interp(l,x,[q[1] for q in TP])),float(np.exp(np.interp(l,x,np.log([q[2] for q in TP]))))
mezcla=lambda a,b,k:tuple(int(a[i]+(b[i]-a[i])*k) for i in range(3))
eo=lambda k:1-(1-min(1,max(0,k)))**3
# ---------- rótulos: palabra a palabra
@lru_cache(None)
def bloque(i):
    L=CAP[i][2]; R=[]; T=[]; tot=0
    for s,c,f,z in L:
        while F(f,z).getlength(s)>W-150: z-=2
        T.append((s,c,F(f,z),z)); tot+=int(z*1.03)
    y=YD.get(i,YC)-tot//2; n=0
    for s,c,f,z in T:
        x=(W-f.getlength(s))/2
        for w in s.split(' '):
            l=f.getlength(w); P=36; im=Image.new('RGBA',(int(l)+2*P,int(z*1.35)+2*P),(0,0,0,0)); m=Image.new('L',im.size,0); ImageDraw.Draw(m).text((P,P+5),w,font=f,fill=255,stroke_width=5)
            im.putalpha(m.filter(ImageFilter.GaussianBlur(9)).point(lambda v:int(v*.85))); ImageDraw.Draw(im).text((P,P),w,font=f,fill=c+(255,),stroke_width=1,stroke_fill=(0,0,0,120)); R.append((im,int(x)-P,int(y)-P,n)); x+=l+f.getlength(' '); n+=1
        y+=int(z*1.03)
    return R,tot
@lru_cache(None)
def velo(h,YC=YC):
    y,x=np.mgrid[0:H//4,0:W//4]; m=np.exp(-((y*4-YC-20)/(h*.66+110))**2-((x*4-W/2)/640)**4)*112; return Image.fromarray(np.dstack([np.zeros_like(m)]*3+[m]).astype(np.uint8),'RGBA').resize((W,H),Image.BILINEAR)
def fade(im,al):
    if al>=.995: return im
    im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*max(0,al)))); return im
def rotulos(im,t):
    for i,(a,b,L) in enumerate(CAP):
        if a<=t<b:
            R,tot=bloque(i); out=min(1,(b-t)/.22) if b<60 else 1; im.alpha_composite(fade(velo(tot,YD.get(i,YC)),out*(1 if a==0 else eo((t-a)/.35))))
            for w,x,y,n in R:
                k=1 if a==0 else eo((t-a-n*.075)/.30)
                if k>0: im.alpha_composite(fade(w,k*out),(max(0,x),y+int((1-k)*34-(1-out)*14)))
# ---------- medidor del traje
SS=2
@lru_cache(None)
def ICO(n): return Image.open(HERE+'/icono.png').convert('RGBA').resize((int(n),int(n)),Image.LANCZOS)
def hud(im,t):
    a,tc,p=datos(t); up=a>=0; v=abs(a); on=sm(.0,.5,t+.35); calor=float(np.clip(np.log10(max(1,tc/100+1))/2.2,0,1)) if tc>0 else 0
    C=mezcla((150,232,255),(255,196,92),min(1,calor*2)) if calor<.5 else (255,196,92); hh=720; o=Image.new('RGBA',(W*SS,hh*SS),(0,0,0,0)); d=ImageDraw.Draw(o); S=lambda *q:tuple(int(x*SS) for x in q)
    amb=.6+1.6*sm(8.4,9.6,t)*(1-sm(11,13,t))+2.2*sm(53,55.5,t)*(t<55.6); dx,dy=wob(t,1)*2.2*amb,wob(t,6)*2.2*amb   # vibra con la nave
    X,Y=72+dx,232+dy
    d.rectangle(S(X,Y-26,X+7,Y+2),fill=C+(255,)); d.text(S(X+20,Y+3),'ALTURA' if up else 'PROFUNDIDAD',font=F(CS,30*SS),fill=C+(255,),anchor='ls')
    vv=round(v,-2) if v>3000 and not up else v; s=es(vv); f=F(CH,104*SS); x=X*SS
    for ch in s:   # cifras de ancho fijo: no bailan
        w=(f.getlength('0') if ch!='.' else f.getlength('.')*1.0); d.text((x+w/2,(Y+102)*SS),ch,font=f,fill=(255,255,255,255),anchor='ms'); x+=w
    d.text((x+12*SS,(Y+102)*SS),'km',font=F(CS,42*SS),fill=C+(255,),anchor='ls')
    # barras de temperatura y presión
    te=es(round(tc,-2) if abs(tc)>1000 else round(tc))+' °C'; pr='0 atm' if p<.05 else f'{p:.1f}'.replace('.',',')+' atm' if p<30 else es(float(f'{p:.2g}'))+' atm' if p<1e6 else f'{p/1e6:.0f} millones atm'
    for j,(n,tx,q) in enumerate((('TEMP',te,np.interp(np.sign(tc)*np.log10(1+abs(tc)/60),[-.6,2.61],[.03,1])),('PRESIÓN',pr,np.interp(np.log10(max(p,.01)),[-2,7.66],[.02,1])))):
        yy=Y+150+j*62; d.text(S(X,yy+2),n,font=F(CS,23*SS),fill=(255,255,255,190),anchor='ls'); d.text(S(X+372,yy+2),tx,font=F(CH,29*SS),fill=(255,255,255,255),anchor='rs')
        for k in range(31):
            e=k/30<=q; c=mezcla((120,220,255),G,min(1,k/15)) if k<15 else mezcla(G,RJ,(k-15)/15); d.rectangle(S(X+k*12,yy+12,X+k*12+8,yy+(24 if e else 20)),fill=c+(255 if e else 60,))
    # corte del planeta: por dónde vas
    cx,cy,R=930+dx,322+dy,84
    o.alpha_composite(ICO(R*2*SS),S(cx-R,cy-R)); W0,W1=212,328   # Júpiter con una cuña abierta hacia el núcleo
    for r,c in ((.985,(236,190,132)),(.93,(214,124,58)),(.70,(168,84,40)),(.42,(142,150,176))): d.pieslice(S(cx-r*R,cy-r*R,cx+r*R,cy+r*R),W0,W1,fill=c+(255,))
    for q in (W0,W1): q=math.radians(q); d.line(S(cx,cy,cx+R*math.cos(q),cy+R*math.sin(q)),fill=(40,22,14,255),width=3*SS)
    d.ellipse(S(cx-.2*R,cy-.2*R,cx+.2*R,cy+.2*R),fill=(255,236,190,255))
    rr=R+15; g=t*22
    for k in range(48): q=math.radians(k*7.5+g); l=9 if k%6==0 else 4; d.line(S(cx+rr*math.cos(q),cy+rr*math.sin(q),cx+(rr+l)*math.cos(q),cy+(rr+l)*math.sin(q)),fill=C+(230 if k%6==0 else 120,),width=2*SS)
    ym=cy-R-(min(52,np.log10(max(1,a))*9.6) if up else 0)+(0 if up else R*v/69911); pu=(t*1.4)%1
    for k in range(14): yy=cy-R-52+k*(ym-cy+R+52)/14; d.ellipse(S(cx-2,yy-2,cx+2,yy+2),fill=(255,255,255,60+k*13))
    r=9+20*pu; d.ellipse(S(cx-r,ym-r,cx+r,ym+r),outline=(255,255,255,int(255*(1-pu))),width=3*SS); d.ellipse(S(cx-9,ym-9,cx+9,ym+9),fill=RJ+(255,),outline=(255,255,255,255),width=3*SS)
    o=o.resize((W,hh),Image.LANCZOS); al=o.getchannel('A'); sh=Image.new('RGBA',(W,hh),(0,0,0,0)); sh.putalpha(al.filter(ImageFilter.GaussianBlur(3)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(9)).point(lambda v:int(min(255,v*1.2)*.70*on))); im.alpha_composite(sh,(0,3)); im.alpha_composite(fade(o,on))
    # regla vertical que corre con la caída
    m=Image.new('RGBA',(120*SS,760*SS),(0,0,0,0)); d=ImageDraw.Draw(m); u=(math.log10(max(1,a+1))*-9 if up else 40+math.log10(1+v)*11)*46
    for k in range(-1,18):
        yy=k*46-(u%46); n=int(k+u//46); e=max(0,1-abs(yy-380)/380)**.7; big=n%5==0; d.line(S(0,yy,34 if big else 16,yy),fill=C+(int(230*e),),width=(4 if big else 3)*SS)
    d.polygon([S(46,380),S(66,368),S(66,392)],fill=(255,255,255,235)); m=m.resize((120,760),Image.LANCZOS); im.alpha_composite(fade(m,.85*on),(0,600))
def capas(im,t):   # rótulo de capa bajo el medidor
    for a,b,n,s in CAPAS:
        if a<=t<b:
            k=eo((t-a)/.4); al=k*min(1,(b-t)/.25); l=Image.new('RGBA',(W,130),(0,0,0,0)); d=ImageDraw.Draw(l); f=F(CH,38); g=F(CS,24); w=max(280,f.getlength(s)); x=72; r=x+(w+48)*k
            d.rectangle((x,14,r,118),fill=(8,12,18,150)); d.rectangle((x,14,x+7,118),fill=G+(255,)); d.text((x+24,46),f'CAPA {n} DE 6',font=g,fill=G+(255,),anchor='ls'); 
            for q in range(6): xx=x+190+q*22; d.rectangle((xx,30,xx+16,44),fill=(G if q<n else (255,255,255))+(255 if q<n else 70,))
            d.text((x+24,98),s,font=f,fill=(255,255,255,255),anchor='ls'); M=Image.new('L',(W,130),0); ImageDraw.Draw(M).rectangle((x,0,max(x+1,r),130),fill=255); l.putalpha(Image.fromarray((np.asarray(l.getchannel('A'))*(np.asarray(M)>0)).astype(np.uint8))); im.alpha_composite(fade(l,al),(0,508))
def marca(im,x,y,r,tx,al,lado=-1,sub=None,ry=None):   # diana + línea + etiqueta
    if al<=0: return
    l=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(l); f=F(CH,40); w=max(f.getlength(tx),F(CS,28).getlength(sub or '')); c=(255,255,255,255); L=r*.32; ry=ry or r; L=min(L,ry*.6)
    for sx in (-1,1):
        for sy in (-1,1): d.line((x+sx*r,y+sy*(ry-L),x+sx*r,y+sy*ry,x+sx*(r-L),y+sy*ry),fill=c,width=5,joint='curve')
    x1=x+lado*r; y1=y-ry; x2=min(max(x1+lado*46,60),W-60); y2=y1-54; a0=x2 if lado>0 else x2-w; a0=min(max(a0,60),W-60-w); d.line((x1,y1,x2,y2,a0+(w if lado>0 else 0),y2),fill=c,width=4,joint='curve'); d.text((a0,y2-12),tx,font=f,fill=c,anchor='ls')
    if sub: d.text((a0,y2+36),sub,font=F(CS,28),fill=G+(255,),anchor='ls')
    z=Image.new('RGBA',(W,H),(0,0,0,0)); z.putalpha(l.getchannel('A').filter(ImageFilter.GaussianBlur(7)).point(lambda v:int(min(255,v*2.4)*.75))); im.alpha_composite(fade(z,al)); im.alpha_composite(fade(l,al))
# ---------- gráficas dentro de la escena
TI=Image.open(HERE+'/build/tierra.png').convert('RGBA')
def etiqueta(d,x,y,s,al,c=B,z=38):
    f=F(CH,z); d.text((x,y),s,font=f,fill=c+(int(255*al),),anchor='mm',stroke_width=3,stroke_fill=(0,0,0,int(190*al)))
def graficas(im,t):
    d=ImageDraw.Draw(im)
    if 3.6<=t<5.75:   # la Tierra a la misma escala, junto a la Mancha Roja
        q=t/CUTS[0]; hg=71.492*math.exp(np.interp(q,[0,.55,1],[math.log(4.35),math.log(.75),math.log(.03)])); D=12.742/(2*math.tan(math.radians(np.interp(q,[0,1],[38,70]))/2)*hg)*H; k=eo((t-3.6)/.5); al=k*min(1,(5.75-t)/.25); D=max(8,int(D*(.6+.4*k)))
        x=int(W*.75+(1-k)*300); y=int(H*np.interp(t*24,[80,100,120,140],[.555,.545,.515,.49])); e=TI.resize((D,D),Image.LANCZOS); g=Image.new('RGBA',(D+120,D+120),(0,0,0,0)); ImageDraw.Draw(g).ellipse((52,52,D+68,D+68),fill=(90,170,255,150)); g=g.filter(ImageFilter.GaussianBlur(18)); im.alpha_composite(fade(g,al),(max(0,x-D//2-60),y-D//2-60)); 
        l=Image.new('RGBA',(W,H),(0,0,0,0)); l.paste(e,(x-D//2,y-D//2),e); im.alpha_composite(fade(l,al)); etiqueta(d,min(x,W-120),y-D//2-34,'TIERRA',al)
        marca(im,W*np.interp(t*24,[80,100,120,140],[.305,.29,.33,.37]),H*np.interp(t*24,[80,100,120,140],[.622,.607,.572,.545]),np.interp(t*24,[80,140],[165,300]),'MANCHA ROJA',eo((t-3.7)/.4)*min(1,(5.75-t)/.25),-1,None,np.interp(t*24,[80,140],[88,150]))
    if 31.4<=t<34.0:
        q=(t-30.6)/6.4; z=np.interp(q,[0,.45,1],[30,11,8.2]); xx=np.interp(q,[0,.5,1],[5.5,.35,-1.1]); yy=np.interp(q,[0,.3,.55,.8,1],[-15,-5.0,-2.4,-.6,9]); k=1/(2*z*math.tan(math.radians(36)))
        px,py=W*.5+xx*k*H,H*(.5-yy*k); 
        if py<H-60: marca(im,px,py,max(38,.72*k*H),'SONDA GALILEO',eo((t-31.4)/.4)*min(1,(34-t)/.25),-1)
    if 16.8<=t<19.8:  # báscula
        k=eo((t-17.0)/1.5); al=eo((t-16.8)/.3)*min(1,(19.8-t)/.22); kg=70+107*k; x0,x1,y=250,830,985; l=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(l)
        etiqueta(q,540,y-88,f'{kg:.0f} kg',1,mezcla(B,G,k),112)
        for i in range(41):
            x=x0+(x1-x0)*i/40; e=i/40<=.395+.61*k; c=mezcla((120,220,255),RJ,i/40); q.rectangle((x,y-(16 if e else 8),x+8,y+(16 if e else 8)),fill=c+(255 if e else 110,))
        xt=x0+(x1-x0)*.395+4; q.line((xt,y-26,xt,y+30),fill=(255,255,255,255),width=5); etiqueta(q,xt,y+54,'70 kg EN LA TIERRA',1,B,32); s=l.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(min(255,v*1.6)*.6)); z=Image.new('RGBA',(W,H),(0,0,0,0)); z.putalpha(s); im.alpha_composite(fade(z,al)); im.alpha_composite(fade(l,al))
    if 34.1<=t<37:   # cronómetro de la sonda y señal
        al=eo((t-34.1)/.3)*min(1,(37-t)/.2); mt=58*min(1,(t-34.1)/2.25); dead=t>=36.4; l=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(l); y=1385
        if not dead or int(t*10)%3: etiqueta(q,540,y,'SEÑAL PERDIDA' if dead else f'{int(mt):02d}:{int(mt*60)%60:02d}',1,RJ if dead else B,72 if dead else 84)
        P=[(200+j*4,y-92+(0 if dead else math.sin(j*.5+t*26)*20*math.sin(j*.021)*(1-.6*mt/58)*(.6+.4*math.sin(j*1.7+t*40)))) for j in range(171)]; q.line(P,fill=(RJ if dead else (150,232,255))+(255,),width=4,joint='curve'); im.alpha_composite(fade(l,al))
@lru_cache(None)
def sombra_hud():   # oscurece la esquina del medidor solo cuando el fondo es claro
    y,x=np.mgrid[0:H//4,0:W//4]*4; m=150*np.exp(-(x/620.)**2-((y-330)/250.)**2)+70*np.exp(-((x-930)/210.)**2-((y-320)/200.)**2)+60*np.exp(-(y/260.)**2); z=np.zeros_like(m); return Image.fromarray(np.dstack([z,z,z,np.clip(m,0,185)]).astype(np.uint8),'RGBA').resize((W,H),Image.BILINEAR)
def comp(p,f):
    t=f/FPS; x=cv2.imread(p); x=cv2.resize(x,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); x+= (x-cv2.GaussianBlur(x,(0,0),2.2))*.45; n=np.random.default_rng(f).normal(0,3.0,(H//2,W//2)).astype(np.float32); x+=cv2.resize(n,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
    im=Image.fromarray(np.clip(x,0,255).astype(np.uint8)[:,:,::-1]).convert('RGBA'); graficas(im,t); lu=float(np.asarray(im.convert('L').crop((40,180,620,520)).resize((8,8))).mean())/255; im.alpha_composite(fade(sombra_hud(),min(1,max(0,(lu-.12)*1.9)))); hud(im,t); capas(im,t); rotulos(im,t); return im.convert('RGB')
def job(a): return comp(*a).tobytes()
if __name__=='__main__':
    D=sys.argv[1]; P=lambda f:f'{D}/f{f:04d}.jpg'
    if sys.argv[2]=='--still':
        os.makedirs(sys.argv[4],exist_ok=True)
        for f in map(int,sys.argv[3].split(',')): comp(P(f),f).save(f'{sys.argv[4]}/s{f:04d}.jpg',quality=92)
        sys.exit()
    from multiprocessing import Pool
    os.makedirs(os.path.dirname(sys.argv[3]) or '.',exist_ok=True)
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',sys.argv[2],'-c:v','libx264','-crf','20','-maxrate','14M','-bufsize','24M','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-af','loudnorm=I=-15:TP=-1.5:LRA=14','-ar','48000','-movflags','+faststart','-shortest',sys.argv[3]],stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(job,[(P(f),f) for f in range(END)],chunksize=4): ff.stdin.write(b)
    ff.stdin.close(); sys.exit(ff.wait())
