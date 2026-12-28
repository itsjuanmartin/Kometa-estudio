"""Medidor, rótulos, gráficas y exportación (1080x1920). python3 montaje.py FRAMES audio.wav salida.mp4 | FRAMES --still a,b DIR"""
import sys,os,subprocess,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
from escena import CUTS,sm,wob,toma,orb,orbpt,punto,suelo,salto,proy,camara,RS
from tiempo import FPS,END,D as DUR,MARCAS,PASO,SUELO
HERE=os.path.dirname(os.path.abspath(__file__)); FD=HERE+'/../../assets/fonts/'; W,H=1080,1920
F=lru_cache(None)(lambda n,s:ImageFont.truetype(FD+n+'.ttf',s)); A,N,CH,CS='BarlowCondensed-ExtraBold','BarlowCondensed-Bold','ChakraPetch-Bold','ChakraPetch-SemiBold'
G=(255,200,92); AZ=(126,208,255); B=(255,255,255); RJ=(255,92,74)
# una idea por rótulo, con descansos para mirar. (ini, fin, líneas[(texto,color,fuente,tamaño)])
CAP=[(0,4.4,[('SI CAES EN MERCURIO',B,A,118),('¿TE QUEMAS',G,A,168),('O TE CONGELAS?',AZ,A,150)]),
(4.95,8.5,[('De día',B,N,92),('430 grados',G,A,168)]),
(9.0,12.7,[('De noche',B,N,92),('180 bajo cero',AZ,A,142)]),
(17.7,21.6,[('Caes sin aire',B,N,92),('que te frene',G,A,140)]),
(22.5,26.4,[('Cada cráter',B,N,92),('es un golpe del espacio',G,A,104)]),
(27.1,30.9,[('Sin aire',B,N,92),('NO HAY SONIDO',G,A,140)]),
(36.8,40.9,[('Aquí pesas',B,N,92),('casi 3 veces menos',G,A,116)]),
(44.7,48.6,[('El Sol se ve',B,N,92),('3 veces más grande',G,A,116)]),
(49.1,53.6,[('Y quema',B,N,92),('7 veces más fuerte',G,A,118)]),
(55.1,59.2,[('En la sombra',B,N,92),('te congelas',AZ,A,158)]),
(60.8,65.3,[('Un paso al Sol',B,N,92),('y derrite el plomo',G,A,118)]),
(66.4,70.6,[('Un solo día dura',B,N,92),('176 días nuestros',G,A,122)]),
(71.4,77.4,[('El amanecer va tan lento',B,N,84),('que escapas caminando',G,A,104)]),
(79.1,83.4,[('En este cráter',B,N,92),('nunca entró el Sol',AZ,A,116)]),
(84.7,89.4,[('Y por eso esconde',B,N,92),('HIELO',AZ,A,210)]),
(90.6,93.4,[('TE QUEMAS',G,A,150),('Y TE CONGELAS',AZ,A,138)]),
(93.7,100.1,[('SÍGUEME',G,A,196),('para el próximo planeta',B,N,92)]),
(96.3,100.1,[('¿A cuál caemos mañana?',G,N,84)])]
YD={9:1450,7:1400,8:1400,16:1265,17:1490}; YC,XI,XD=1330,72,868   # textos a la izquierda y por encima del pie: libres de los botones
def es(v): return f'{v:,.0f}'.replace(',','.')
from scipy.interpolate import PchipInterpolator as Pch
_ALT=Pch([0,4.6,9,12.8,14.8,16.78],np.log([6100,5120,4880,4685,2196,122]))
def datos(t):   # altura en metros, temperatura °C, sol (veces el de la Tierra)
    if t<16.8: a=math.exp(_ALT(t))*1000
    elif t<43.2: o=toma(t); x,y,z=o['pos']; a=max(0,(y-suelo(x,z,.01))*1000-1.7)
    elif t<90: a=max(0,(toma(t)['pos'][1]-suelo(*[toma(t)['pos'][i] for i in (0,2)],.0015))*1000-1.7) if t>78 else 0
    else: x,y,z=toma(t)['pos']; a=max(0,(y-suelo(x,z,.01))*1000-1.7)
    T=[(0,430),(8.6,430),(9.6,-180),(13,-180),(14.5,400),(31,400),(36,410),(43.1,415),(43.2,405),(53.9,430),(54,-168),(PASO-.05,-170),(PASO+1.5,430),(65.9,430),(66.0,120),(66.8,300),(68.2,430),(69.8,250),(70.7,-120),(70.8,-90),(77.9,-150),(78,-160),(84,-173),(90,-173),(92,-150),(95,120),(100,260)]
    return a,float(np.interp(t,*zip(*T)))
mezcla=lambda a,b,k:tuple(int(a[i]+(b[i]-a[i])*k) for i in range(3))
eo=lambda k:1-(1-min(1,max(0,k)))**3
# ---------- rótulos: palabra a palabra
@lru_cache(None)
def bloque(i):
    L=CAP[i][2]; R=[]; T=[]; tot=0
    for s,c,f,z in L:
        while F(f,z).getlength(s)>XD-XI: z-=2
        T.append((s,c,F(f,z),z)); tot+=int(z*1.03)
    y=YD.get(i,YC)-tot//2; n=0
    for s,c,f,z in T:
        x=XI
        for w in s.split(' '):
            l=f.getlength(w); P=36; im=Image.new('RGBA',(int(l)+2*P,int(z*1.35)+2*P),(0,0,0,0)); m=Image.new('L',im.size,0); ImageDraw.Draw(m).text((P,P+5),w,font=f,fill=255,stroke_width=5)
            im.putalpha(m.filter(ImageFilter.GaussianBlur(9)).point(lambda v:int(v*.85))); ImageDraw.Draw(im).text((P,P),w,font=f,fill=c+(255,),stroke_width=1,stroke_fill=(0,0,0,120)); R.append((im,int(x)-P,int(y)-P,n)); x+=l+f.getlength(' '); n+=1
        y+=int(z*1.03)
    return R,tot
@lru_cache(None)
def velo(h,YC=YC):
    y,x=np.mgrid[0:H//4,0:W//4]; m=np.exp(-((y*4-YC-20)/(h*.66+110))**2-((x*4-430)/560)**4)*112; return Image.fromarray(np.dstack([np.zeros_like(m)]*3+[m]).astype(np.uint8),'RGBA').resize((W,H),Image.BILINEAR)
def fade(im,al):
    if al>=.995: return im
    im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*max(0,al)))); return im
def rotulos(im,t):
    act=[(i,a,b,*bloque(i),min(1,(b-t)/.22) if b<DUR else 1) for i,(a,b,L) in enumerate(CAP) if a<=t<b]
    for i,a,b,R,tot,out in act: im.alpha_composite(fade(velo(tot,YD.get(i,YC)),out*(1 if a==0 else eo((t-a)/.35))*(.4 if i==17 else 1)))
    for i,a,b,R,tot,out in act:
        for w,x,y,n in R:
            k=1 if a==0 else eo((t-a-n*.06)/.28)
            if k>0: im.alpha_composite(fade(w,k*out),(max(0,x),y+int((1-k)*34-(1-out)*14)))
# ---------- medidor del traje: altura arriba y termómetro de arco, con el frío a un lado y el fuego al otro
SS=2
def calor(tc):
    k=(tc+200)/660; P=((0,(90,170,255)),(.27,(170,226,255)),(.45,(255,232,190)),(.72,(255,186,74)),(1,(255,84,62)))
    for (a,c),(b,d) in zip(P,P[1:]):
        if k<=b: return mezcla(c,d,max(0,(k-a)/(b-a)))
    return P[-1][1]
def hud(im,t):
    a,tc=datos(t); on=sm(.0,.5,t+.35); C=calor(tc); hh=720; o=Image.new('RGBA',(W*SS,hh*SS),(0,0,0,0)); d=ImageDraw.Draw(o); S=lambda *q:tuple(int(x*SS) for x in q)
    amb=.6+1.6*sm(15.4,16.6,t)*(1-sm(18,20,t))+2.2*sm(32,34,t)*(t<SUELO+.5)+1.6*(PASO<t<PASO+1.6); dx,dy=wob(t,1)*2.2*amb,wob(t,6)*2.2*amb; X,Y=72+dx,232+dy
    d.rectangle(S(X,Y-26,X+7,Y+2),fill=C+(255,)); d.text(S(X+20,Y+3),'ALTURA',font=F(CS,30*SS),fill=C+(255,),anchor='ls')
    if a>=10000: s,u=es(a/1000),'km'
    elif a>=1000: s,u=f'{a/1000:.1f}'.replace('.',','),'km'
    elif a>=20: s,u=es(a),'m'
    else: s,u=f'{a:.1f}'.replace('.',','),'m'
    f=F(CH,104*SS); x=X*SS
    for ch in s: w=f.getlength('0') if ch.isdigit() else f.getlength('.'); d.text((x+w/2,(Y+102)*SS),ch,font=f,fill=(255,255,255,255),anchor='ms'); x+=w
    d.text((x+12*SS,(Y+102)*SS),u,font=F(CS,42*SS),fill=C+(255,),anchor='ls')
    # barra frío-calor con aguja
    y=Y+200; L=430; d.text(S(X,y-16),'TEMPERATURA',font=F(CS,24*SS),fill=(255,255,255,200),anchor='ls'); d.text(S(X+L,y-12),es(round(tc)).replace('-','−')+' °C',font=F(CH,50*SS),fill=C+(255,),anchor='rs'); q=(tc+200)/660; n=43
    for k in range(n):
        e=abs(k/(n-1)-q)<.012 or (k/(n-1)<=q if tc>0 else k/(n-1)>=q and k/(n-1)<=.303) or (tc>0 and .303>k/(n-1)); c=calor(-200+660*k/(n-1)); d.rectangle(S(X+k*10,y,X+k*10+6,y+(20 if e else 14)),fill=c+(255 if e else 70,))
    xq=X+q*(L-4)+2; d.polygon([S(xq-9,y+40),S(xq+9,y+40),S(xq,y+25)],fill=(255,255,255,255)); x0=X+.303*(L-4)+2; d.line(S(x0,y-5,x0,y+27),fill=(255,255,255,230),width=2*SS); d.text(S(x0,y+58),'0',font=F(CS,22*SS),fill=(255,255,255,190),anchor='ms')
    for a0,a1 in ((4.9,12.8),(60.8,65.3),(55.0,59.2)):
        if a0<t<a1: e=eo((t-a0)/.4)*min(1,(a1-t)/.25); z=8+5*math.sin(t*7); d.rounded_rectangle(S(X-16-z,y-62-z,X+L+14+z,y+66+z),radius=14*SS,outline=C+(int(255*e),),width=5*SS)
    # planeta: media cara de día y media de noche; el punto marca dónde estás
    cx,cy,R=930+dx,322+dy,84; o.alpha_composite(ICO(R*2*SS),S(cx-R,cy-R)); rr=R+15; g=t*22
    for k in range(48): q_=math.radians(k*7.5+g); l=9 if k%6==0 else 4; d.line(S(cx+rr*math.cos(q_),cy+rr*math.sin(q_),cx+(rr+l)*math.cos(q_),cy+(rr+l)*math.sin(q_)),fill=C+(230 if k%6==0 else 120,),width=2*SS)
    px,py=[float(np.interp(t,[0,12.8,16.8,31,31.3,43.1,43.3,53.9,54.1,59.5,61,65.9,66,70.7,70.9,77.9,78.1,92,97],v)) for v in ([-.45,.35,-.30,-.42,-.42,-.42,-.12,-.12,.03,.03,-.05,-.05,-.7,.7,.0,.10,.0,.0,.0],[0,0,-.1,.1,.1,.1,.2,.2,.0,.0,.0,.0,.1,.1,.05,.05,-.90,-.90,-.90])]; mx,my=cx+px*R,cy+py*R; pu=(t*1.4)%1; r=9+20*pu
    d.ellipse(S(mx-r,my-r,mx+r,my+r),outline=(255,255,255,int(255*(1-pu))),width=3*SS); d.ellipse(S(mx-9,my-9,mx+9,my+9),fill=RJ+(255,),outline=(255,255,255,255),width=3*SS)
    o=o.resize((W,hh),Image.LANCZOS); al=o.getchannel('A'); sh=Image.new('RGBA',(W,hh),(0,0,0,0)); sh.putalpha(al.filter(ImageFilter.GaussianBlur(3)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(9)).point(lambda v:int(min(255,v*1.2)*.75*on))); im.alpha_composite(sh,(0,3)); im.alpha_composite(fade(o,on))
@lru_cache(None)
def ICO(n): return Image.open(HERE+'/icono.png').convert('RGBA').resize((int(n),int(n)),Image.LANCZOS)
def marca(im,x,y,r,tx,al,lado=-1,sub=None,ry=None):   # diana + línea + etiqueta
    if al<=0: return
    l=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(l); f=F(CH,40); w=max(f.getlength(tx),F(CS,28).getlength(sub or '')); c=(255,255,255,255); L=r*.32; ry=ry or r; L=min(L,ry*.6)
    for sx in (-1,1):
        for sy in (-1,1): d.line((x+sx*r,y+sy*(ry-L),x+sx*r,y+sy*ry,x+sx*(r-L),y+sy*ry),fill=c,width=5,joint='curve')
    x1=x+lado*r; y1=y-ry; x2=min(max(x1+lado*46,60),W-60); y2=y1-54; a0=x2 if lado>0 else x2-w; a0=min(max(a0,60),W-60-w); d.line((x1,y1,x2,y2,a0+(w if lado>0 else 0),y2),fill=c,width=4,joint='curve'); d.text((a0,y2-12),tx,font=f,fill=c,anchor='ls')
    if sub: d.text((a0,y2+36),sub,font=F(CS,28),fill=G+(255,),anchor='ls')
    z=Image.new('RGBA',(W,H),(0,0,0,0)); z.putalpha(l.getchannel('A').filter(ImageFilter.GaussianBlur(7)).point(lambda v:int(min(255,v*2.4)*.75))); im.alpha_composite(fade(z,al)); im.alpha_composite(fade(l,al))
# ---------- gráficas dentro de la escena
def etiqueta(d,x,y,s,al,c=B,z=38):
    f=F(CH,z); d.text((x,y),s,font=f,fill=c+(int(255*al),),anchor='mm',stroke_width=3,stroke_fill=(0,0,0,int(190*al)))
def linea(im,P,c,al,w=6):   # trazo con brillo
    if len(P)<2 or al<=0: return
    x0,y0=max(0,int(min(p[0] for p in P))-50),max(0,int(min(p[1] for p in P))-50); x1,y1=min(W,int(max(p[0] for p in P))+50),min(H,int(max(p[1] for p in P))+50)
    if x1<=x0 or y1<=y0: return
    l=Image.new('RGBA',((x1-x0)*2,(y1-y0)*2),c+(0,)); ImageDraw.Draw(l).line([((a-x0)*2,(b-y0)*2) for a,b in P],fill=c+(255,),width=w*2,joint='curve'); l=l.resize((x1-x0,y1-y0),Image.LANCZOS); g=Image.new('RGBA',l.size,c+(0,)); g.putalpha(l.getchannel('A').filter(ImageFilter.GaussianBlur(14)).point(lambda v:min(255,int(v*1.8)))); im.alpha_composite(fade(g,al),(x0,y0)); im.alpha_composite(fade(l,al),(x0,y0))
def con_sombra(im,l,al,k=.62):
    z=Image.new('RGBA',l.size,(0,0,0,0)); z.putalpha(l.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(min(255,v*1.7)*k))); im.alpha_composite(fade(z,al)); im.alpha_composite(fade(l,al))
ESC=[22.4,79.0,84.6]   # escáner: recorre la escena y enciende los bordes de lo que se nombra
def escaner(x,t):
    for a in ESC:
        q=(t-a)/2.0
        if 0<=q<1:
            g=cv2.GaussianBlur(x.mean(2),(0,0),3); e=np.hypot(cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1)); e=np.clip(e/(np.percentile(e[::8,::8],97)+1e-3)-.22,0,1.3)**1.2; y=np.arange(H)[:,None]; f=480+(H-300)*eo(q*1.15); r=(f-y)/420.; m=np.where(r>=0,np.exp(-r*2.2),0)*(1-q)**.5; b=np.exp(-((y-f)/5.)**2)*.8*(1-q)
            x=x+(e*m*175)[...,None]*np.array([92,200,255],np.float32)/255+(b*np.ones((1,W),np.float32)*120)[...,None]*np.array([92,200,255],np.float32)/255
    return x
def rot(im,x,y,tx,x2,y2,al,c=B,z=42):   # línea guía y nombre (x2: comienzo del texto, siempre dentro de la zona libre)
    if al<=0: return
    l=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(l); f=F(CH,z); w=f.getlength(tx); x2=max(72,min(x2,W-60-w)); a,b=(x2,x2+w) if x<x2+w/2 else (x2+w,x2); q.line((x,y,a,y2,b,y2),fill=c+(255,),width=4,joint='curve'); q.text((x2,y2-13),tx,font=f,fill=c+(255,),anchor='ls'); con_sombra(im,l,al)
def graficas(im,t):
    if 4.9<=t<12.9:   # contorno de la mitad de día y de la mitad de noche
        for a0,a1,sg,c,tx in ((4.9,8.75,1,G,'LADO DEL SOL'),(8.9,12.9,-1,AZ,'LADO OSCURO')):
            if not a0<=t<a1: continue
            al=min(1,(a1-t)/.3); k=eo((t-a0)/.9); cam_,p,s_=orb(t); d=np.linalg.norm(p)/2440; be=math.acos(1/d); n=p/np.linalg.norm(p); e1=np.cross((0,1,0),n); e1/=np.linalg.norm(e1); e1=e1*(1 if e1[0]>0 else -1); e2=np.cross(n,e1); e2=e2*(1 if e2[1]>0 else -1)
            P=[]
            for u in np.linspace(-1,-1+2*k,int(80*k)+2): an=u*math.pi/2; v=2440*1.012*(n*math.cos(be)+(e1*sg*math.cos(an)+e2*math.sin(an))*math.sin(be)); x,y,_=proy(cam_,v-p); P.append((x*W,y*H))
            x,y,_=orbpt(t,2 if sg>0 else -2,-60); sd=s_/np.linalg.norm(s_); t1=n-sd*(n@sd); t1/=np.linalg.norm(t1); t2=np.cross(sd,t1); t2=t2*(1 if t2[1]>0 else -1); term=[(lambda q:(q[0]*W,q[1]*H))(proy(cam_,2440*(t1*math.cos(an)+t2*math.sin(an))-p)) for an in np.linspace(1.36,1.36-2.72*k,40)]; linea(im,P,c,al*(.82+.18*math.sin(t*5)),8); linea(im,term,c,al*.55,4)
            m=np.zeros((H,W),np.uint8); full=[P[0]]+P+term if k>.98 else None
            if full: 
                x,y,_=orbpt(t,30*sg,8); rot(im,x*W,y*H,tx,90 if sg>0 else 610,max(610,y*H-110),eo((t-a0-.9)/.4)*al,B)
    if 22.3<=t<26.8:   # borde del cráter protagonista
        al=min(1,(26.8-t)/.4); k=eo((t-22.3)/1.0); P=[]
        for a in np.linspace(-2.2,-2.2+6.2832*k,int(90*k)+2):
            q=punto(t,(80+14.6*math.sin(a),.62,80+14.6*math.cos(a)))
            if q[2]>0: P.append((q[0]*W,q[1]*H))
        linea(im,P,G,al*(.80+.20*math.sin(t*5)),7); q=punto(t,(80,.7,94.6)); k2=eo((t-23.1)/.4)*al
        if k2>0: rot(im,q[0]*W,q[1]*H,'28 km DE LADO A LADO',300,q[1]*H-80,k2)
    if 36.6<=t<41.0:  # báscula
        k=eo((t-37.2)/2.0); al=eo((t-36.6)/.35)*min(1,(41.0-t)/.25); kg=70-43.6*k; x0,x1,y=74,760,1040; l=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(l); q.text((x0-4,y-44),f'{kg:.0f} kg',font=F(CH,132),fill=mezcla(B,G,k)+(255,),anchor='ls')
        for i in range(41): x=x0+(x1-x0)*i/40; e=i/40<=.875*kg/70; c=mezcla((120,220,255),RJ,i/40); q.rectangle((x,y-(16 if e else 8),x+9,y+(16 if e else 8)),fill=c+(255 if e else 110,))
        xt=x0+(x1-x0)*.875+5; q.line((xt,y-28,xt,y+34),fill=(255,255,255,255),width=5); q.text((xt-40,y+62),'70 kg EN LA TIERRA',font=F(CH,34),fill=(255,255,255,255),anchor='mm'); con_sombra(im,l,al)
    if 44.6<=t<53.7:   # el Sol: tamaño visto desde aquí y desde la Tierra
        c,o=camara(t); x,y,z=proy(c,np.array(o['sun'])); x,y=x*W,y*H; r=math.tan(RS)/c.t/2*H; al=eo((t-44.6)/.5)*min(1,(48.8-t)/.3)
        if al>0:
            k=eo((t-45.2)/.9); linea(im,[(x+(r+16)*math.cos(a),y+(r+16)*math.sin(a)) for a in np.linspace(-1.57,-1.57+6.2832*k,int(80*k)+2)],G,al,6); rot(im,x-r*.75,y+r*.75,'DESDE MERCURIO',90,y+r+74,al*eo((t-45.6)/.4),B,40)
            a2=al*eo((t-46.6)/.4); r2=r/2.6; xx,yy=x+r+150,y+r*.55
            if a2>0: l=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(l); q.ellipse((xx-r2,yy-r2,xx+r2,yy+r2),fill=(255,226,150,255)); g=Image.new('RGBA',(W,H),(255,190,90,0)); g.putalpha(l.getchannel('A').filter(ImageFilter.GaussianBlur(20))); im.alpha_composite(fade(g,a2)); im.alpha_composite(fade(l,a2)); l=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(l); q.text((xx,yy+r2+44),'DESDE',font=F(CH,34),fill=B+(255,),anchor='ms'); q.text((xx,yy+r2+82),'LA TIERRA',font=F(CH,34),fill=B+(255,),anchor='ms'); con_sombra(im,l,a2)
        if 49.0<=t:   # fuerza de la luz: 1 frente a 7
            al=eo((t-49.0)/.35)*min(1,(53.7-t)/.25); l=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(l)
            for i,(n_,v,c_) in enumerate((('TIERRA',1,(150,215,255)),('MERCURIO',7,(255,150,60)))):
                y0=1010+i*112; q.text((72,y0),n_,font=F(CH,40),fill=B+(255,),anchor='ls')
                for j in range(v): e=eo((t-49.4-i*.4-j*.16)/.25); w=96; q.rectangle((72+j*(w+14),y0+16+int((1-e)*10),72+j*(w+14)+w*e,y0+48),fill=mezcla(c_,RJ,j/9 if i else 0)+(int(255*e),))
            con_sombra(im,l,al)
    if 55.0<=t<59.6:   # la línea entre sombra y luz
        al=eo((t-55.6)/.4)*min(1,(57.6-t)/.3)
        if al>0:
            o=toma(t); d=o['edge'][2]; x0=o['pos'][0]; P=[]
            for u in np.linspace(-.006,.006,40): zz=d-u*.06; hh=suelo(x0+u,zz,.0015); q=punto(t,(x0+u,hh,zz)); P.append((q[0]*W,q[1]*H)) if q[2]>0 else None
            y=np.median([p[1] for p in P]); rot(im,560,y-6,'AQUÍ EMPIEZA EL SOL',90,y-150,al,G,42)
    if PASO<=t<PASO+2.6 and int((t-PASO)*5)%2==0:   # alarma del traje
        l=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(l); q.rounded_rectangle((72,560,452,632),radius=12,fill=RJ+(235,)); q.text((262,597),'CALOR EXTREMO',font=F(CH,40),fill=B+(255,),anchor='mm'); im.alpha_composite(l)
    if 66.1<=t<70.75:   # contador de días terrestres
        n_=1+int(175*sm(66.2,70.0,t)); al=eo((t-66.1)/.3)*min(1,(70.75-t)/.2); l=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(l); q.text((72,1030),'DÍA',font=F(CH,54),fill=B+(255,),anchor='ls'); q.text((190,1030),str(n_),font=F(CH,150),fill=G+(255,),anchor='ls'); q.rectangle((74,1066,760,1078),fill=(255,255,255,80)); q.rectangle((74,1066,74+686*n_/176,1078),fill=G+(255,)); con_sombra(im,l,al)
    if 71.2<=t<77.6:   # velocidades
        al=eo((t-71.6)/.4)*min(1,(77.6-t)/.25); l=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(l)
        for i,(n_,v,c_) in enumerate((('EL AMANECER',3.6,G),('TÚ, CAMINANDO',5.0,AZ))):
            y0=960+i*104; e=eo((t-72.0-i*.9)/1.0); q.text((72,y0),n_,font=F(CH,38),fill=B+(255,),anchor='ls'); q.rectangle((72,y0+14,72+686*v/5.6*e,y0+36),fill=c_+(255,))
            if e>.02: q.text((760,y0),f'{v*e:.1f} km/h'.replace('.',','),font=F(CH,38),fill=c_+(255,),anchor='rs')
        if al>0: con_sombra(im,l,al)
@lru_cache(None)
def sombra_hud():   # oscurece la esquina del medidor solo cuando el fondo es claro
    y,x=np.mgrid[0:H//4,0:W//4]*4; m=165*np.exp(-(x/640.)**2-((y-350)/260.)**2)+70*np.exp(-((x-930)/210.)**2-((y-320)/200.)**2)+60*np.exp(-(y/260.)**2); z=np.zeros_like(m); return Image.fromarray(np.dstack([z,z,z,np.clip(m,0,185)]).astype(np.uint8),'RGBA').resize((W,H),Image.BILINEAR)
def comp(p,f):
    t=f/FPS; x=cv2.imread(p); x=cv2.resize(x,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); x+= (x-cv2.GaussianBlur(x,(0,0),2.2))*.45; n=np.random.default_rng(f).normal(0,3.0,(H//2,W//2)).astype(np.float32); x+=cv2.resize(n,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
    x=escaner(x,t); im=Image.fromarray(np.clip(x,0,255).astype(np.uint8)[:,:,::-1]).convert('RGBA'); graficas(im,t); lu=float(np.asarray(im.convert('L').crop((40,180,620,520)).resize((8,8))).mean())/255; im.alpha_composite(fade(sombra_hud(),min(1,max(0,(lu-.12)*1.9)))); hud(im,t); rotulos(im,t); return im.convert('RGB')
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
