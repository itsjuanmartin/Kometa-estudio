"""Mercurio: cámara y tomas. python3 escena.py --out DIR (--frames a,b | --range a b) [--h 1440] [--threads 4]"""
import numpy as np, ctypes as ct, os, sys, math, argparse, cv2
from concurrent.futures import ThreadPoolExecutor
from scipy.interpolate import PchipInterpolator as Pch
from tiempo import *
HERE=os.path.dirname(os.path.abspath(__file__)); B=HERE+'/build/'; TL=160.; rad=math.radians
class Cam(ct.Structure): _fields_=[(n,ct.c_float*3) for n in 'pruf']+[('t',ct.c_float)]
class Suelo(ct.Structure): _fields_=[('off',ct.c_float*6),('esc',ct.c_float*3),('amp',ct.c_float*3),('cr',ct.c_float*3),('sr',ct.c_float*3),('oy',ct.c_float),('ci',ct.c_int*6),('cf',ct.c_float*6),('cel',ct.c_float*3),('pied',ct.c_float),('oi',ct.c_int*6),('of',ct.c_float*6),('sun',ct.c_float*3)]+[(n,ct.c_float) for n in ('sunI','amb')]+[('edge',ct.c_float*4)]+[(n,ct.c_float) for n in ('edgeOn','lamp','hielo','hiB','sx','sz','sombra','polo','expo')]
def cam(pos,look,up=(0,1,0),fov=62,roll=0,sh=(0,0)):
    f=np.array(look,float); f/=np.linalg.norm(f); r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f)
    f=f+r*sh[0]+u*sh[1]; f/=np.linalg.norm(f); r=np.cross(f,u); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=math.cos(roll),math.sin(roll); r,u=r*c+u*s,u*c-r*s
    return Cam((ct.c_float*3)(*pos),(ct.c_float*3)(*r),(ct.c_float*3)(*u),(ct.c_float*3)(*f),math.tan(rad(fov)/2))
def wob(t,s): return math.sin(t*2.3+s)*.5+math.sin(t*5.1+s*2.7)*.3+math.sin(t*11.7+s*5)*.2
def sm(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def pol(yaw,pitch): return np.array([math.sin(yaw)*math.cos(pitch),math.sin(pitch),math.cos(yaw)*math.cos(pitch)])
def vaho(t):
    v=0
    for a,i,o in RESP:
        q=t-a-i
        if q>0: v=max(v,min(1,q/(o*.6))*math.exp(-max(0,q-o*.6)/.9))
    return v
ESC=(1.,31.7,1005.); AMP=(1.,.50/31.7,.55/1005); ROT=(0.,.6,1.9); CEL=(.004,.0009,.00021)
RS=rad(.70)     # radio aparente del Sol visto desde Mercurio
L=ct.CDLL(B+'motor.so')
def piramide():
    f=B+'pir.npy'
    if not os.path.exists(f):
        h=np.load(B+'relieve.npy'); o=[h.ravel()]
        for _ in range(8): h=(h[::2,::2]+h[1::2,::2]+h[::2,1::2]+h[1::2,1::2])/4; o.append(h.ravel())
        np.save(f+'.tmp.npy',np.concatenate(o)); os.replace(f+'.tmp.npy',f)
    return np.ascontiguousarray(np.load(f))
T_=piramide(); fp=lambda x:x.ctypes.data_as(ct.c_void_p)
def lugar(x,z,oy=0.,pied=.30):
    s=Suelo(); s.oy=oy; s.pied=pied; s.esc[:]=ESC; s.amp[:]=AMP; s.cr[:]=[math.cos(a) for a in ROT]; s.sr[:]=[math.sin(a) for a in ROT]; s.cel[:]=CEL
    for i in range(3):
        for j,v in enumerate((x*math.cos(ROT[i])-z*math.sin(ROT[i]),x*math.sin(ROT[i])+z*math.cos(ROT[i]))):
            q=(v*ESC[i])%TL; s.off[2*i+j]=q; q*=4096/TL; s.oi[2*i+j]=int(q); s.of[2*i+j]=q-int(q)
    for i in range(3):
        for j,v in enumerate((x,z)): q=v/CEL[i]; s.ci[2*i+j]=int(math.floor(q)); s.cf[2*i+j]=q-math.floor(q)
    return s
def suelo(x,z,w=.0004):
    o=np.zeros(1,np.float32); s=lugar(x,z,0.,0.); L.altura(fp(T_),ct.byref(s),ct.c_float(0),ct.c_float(0),ct.c_float(w),fp(o)); return float(o[0])
# ---------- tomas: devuelve posición absoluta, mirada y luz
def paso(t,a,b,f=1.39,am=1.):   # balanceo al caminar en gravedad baja
    k=sm(a,a+.6,t)*(1-sm(b-.6,b,t)); return .00006*am*k*abs(math.sin(math.pi*f*(t-a))),.012*am*k*math.sin(math.pi*f*(t-a))
FZ=Pch([16.8,20,22.4,26.6,29,31.2],[-6,26,43,57,66,78]); FY=Pch([16.8,20,22.4,26.6,29,31.2],[46,27,19.5,14,8,2.2])
LA=(63.18,39.61); LS=(132.22,152.56); LH=(35.6,112.54); LP=(33.0,60.0); LD=(101.,33.); LC=(77.2,75.4)
AY=Pch([31.2,32.6,34.0,34.9,35.4],[1.15,.42,.085,.012,.0])
def salto(t):
    a,b=SALTO; q=(t-a)/(b-a); return .0048*4*q*(1-q) if 0<q<1 else 0.
def toma(t,k=None):
    k=sum(t>=c for c in CUTS) if k is None else k; o=dict(sun=(0,.3,1),sunI=1.,amb=.010,fov=66,roll=0.,sh=(wob(t,1)*.002,wob(t,4)*.002),pied=.30,lamp=0.,hielo=0.,hiB=0.,edge=None,sombra=0.,expo=1.,pie=0.)
    if k==1:
        x=80+3*math.sin((t-16.8)*.22); z,y=float(FZ(t)),float(FY(t)); q=sm(26.6,31.2,t); tgt=np.array([80,-1.5,80+q*14])-np.array([x,y,z]); r=1+4*sm(18.4,16.8,t)
        o.update(pos=(x,y,z),look=tgt,sun=pol(rad(118),rad(15)),roll=.16*math.sin((t-16.8)*.5)*(1-q),sh=(wob(t,1)*.003*r,wob(t,4)*.003*r),amb=.03,expo=.95)
    elif k==2:
        x,z=LA; g=suelo(x,z); h=float(AY(min(t,35.4))) if t<35.4 else 0.; s=salto(t); im=math.exp(-max(0,t-35.4)/.16)*(t>=35.4); h2=h+.0017-.00055*im*math.sin(min(1,(t-35.4)/.16)*3.14 if t>35.4 else 0)+s
        p=np.interp(t,[31.2,33.8,35.2,36.4,39.6,40.6,41.4,42.6,43.2],[-78,-66,-44,-21,-13,-27,-33,-18,-12]); o.update(pos=(x,g+h2,z),look=pol(rad(28+10*sm(31.2,36,t)+7*sm(36,43,t)),rad(p)),sun=pol(rad(202),rad(21)),sombra=.94,pie=h+s,fov=70,pied=.34,sh=(wob(t,1)*(.0025+.010*sm(31.4,33,t)*(t<35.4)),wob(t,4)*(.0025+.010*sm(31.4,33,t)*(t<35.4))),amb=.05,roll=.03*wob(t,2)*(t<35.4))
    elif k==3:
        x,z=LS; g=suelo(x,z); q=sm(43.6,47.0,t); f=66*(7.6/66)**q; f=f*(1+.10*sm(47,54,t)); e=rad(4.6); s=pol(rad(40),e); o.update(pos=(x,g+.0017,z),look=pol(rad(40-.5*(1-q)*14),e-rad(1.4*f/7.6*.55)+.02*(1-q)),sun=s,fov=f,sh=(wob(t*.6,1)*.0016*f/66*3,wob(t*.6,4)*.0016*f/66*3),amb=.045,pied=.34,expo=float(np.exp(np.interp(q,[0,1],np.log([1.,.15]))))*(1+5*sm(52.2,54.1,t)**2))
    elif k==4:   # de la sombra a la luz
        x,z0=LP; b,rl=paso(t,54.6,63.6); w=np.interp(t,[54,54.6,PASO,63.4,66],[-.0074,-.0072,.0003,.0040,.0046]); z=z0+w; g=suelo(x,z,.0015); p=np.interp(t,[54,57,59.4,61,63,66],[-15,-17,-30,-33,-17,-10]); hot=sm(PASO-.1,PASO+.5,t)
        o.update(pos=(x,g+.0017+b,z),look=pol(rad(6*math.sin((t-54)*.4)),rad(p)),sun=pol(rad(196),rad(24)),edge=(.06,.998,z0-.0,2.2,.00012),sombra=.94*(hot>.02),fov=70,roll=rl,pied=.30,amb=.085,expo=1.35-.42*hot+1.1*hot*math.exp(-max(0,t-PASO)/.5),edgeA=True)
    elif k==5:   # un día entero en cinco segundos
        x,z=LD; g=suelo(x,z,.02); q=(t-66)/4.8; a=rad(2+176*sm(-.08,1.04,q)); s=np.array([math.cos(a)*.94,math.sin(a)*.90,.34*math.cos(a*.5)+.18]); s/=np.linalg.norm(s)
        o.update(pos=(x+.02*q,g+.055,z+.10*q),look=pol(rad(8),rad(-9)),sun=s,fov=64,amb=.035,expo=1.0)
    elif k==6:   # caminando por delante del amanecer
        x0,z0=LH; b,rl=paso(t,70.8,78.6,1.78,1.3); w=np.interp(t,[70.8,73.4,78],[0,-.0030,-.0138]); x,z=x0+w,z0+(t-70.8)*.0011; g=suelo(x,z,.0015); e=x0+np.interp(t,[70.8,73.4,75,78],[.0052,.0002,-.0024,-.0066])
        o.update(pos=(x,g+.0017+b,z),look=pol(rad(np.interp(t,[70.8,73.4,75.5,78],[17,17,15,13])),rad(np.interp(t,[70.8,73.4,76,78],[-17,-21,-14,-10]))),sun=pol(rad(80),rad(11)),edge=(.995,.10,e,.7,.00016),edgeA=True,fov=72,roll=rl,pied=.30,amb=.085,expo=1.25)
    elif k in (7,8):
        x,z0=LC; h=float(Pch([78,80.4,83.5,86.5,90],[.060,.012,.0020,.0017,.0017])(min(t,90))); z=z0+float(Pch([78,83.5,88,90,100],[-.070,-.0085,.0,.0012,.0012])(t)); g=suelo(x,z,.0015); up=float(Pch([90,91.2,93.6,97,100],[0,.0,1.2,9.,17.])(max(90,t))); p=float(Pch([78,79.6,81.8,84,87.5,90,92,94,97,100],[3,-3,-33,-27,-24,-15,5,-2,-32,-46])(t))
        o.update(pos=(x,g+h+up,z-up*.25),look=pol(rad(22+4*math.sin((t-78)*.3)),rad(p)),sun=pol(rad(214),rad(7.5)),fov=68,lamp=(.095+.125*sm(81,83.5,t))*sm(78,78.6,t)*(1+.0085*(h*1000/max(.35,-math.sin(rad(p))))**2)*(1-sm(91,93,t)),hielo=1.,hiB=HB+.002,polo=z0-.004-z,amb=.026,pied=.22,sh=(wob(t*.6,1)*.004,wob(t*.6,4)*.004),expo=1.15)
    o['sun']=np.array(o['sun'],float)/np.linalg.norm(o['sun']); return o
HB=suelo(LC[0],LC[1],.0015)+.0004
def orb(t):   # cámara en órbita (radios de Mercurio), Sol a la derecha
    q=t/16.8; r=np.exp(np.interp(t,[0,4.6,8.6,12.6,16.8],np.log([3.55,3.05,2.95,2.9,1.045]))) if t>0 else 3.55; r=float(Pch([0,4.6,9,12.8,14.8,16.8],np.log([3.5,3.1,3.0,2.92,1.9,1.05]))(t)); r=math.exp(r)
    az=rad(-6+10*q); p=np.array([math.sin(az),.10+.10*q,-math.cos(az)]); p/=np.linalg.norm(p); p*=r*2440; k=sm(12.8,16.8,t); f=-p/np.linalg.norm(p); s=np.array([1,.10,-.03]); s/=np.linalg.norm(s); tan=np.array([.1,1,0.]); f=f*(1-.35*k)+tan*k*.45
    return cam(p,f,fov=52+17*k,roll=-.20+.5*k,sh=(wob(t,1)*.0015*(1+9*k)+.0,wob(t,4)*.0015*(1+9*k)-.055*(1-k))),p,s
def orbpt(t,lo,la=0.,w=1.):   # punto del planeta (grados desde el meridiano que divide luz y sombra) -> fracción de pantalla
    c,p,s=orb(t); n=2440*w*np.array([math.sin(rad(lo))*math.cos(rad(la)),math.sin(rad(la)),-math.cos(rad(lo))*math.cos(rad(la))]); return proy(c,n-p)
def proy(c,d):
    f,r,u=[np.array(list(k)) for k in (c.f,c.r,c.u)]; z=d@f; return .5+(d@r)/z/c.t/2*16/9,.5-(d@u)/z/c.t/2,z
def camara(t,k=None):
    o=toma(t,k); return cam((0,0,0),o['look'],fov=o['fov'],roll=o['roll'],sh=o['sh']),o
def punto(t,P,k=None):   # punto absoluto (km) -> pantalla
    c,o=camara(t,k); return proy(c,np.array(P)-np.array(o['pos']))
class R:
    def __init__(s,h=1440,threads=4,spp=3):
        s.h=h; s.w=int(h*float(os.environ.get('ASPECTO','0.5625')))//2*2; s.spp=spp; s.pool=ThreadPoolExecutor(threads); s.A=np.load(HERE+'/../espacio-jupiter/build/tex.npz')['A']
    def run(s,fn,*a):
        out=np.zeros((s.h,s.w,3),np.float32); f=getattr(L,fn); f.restype=None; c=[ct.byref(x) if isinstance(x,ct.Structure) else fp(x) if isinstance(x,np.ndarray) else ct.c_float(x) if isinstance(x,float) else ct.c_int(x) for x in a]
        list(s.pool.map(lambda y:f(s.w,s.h,y,min(s.h,y+16),*c,fp(out)),range(0,s.h,16))); return out
    def mapa(s):
        m=cv2.imread(B+'mapa.jpg')[:,:,::-1].astype(np.float32)/255; g=m.mean(2,keepdims=True); m=g+(m-g)*np.array([.34,.34,.26],np.float32); m=m+(m-cv2.GaussianBlur(m,(0,0),3))*.8; m=np.clip(m,0,1)**1.5; return np.ascontiguousarray(m/m.mean()*.34*np.array([1.08,.98,.90],np.float32))
    def seg(s,t,k):
        if k==0:
            if not hasattr(s,'M'): s.M=s.mapa()
            c,p,sn=orb(t); return s.run('planeta',c,s.M,s.M.shape[1],s.M.shape[0],T_,s.A,sn.astype(np.float32),float(1.9+.004*t),float(RS*1.3)),c,dict(sun=sn,expo=1.,sunI=1.)
        c,o=camara(t,k); x,y,z=o['pos']; S=lugar(x,z,y,o['pied']); S.sun[:]=o['sun']; S.sunI=o['sunI']; S.amb=o['amb']; S.lamp=o['lamp']; S.hielo=o['hielo']; S.hiB=o['hiB']; S.sombra=o['sombra']; S.expo=o['pie']*1000; S.polo=o.get('polo',0.)
        if o['edge']:   # borde de luz: plano que pasa por una línea del suelo
            nx,nz,d,cot,so=o['edge']; ref=suelo(x,z,.0015)
            if k==4: d0=(d-z)*nz
            else: d0=(d-x)*nx
            S.edge[:]=[nx,nz,d0+(ref-y)*cot,cot]; S.edgeOn=so
        return s.run('suelo',c,T_,s.A,S,float(RS),s.spp),c,o
    def frame(s,fr):
        t=fr/FPS; k=sum(t>=c for c in CUTS); s.T=t; im,c,o=s.seg(t,k)
        return s.grade(s.fx(im,c,o,t,k),o,t,k,fr)
    def fx(s,im,c,o,t,k):
        h,w=im.shape[:2]; x,y,z=proy(c,np.array(o['sun'])); f=RS*(1.3 if k==0 else 1)/c.t/2*h
        if z>0:   # destello del Sol, según lo que asome
            X,Y=x*w,y*h; r=int(f*1.2+3); X0,X1,Y0,Y1=[int(v) for v in (max(0,X-r),min(w,X+r),max(0,Y-r),min(h,Y+r))]; v=0.
            if X1>X0 and Y1>Y0: v=float((im[Y0:Y1,X0:X1].mean(2)>4).sum())/(math.pi*f*f+1)
            if v>.004:
                v=min(1,v)**.6; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); dx,dy=(xx-X)/h,(yy-Y)/h; d=np.sqrt(dx*dx+dy*dy)+1e-4; an=np.arctan2(dy,dx); big=min(1,f/h/.05); q=np.maximum(d-f/h,0); g=.55*np.exp(-q/.028)+.16*np.exp(-q/.12)+.045*np.exp(-q/.45)
                st=sum(np.exp(-np.abs(dx*math.cos(a)+dy*math.sin(a))/(.0016+.0*d))*np.exp(-d/(.17 if i else .30)) for i,a in enumerate((1.571,.30,1.10,2.05,2.84)))*.5; im=im+(v*(g+st*(1-big)))[...,None]*np.array([1.0,.80,.56],np.float32)*(.9-.45*big)
                for q_,rr,cc in ((-.35,.030,(.9,.5,.2)),(-.62,.055,(.2,.5,.9)),(-1.0,.022,(.4,.9,.6)),(.45,.018,(.9,.6,.3))):   # reflejos en la visera
                    gx,gy=w/2+(X-w/2)*q_,h/2+(Y-h/2)*q_; e=np.hypot(xx-gx,yy-gy)/h; im=im+(v*(1-big)*.030*np.clip((rr-e)/.004,0,1)*(.4+.6*e/rr))[...,None]*np.array(cc,np.float32)
        # polvo al tocar suelo: parábolas limpias, sin aire
        for t0,n,am in ((SUELO,520,1.),(SALTO[0],160,.5),(SALTO[1],360,.8)):
            q=t-t0
            if k==2 and 0<=q<2.2:
                r=np.random.default_rng(int(t0*10)); a=r.uniform(0,6.283,n); v=r.uniform(.8,4.2,n)*am; vy=v*r.uniform(.25,.75,n); F,Rr,U=[np.array(list(j)) for j in (c.f,c.r,c.u)]; eye=1.7+(salto(t)*1000); lay=np.zeros((h,w,3),np.float32)
                def P(q): return np.stack([np.cos(a)*(.3+v*q),vy*q-1.85*q*q-eye,np.sin(a)*(.3+v*q)],1)
                p0,p1=P(q),P(max(0,q-.03))
                for i in range(n):
                    if p0[i,1]<-eye: continue
                    z0,z1=p0[i]@F,p1[i]@F
                    if z0<.25 or z1<.25: continue
                    A=[(w/2+(p@Rr)/zz/c.t*h/2,h/2-(p@U)/zz/c.t*h/2) for p,zz in ((p0[i],z0),(p1[i],z1))]
                    if max(abs(A[0][0]),abs(A[0][1]))>4000 or max(abs(A[1][0]),abs(A[1][1]))>4000: continue
                    b=float(r.random()**2*.8+.15)*min(1,(2.2-q)); cv2.line(lay,*[tuple(int(j*16) for j in e) for e in A],(b,b*.86,b*.72),max(1,int(h/1440*r.uniform(1,4)/z0)),cv2.LINE_AA,4)
                im=im+lay+cv2.GaussianBlur(lay,(0,0),h*.006)*.8
        return im
    def grade(s,im,o,t,k,fr):
        h,w=im.shape[:2]; im=np.maximum(im,0)*1.55*o['expo']; im=np.minimum(im,30)
        s4=cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA); b=np.minimum(np.maximum(s4-.9,0),4); bl=sum(cv2.GaussianBlur(b,(0,0),h/4*q)*g for q,g in ((.005,.28),(.022,.16),(.07,.10))); im=im+cv2.resize(bl,(w,h),interpolation=cv2.INTER_CUBIC)
        for c_,g,col in ((16.8,1.,(1,.86,.66)),(43.2,.5,(1,.8,.5)),(66.,.5,(1,.9,.8))):   # corte con fogonazo de Sol
            q=t-c_; e=math.exp(-q/.13) if q>=0 else math.exp(q/.07); 
            if e>.01: im=im+g*e*1.6*np.array(col,np.float32)
        a,b_,c,d,e=2.51,.03,2.43,.59,.14; x=im*.78; x=np.clip(x*(a*x+b_)/(x*(c*x+d)+e),0,1)**(1/2.2)
        if not hasattr(s,'vis'):
            yy,xx=np.mgrid[0:h,0:w]; s.vg=(1-.26*np.clip(np.hypot((xx-w/2)/w*1.1,(yy-h/2)/h)*1.45-.35,0,1)**1.5)[...,None].astype(np.float32); X=(xx-w/2)/(w/2); Y=(yy-h*.5)/(h/2); e=np.sqrt((np.abs(X)/1.10)**3.4+(np.abs(Y)/1.045)**3.4+1e-6); s.vis=(1-np.clip((e-.90)/.12,0,1)**1.3).astype(np.float32)
            s.edge=(np.exp(-((e-.905)/.012)**2)*np.clip(.4-Y*.5-X*.5,0,1)).astype(np.float32); s.fogm=(np.clip((Y-.42)*1.7,0,1)**1.4*(.75+.5*cv2.GaussianBlur(cv2.resize(s.A[20],(w,h),interpolation=cv2.INTER_CUBIC),(0,0),h/30))).astype(np.float32)
        v=1. if k in (0,2,4,6,7,8) else .0 if k in (3,5) else float(np.interp(t,[16.8,17.6,26,27],[1,0,0,1])); v=0. if __import__('os').environ.get('SIN_VISOR') else v; x=x*s.vg; x=x*(1-v*(1-s.vis))[...,None]+v*(s.edge*.10)[...,None]*np.array([.8,.9,1.],np.float32)
        fog=vaho(t)*v*(.45 if k==4 else .22); fc=(.60,.62,.66) if k!=4 else (.62,.72,.82); x=x*(1-(s.fogm*fog)[...,None])+(s.fogm*fog)[...,None]*np.array(fc,np.float32)*(.45 if k>=6 else .8)
        return (np.clip(x,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--out',required=True); p.add_argument('--frames'); p.add_argument('--range',nargs=2,type=int); p.add_argument('--h',type=int,default=1440); p.add_argument('--threads',type=int,default=4); p.add_argument('--spp',type=int,default=3); a=p.parse_args()
    import time; os.makedirs(a.out,exist_ok=True); r=R(a.h,a.threads,a.spp)
    for f in ([int(x) for x in a.frames.split(',')] if a.frames else range(*a.range)):
        o=f'{a.out}/f{f:04d}.jpg'
        if a.range and os.path.exists(o): continue
        q=time.time(); im=r.frame(f); cv2.imwrite(o+'.tmp.jpg',im[:,:,::-1],[1,96]); os.replace(o+'.tmp.jpg',o); print(f,round(time.time()-q,2),flush=True)
