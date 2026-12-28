"""¿Hacia dónde va el Sol?  python3 escena.py t0 [t1 …] | render ini fin paso resto"""
import numpy as np, cv2, ctypes as C, sys, os
from scipy.interpolate import PchipInterpolator as PC, CubicSpline as CS
os.chdir(os.path.dirname(os.path.abspath(__file__))); W,H,FPS,D=int(os.environ.get('AN',1080)),int(os.environ.get('AN',1080))*16//9,30,30.0; TAU=2*np.pi
L=C.CDLL('./build/motor.so'); fp=lambda a:a.ctypes.data_as(C.POINTER(C.c_float)); f=C.c_float; F32=lambda x:np.ascontiguousarray(x,np.float32)
RS=.02; RG=8.2; Z0=.42
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
#          radio órbita, tamaño, vueltas por lap, fase, color estela, eje
PL=[('mercurio',1.95,.13,512,.10,(.75,.66,.58),(0,.1,1)),('venus',2.75,.22,330,.62,(1.1,.78,.36),(.1,0,-1)),('tierra',3.75,.25,212,.02,(.22,.62,1.5),(.38,.1,.92)),('marte',4.85,.18,150,.42,(1.35,.36,.16),(.3,.3,.9)),
    ('jupiter',6.9,.72,84,.80,(1.15,.84,.58),(.05,.05,1)),('saturno',9.4,.58,57,.30,(1.1,.92,.56),(.42,-.25,.87)),('urano',11.8,.38,40,.12,(.42,1.1,1.15),(1,.2,.1)),('neptuno',14.0,.37,30,.58,(.24,.42,1.5),(.4,.2,.9))]
ATM=dict(mercurio=(0,0,0),venus=(.5,.36,.16),tierra=(.16,.42,1.1),marte=(.30,.14,.08),jupiter=(.14,.11,.08),saturno=(.12,.10,.06),urano=(.08,.24,.28),neptuno=(.06,.14,.5))
# --- tiempo: avance del Sol (vueltas), distancia de cámara…
W0=.0009   # vueltas/s en primer plano
_k=np.array([0,9.5,12,15,18,21,24,26,27.6,30.]); _v=np.array([1,1,3.5,26,95,112,70,16,1.6,1.])*W0
_t=np.linspace(0,30,6001); _w=np.exp(PC(_k,np.log(_v))(_t)); 
_b=np.interp(_t,[9.5,17,24,27.5],[0,1,1,0]); _e=1-((_w[1:]+_w[:-1])/2*(_t[1]-_t[0])).sum(); _bs=_b*_b; _w=_w+_bs*_e/((_bs[1:]+_bs[:-1])/2*(_t[1]-_t[0])).sum(); LAP=np.concatenate([[0],np.cumsum((_w[1:]+_w[:-1])/2*(_t[1]-_t[0]))])
lap=lambda t:np.interp(t,_t,LAP)
per=lambda k,v:CS(np.array(k,float),np.array(list(v[:-1])+[v[0]],float),bc_type='periodic')
mono=lambda k,v:PC(k,v)
dist=lambda t:np.exp(mono([0,2.5,6,9.5,12.5,16,19,22,24.6,27.2,29.0,30],np.log([.150,.158,.215,.30,.95,8,29,36,35,4.2,.21,.150]))(t))
elev=mono([0,5,9.5,13,17,20,23.5,26.5,29,30],[12,13,15,17,30,44,40,24,13,12]); yaw=mono([0,5,10,15,20,24,27,29,30],[-15,-12,-6,8,24,30,6,-13,-15]); roll=mono([0,6,12,18,24,28,30],[-9,-7,-6,-7,-5,-8,-9])
def solpos(l): a=TAU*np.asarray(l,float); return np.stack([RG*np.cos(a),RG*np.sin(a),Z0*np.cos(3*a)],-1)
_cum=None
N0=np.array([.50,.80,.34]); N0/=np.linalg.norm(N0)   # normal de la eclíptica en base (radial, avance, z)
def base(l):
    a=TAU*np.asarray(l,float); r=np.stack([np.cos(a),np.sin(a),0*a],-1); v=np.stack([-np.sin(a),np.cos(a),0*a],-1); z=np.stack([0*a,0*a,1+0*a],-1)
    n=r*N0[0]+v*N0[1]+z*N0[2]; e1=np.cross(n,z); e1/=np.linalg.norm(e1,axis=-1,keepdims=True); return n,e1,np.cross(n,e1)
def orb(p,l): n,a,b=base(l); th=TAU*(p[3]*np.asarray(l,float)+p[4]); return solpos(l)+(a*np.cos(th)[...,None]+b*np.sin(th)[...,None])*(p[1]*RS)
def camara(t,dy=0):
    t=t%D
    s=solpos(lap(t)); d=float(dist(t)); q=ss(np.log(3),np.log(30),np.log(d)); foc=s*(1-q)+np.array([0,0,0])*q
    e,y,r=np.radians([float(elev(t)),float(yaw(t)),float(roll(t))]); az=np.pi*(1-q*0)+y; a0=TAU*lap(t)*(1-ss(np.log(.4),np.log(6),np.log(d))); az+=a0 if lap(t)<.5 else a0-TAU*(1-ss(np.log(.4),np.log(6),np.log(d)))
    f_=np.array([np.cos(az)*np.cos(e),np.sin(az)*np.cos(e),-np.sin(e)]); R=np.cross(f_,[0,0,1]); R/=np.linalg.norm(R); U=np.cross(R,f_); R2=R*np.cos(r)+U*np.sin(r); U2=-R*np.sin(r)+U*np.cos(r)
    p=foc-f_*d; return F32(np.concatenate([p,R2,U2,f_,[W*1.22,W*(.5-.05*(1-q)-.17*float(np.exp(-((t-17)/.95)**2))),H*(.545-.02*q+dy)]])),s,d,q,p
TX=None
def init():
    global TX
    if TX is None: z=np.load('build/tex.npz'); TX={k:F32(z[k])*(.62 if k=='saturno' else .8 if k in('jupiter','venus') else .5 if k=='urano' else 1) for k in z}; TX['mercurio']=F32(TX['mercurio'].mean(-1,keepdims=True)*np.array([1.5,1.32,1.15])); L.mapa(6000000)
def proy(cam,P): d=np.asarray(P)-cam[:3]; z=d@cam[9:12]; return cam[13]+cam[12]*(d@cam[3:6])/z,cam[14]-cam[12]*(d@cam[6:9])/z,z
def lineal(t,dy=0):
    init(); cam,s,d,q,cp=camara(t,dy); l=float(lap(t)); o=np.zeros((H,W,3),np.float32); k=.5; w,h=int(W*k),int(H*k); v=np.zeros((h,w,3),np.float32)
    lejos=ss(np.log(1),np.log(25),np.log(d)); L.volumen(fp(v),w,h,f(k),fp(cam),f(.070+.36*ss(np.log(2.5),np.log(30),np.log(d))),f(1.0),110); v=cv2.GaussianBlur(v,(0,0),.8); o+=cv2.resize(v,(W,H),interpolation=cv2.INTER_CUBIC).clip(0)
    L.estrellas(fp(o),W,H,fp(cam),f(.16+4.6*lejos),f(2.6-1.6*lejos),f(.10+.0*d))
    rp=cam[12]*RS/d; esf=[(*s,RS)]; ps=[]
    for p in PL: P=orb(p,l); ps.append(P); esf.append((*P,p[2]*RS))
    # estela del Sol
    Lm=float(mono([0,9,13,18,21.5,24.5,27.5,30],[.10,.10,.12,.35,.93,.93,.12,.10])(t)); cor=1-ss(1.0,.12,rp/3)
    if rp>.6: L.sol(fp(o),W,H,fp(cam),f(s[0]),f(s[1]),f(s[2]),f(RS),f(t*TAU/ D*5.0 if 0 else t),f(1))
    # orden: planetas de atrás a delante; los que quedan tras el Sol los tapa él
    zs=[proy(cam,P)[2] for P in ps]; zS=proy(cam,s)[2]; det=o.copy() if any(z>zS for z in zs) and rp>3 else None; al=float(ss(.6,2.5,rp))
    def pin(i,buf):
        p=PL[i]; P=ps[i]; an=TX['anillo'] if p[0]=='saturno' else None; tx=TX[p[0]]; L.planeta(fp(buf),W,H,fp(cam),fp(F32(P)),f(p[2]*RS),fp(F32(p[6])),f(t/D*{'mercurio':1,'venus':-1,'tierra':5,'marte':4,'jupiter':6,'saturno':6}.get(p[0],3)),fp(tx),tx.shape[1],tx.shape[0],fp(F32(s)),fp(an) if an is not None else None,0 if an is None else len(an),f(1.24),f(2.30),fp(F32(ATM[p[0]])),f(al))
    if al>0:
        for i in sorted(range(8),key=lambda i:-zs[i]):
            x,y,z=proy(cam,ps[i]); 
            if z<.012: continue
            if z>zS and rp>3:
                sx,sy,_=proy(cam,s); r=np.hypot(x-sx,y-sy); pr=cam[12]*PL[i][2]*RS*2.4/z; 
                if r+pr<rp: continue
                if r-pr<rp:
                    a=o.copy(); pin(i,a); yy,xx=np.ogrid[:H,:W]; m=np.clip(np.hypot(xx+.5-sx,yy+.5-sy)-rp+.5,0,1)[...,None].astype(np.float32); o[:]=o*(1-m)+a*m; continue
            pin(i,o)
    E=F32(esf); 
    def est(u,fn,al,an,col,wm,luz):
        P=fn(l-u); an=an*(.38+.62*ss(0,.0032,u)); L.estela(fp(o),W,H,fp(cam),fp(F32(np.concatenate([P,al[:,None],an[:,None]],1))),len(u),fp(F32(col)),fp(E) if rp>2 else None,len(E) if rp>2 else 0,f(wm),f(luz))
    fin=float(1-ss(5,14,d)); 
    if fin>0:
        LL=.034
        for i,p in enumerate(PL):
            u=np.concatenate([[0],np.geomspace(1e-6,LL,2600 if d>1 else 2000)]) if 0 else np.linspace(0,1,5200)**1.7*LL; g=np.exp(-u/LL*2.6)*(1-u/LL); est(u,lambda x,p=p:orb(p,x),g*fin,p[2]*RS*.30,p[5],1.5,.85*(1-.45*ss(.4,3,d)))
    u=np.linspace(0,1,3000)**1.5*Lm; g=(1-u/Lm)**.8*(.35+.65*np.exp(-u/Lm*2.2)); est(u,solpos,g*(.75+.25*lejos),RS*(.36),(1.55,.80,.24),1.5+3.0*lejos,1.0+.75*lejos)
    # cabeza luminosa cuando el Sol ya es un punto
    m=float(ss(9,1.2,rp)); x,y,z=proy(cam,s)
    if m>0 and -200<x<W+200 and -200<y<H+200:
        yy,xx=np.ogrid[:H,:W]; r2=(xx+.5-x)**2+(yy+.5-y)**2; g=(np.exp(-r2/2/3.6**2)*7+np.exp(-r2/2/11**2)*.9+.55/(1+r2/120.)**1.15)[...,None]*m; o+=(g*np.array([1.0,.74,.36])).astype(np.float32)
    return o,dict(cam=cam,s=s,ps=ps,d=d,rp=rp,zs=zs,zS=zS)
def pelicula(o,t=0):
    b=np.zeros_like(o); s=np.minimum(o,9)
    for k,(z,w) in enumerate([(2,.060),(4,.050),(8,.045),(16,.045)]):
        a=cv2.resize(s,(W//z,H//z),interpolation=cv2.INTER_AREA); a=cv2.GaussianBlur(np.maximum(a-.25,0),(0,0),3.2); b+=cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR)*w
    x=(o+b)*.92; x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14); x=np.clip(x,0,1)**(1/2.2); r=np.random.default_rng(int(t*FPS)); x+=r.normal(size=(H,W,1)).astype(np.float32)*.0065
    return (np.clip(x,0,1)*255+.5).astype(np.uint8)
def cuadro(t): o,i=lineal(t%D); return pelicula(o,t),i
if __name__=='__main__':
    if sys.argv[1]=='render':
        a,b,p,r=map(int,sys.argv[2:6]); os.makedirs('build/'+os.environ.get('SAL','f'),exist_ok=True)
        O=[n for m in (8,4,2,1) for n in range(a,b) if n%m==0 and (m==8 or n%(2*m))]
        for n in O[r::p]:
            q=f"build/{os.environ.get('SAL','f')}/{n:04d}.png"
            if not os.path.exists(q): cv2.imwrite(q+'.tmp.png',cuadro(n/FPS)[0][...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1]); os.replace(q+'.tmp.png',q)
    else:
        import time
        for x in sys.argv[1:]: a=time.time(); im,i=cuadro(float(x)); cv2.imwrite(f'build/p_{float(x):05.1f}.jpg',im[...,::-1],[1,93]); print(x,round(time.time()-a,1),'s d',round(i['d'],3),'rp',round(i['rp'],1),flush=True)
