"""Caída a Júpiter: cámara y tramos. python3 escena.py --out DIR (--frames a,b | --range a b) [--h 1280] [--threads 4]"""
import numpy as np, ctypes as ct, os, sys, math, argparse, cv2
from concurrent.futures import ThreadPoolExecutor
from tiempo import FPS,END,TM,RESP,FLASH,LEJOS
HERE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','espacio-venus','j')   # motor y texturas del original
# tramos (s): espacio 0-9.6 · nubes 9.6-37 · fluido 37-44.4 · metal 44.4-51.2 · núcleo 51.2-60
CUTS=[9.6,37.0,44.4,51.2]
ALT=[(9.6,96),(11.2,48),(13,27),(15.5,17),(18,4),(20,-12),(23,-34),(25.5,-50),(28.5,-72),(31,-98),(33.6,-126),(37,-146)]
from scipy.interpolate import PchipInterpolator as Pch
_alt=Pch(*zip(*ALT))
def alt(t):
    """altitud real en km (negativo = profundidad)"""
    if t<CUTS[0]:
        k=t/CUTS[0]; return 71492*(math.exp(np.interp(k,[0,.55,1],[math.log(4.35),math.log(.75),math.log(.03)]))) if k<1 else 96
    if t<=CUTS[1]: return float(_alt(t))
    return -float(np.exp(Pch([37,39,44.4,48,51.2,57.5,60],np.log([146,900,20000,30000,42000,69000,69911]))(t)))
PIT=Pch([9.6,12,14.5,17,20,22.5,25.5,28.5,31,33.5,37],[-.95,-.40,-.22,-.78,-.62,-.18,-.62,-.30,-.12,.02,-.70])
SZ,SX,SY=[Pch([0,.28,.62,1],v) for v in ([32,14.5,12.5,8],[5.5,1.7,1.35,-1.0],[-15,-1.5,-.45,9])]
def noise_tex():
    f=HERE+'/build/tex.npz'
    if os.path.exists(f): z=np.load(f); return z['A'],z['B']
    from scipy.spatial import cKDTree
    from scipy.stats import rankdata
    N=128; r=np.random.default_rng(5); g=np.stack(np.meshgrid(*[np.arange(N)]*3,indexing='ij'),-1).reshape(-1,3).astype(np.float32)
    def wor(n): return cKDTree(r.uniform(0,N,(n,3)),boxsize=N).query(g,workers=2)[0].reshape(N,N,N)*(n**(1/3))/N
    def spec(b,lo):
        k=np.fft.fftfreq(N)*N; kk=np.sqrt(sum(q**2 for q in np.meshgrid(k,k,k,indexing='ij'))); kk[0,0,0]=1; a=kk**(-b/2-1)*(kk>=lo)*np.exp(-(kk/52)**4); a[0,0,0]=0
        return np.real(np.fft.ifftn(np.fft.fftn(r.normal(size=(N,)*3))*a))
    nz=lambda x:(x-x.mean())/x.std()
    un=lambda x:(rankdata(x.ravel(),method='ordinal')/x.size).reshape(x.shape).astype(np.float32)
    A=un(nz(spec(2.0,3))*.9-nz(wor(90))*.75-nz(wor(700))*.42-nz(wor(4200))*.2); B=un(-nz(wor(1500))-.6*nz(wor(9000))-.3*nz(wor(40000))+.4*nz(spec(1.4,8)))
    np.savez(f,A=A,B=B); return A,B
class Cam(ct.Structure): _fields_=[(n,ct.c_float*3) for n in 'pruf']+[('t',ct.c_float)]
def cam(pos,look,up=(0,1,0),fov=62,roll=0,sh=(0,0)):
    f=np.array(look,float); f/=np.linalg.norm(f); r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f)
    f=f+r*sh[0]+u*sh[1]; f/=np.linalg.norm(f); r=np.cross(f,u); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=math.cos(roll),math.sin(roll); r,u=r*c+u*s,u*c-r*s
    return Cam((ct.c_float*3)(*pos),(ct.c_float*3)(*r),(ct.c_float*3)(*u),(ct.c_float*3)(*f),math.tan(math.radians(fov)/2)),f,r,u
def wob(t,s): return math.sin(t*2.3+s)*.5+math.sin(t*5.1+s*2.7)*.3+math.sin(t*11.7+s*5)*.2
def sm(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
# respiración: (inicio, inspira, espira). La usan imagen (vaho) y sonido
def vaho(t):
    v=0
    for a,i,o in RESP:
        q=t-a-i
        if q>0: v=max(v,min(1,q/(o*.6))*math.exp(-max(0,q-o*.6)/.9))
    return v
def flash(t): 
    o=[]
    for a,p in FLASH:
        q=t-a
        if 0<=q<.75: o.append((p,(math.exp(-q/.06)+.75*(q>.13)*math.exp(-(q-.13)/.09)+.4*(q>.33)*math.exp(-max(0,q-.33)/.12))*190))
    return o[:3]
U0,V0,RU,RV=.3642,.6070,.0262,.0318   # Mancha Roja en el mapa: centro y radios (fracción de u y v)
def cam0(t,T=0):
    q=t/CUTS[0]; hgt=71.492*math.exp(np.interp(q,[0,.55,1],[math.log(4.35),math.log(.75),math.log(.03)])); d=71.492+hgt; az=-.10+.30*q
    la=-.36*sm(.05,.75,q); pos=np.array([d*math.sin(az)*math.cos(la),d*math.sin(la)*.95,-d*math.cos(az)*math.cos(la)]); f=-pos; f/=np.linalg.norm(f)
    tan=np.cross(f,(0,1,0)); tan/=np.linalg.norm(tan); upv=np.cross(tan,f); k2=sm(.62,1,q); f=f*(1-.55*k2)+upv*k2*.75
    return cam(pos,f,fov=np.interp(q,[0,1],[38,70]),roll=.30*(1-q)-.05,sh=(wob(T,1)*.0015*(1+8*sm(.8,1,q)),wob(T,4)*.0015*(1+8*sm(.8,1,q))))+(pos,)
def mancha(T,x=0.,y=0.):
    """punto de la Mancha Roja (x,y en radios) -> pantalla, en fracciones de ancho y alto"""
    t=float(TM(T)); c,f,r,u,pos=cam0(t,T); lon=((U0+x*RU)-.5)*2*math.pi-(ROT+.012*t); lat=(.5-(V0+y*RV))*math.pi; f,r,u=[np.array(list(k)) for k in (c.f,c.r,c.u)]
    P=71.492*np.array([math.sin(lon)*math.cos(lat),math.sin(lat)*.935,-math.cos(lon)*math.cos(lat)])-pos; z=P@f; return .5+(P@r)/z/c.t/2*16/9,.5-(P@u)/z/c.t/2
class R:
    def __init__(s,h=1280,threads=4):
        s.h=h; s.w=int(h*float(os.environ.get('ASPECTO','0.5625')))//2*2; s.L=ct.CDLL(HERE+'/build/motor.so'); s.A,s.B=noise_tex(); m=cv2.imread(HERE+'/build/jupiter.jpg')[:,:,::-1]; s.n=threads; s.pool=ThreadPoolExecutor(threads)
        m=m[:, :].astype(np.float32)/255; m=np.clip(m+(m-cv2.GaussianBlur(m,(0,0),2.5))*.9,0,1); s.M=np.ascontiguousarray((m**2.5*.80*np.array([1.08,.98,.86],np.float32)))
    def run(s,fn,ch,*a):
        out=np.zeros((s.h,s.w,ch),np.float32); fp=lambda x:x.ctypes.data_as(ct.c_void_p)
        c=[ct.byref(x) if isinstance(x,Cam) else fp(x) if isinstance(x,np.ndarray) else ct.c_float(x) if isinstance(x,float) else ct.c_int(x) if not isinstance(x,ct._SimpleCData) else x for x in a]
        st=16; f=getattr(s.L,fn); f.restype=None; list(s.pool.map(lambda y:f(s.w,s.h,y,min(s.h,y+st),*c,fp(out)),range(0,s.h,st))); return out
    def seg(s,t,k):
        fr=s.fr
        if k==0:
            q=t/CUTS[0]; c=cam0(t,s.T)[0]; s.giro(s.T)
            return s.run('planeta',3,c,s.M,s.M.shape[1],s.M.shape[0],s.A,s.B,float(ROT+.012*t),float(sm(.35,.95,q)),float(t)),c
        if k==1:
            y=float(_alt(min(t,37.6))) if t<=37 else -146-(t-37)*6; x=t-9.6; rough=sm(10,12,t)*(1-sm(12,14,t))*3+.7+sm(20,30,t)*1.3
            pitch=float(PIT(t)); yaw=.10+.045*x+.12*math.sin(x*.35)
            f=np.array([math.sin(yaw)*math.cos(pitch),math.sin(pitch),math.cos(yaw)*math.cos(pitch)]); pos=np.array([x*1.15,y,x*3.3])
            c,F,Rr,U=cam(pos,f,fov=72,roll=.10*math.sin(x*.55) if x<3.6 else .10*math.sin(x*.55)+.45*sm(9,11,x)*(1-sm(12,14.5,x))-.5*sm(16,18,x)*(1-sm(19,21,x)),sh=(wob(s.T,1)*.006*rough,wob(s.T,3)*.006*rough)); L=np.zeros(12,np.float32)
            for i,(p,I) in enumerate(flash(s.T)): L[i*4:i*4+4]=[*(pos+Rr*p[0]+np.array([0,p[1],0])+F*p[2]),I]
            im=s.run('nubes',3,c,s.A,s.B,float(t*.22),fr,float(pos[0]+f[0]*3),float(pos[2]+f[2]*3),float(np.interp(t,[11,14,20,30],[3,5.5,4.5,4.2])),L)
            if 30.6<t<37.2:   # sonda Galileo: en metros, relativa a la cámara
                q=(t-30.6)/6.4; z,xx,yy=float(SZ(q)),float(SX(q)),float(SY(q))
                sw=.10*math.sin(t*1.5); rot=t*.35; pp=F*z+Rr*xx+U*yy; a=np.array([[math.cos(rot),0,math.sin(rot)],[0,1,0],[-math.sin(rot),0,math.cos(rot)]])@np.array([[math.cos(sw),-math.sin(sw),0],[math.sin(sw),math.cos(sw),0],[0,0,1]])
                c2=Cam((ct.c_float*3)(0,0,0),c.r,c.u,c.f,c.t); pr=s.run('probe',4,c2,pp.astype(np.float32),a.astype(np.float32).ravel().copy(),s.A,s.B); al=pr[...,3:]; hz=math.exp(-z*.030); amb=cv2.GaussianBlur(im,(0,0),s.h/14)
                lit=pr[...,:3]*np.array([1.0,.66,.36])*np.interp(t,[30,37],[.62,.42]); im=im*(1-al)+(lit*hz+amb*al*(1-hz)); 
            return im,c
        x=t-37
        if k==2:
            y=-3.4*x-.10*x*x; f=np.array([.30*math.sin(x*.45),-1,.42*math.cos(x*.37)]); c,*_=cam([.4*math.sin(x*.7),y,.4*math.cos(x*.6)],f,up=(0,0,1),fov=80,roll=.10*x,sh=(wob(s.T,2)*.006,wob(s.T,5)*.006))
            return s.run('fluido',3,c,s.A,s.B,float(x*.7),float(sm(37,44.4,t)),0.0,fr),c
        if k==3:
            y=-3.0*(t-44); f=np.array([.42*math.sin(t*.5),-1,.34*math.cos(t*.43)]); c,*_=cam([.35*math.sin(t*.6),y,.35*math.cos(t*.7)],f,up=(0,0,1),fov=84,roll=.09*(t-44)+.7,sh=(wob(s.T,2)*.005,wob(s.T,5)*.005))
            return s.run('metal',3,c,s.A,float((t-44)*.55),float(sm(44.4,51.2,t))),c
        y=-2.6*(t-51)+.13*(t-51)**2; f=np.array([.16*math.sin(t*.4),-1,.16*math.cos(t*.33)]); c,*_=cam([.3*math.sin(t*.5),y,.3*math.cos(t*.4)],f,up=(0,0,1),fov=80,roll=.05*(t-51),sh=(wob(s.T,2)*.003,wob(s.T,5)*.003))
        return s.run('fluido',3,c,s.A,s.B,float((t-51)*.5+9),float(sm(51.2,59,t)),1.0,fr),c
    def giro(s,T):   # la tormenta gira despacio sobre sí misma
        H,W=s.M.shape[:2]; x0,x1,y0,y1=int((U0-RU*1.7)*W),int((U0+RU*1.7)*W),int((V0-RV*1.7)*H),int((V0+RV*1.7)*H)
        if not hasattr(s,'M0'): s.M0=s.M[y0:y1,x0:x1].copy()
        yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32); X=(xx/W-U0)/RU; Y=(yy/H-V0)/RV; r=np.hypot(X,Y); a=(T-7)*.075*np.exp(-(r/.8)**4); c_,s_=np.cos(a),np.sin(a); X2,Y2=X*c_+Y*s_,-X*s_+Y*c_
        s.M[y0:y1,x0:x1]=cv2.remap(s.M0,((X2*RU+U0)*W-x0).astype(np.float32),((Y2*RV+V0)*H-y0).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0)
    def frame(s,fr):
        s.T=fr/FPS; s.fr=fr; t=float(TM(s.T)); k=sum(t>=c for c in CUTS); X=[.0,.8,.7,.7]  # fundidos
        im,c=s.seg(t,k)
        for i,cut in enumerate(CUTS):
            if i and cut-X[i]/2<=t<cut+X[i]/2:
                o=s.seg(t,i if k==i+1 else i+1)[0]; a=sm(cut-X[i]/2,cut+X[i]/2,t); b=im if k==i+1 else o; p=o if k==i+1 else im; im=p*(1-a)+b*a
        return s.grade(s.fx(im,c,t),t,fr)
    def fx(s,im,c,t):
        h,w=im.shape[:2]; ov=np.zeros((h,w,3),np.float32); pl=sm(8.3,9.7,t)*(1-sm(10.3,12.2,t))
        r=np.random.default_rng(11); f,rr,u=[np.array(list(x)) for x in (c.f,c.r,c.u)]
        def parts(n,box,vel,col,th,seed,shut=.022):
            q=np.random.default_rng(seed); p=q.uniform(-box,box,(n,3)); br=q.random(n)**2
            P0=(p+vel*s.T*.8+box)%(2*box)-box; P1=P0-vel*shut; pr=[]
            for P in (P0,P1): z=P@f; pr.append((np.stack([w/2+(P@rr)/np.maximum(z,.05)/c.t*h/2,h/2-(P@u)/np.maximum(z,.05)/c.t*h/2],-1),z))
            for i in range(n):
                z=pr[0][1][i]
                if z<.35 or pr[1][1][i]<.35 or z>box: continue
                a,b=pr[0][0][i],pr[1][0][i]
                if max(abs(a[0]-w/2),abs(b[0]-w/2))>w*2 or max(abs(a[1]),abs(b[1]))>h*3: continue
                if math.hypot(a[0]-b[0],a[1]-b[1])>h*.055: continue
                g=(1-z/box)*(.25+br[i])*min(1,(z-.35)/.6); cv2.line(ov,tuple(int(v*16) for v in a),tuple(int(v*16) for v in b),tuple(float(v*g) for v in col),max(1,int(th*h/1280*2.2/z)),cv2.LINE_AA,4)
        kf=sm(4.7,5.6,s.T)*(1-sm(12.6,13.6,s.T))
        if kf>0:   # parada en la tormenta: se apaga lo demás y se ven sus relámpagos a lo lejos
            C=np.array(mancha(s.T))*(w,h); ex,ey=(np.array(mancha(s.T,1,0))*(w,h)-C),(np.array(mancha(s.T,0,1))*(w,h)-C); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); inv=np.linalg.inv(np.stack([ex,ey],1)); dx,dy=xx-C[0],yy-C[1]; X=inv[0,0]*dx+inv[0,1]*dy; Y=inv[1,0]*dx+inv[1,1]*dy; rr2=np.hypot(X,Y)
            den=1/(1+np.exp((rr2-1.12)/.05)); im=im*(1-kf*(.66-.48*den))[...,None]
            for i,(a,lx,ly) in enumerate(LEJOS):
                d=s.T-a
                if 0<=d<.55:
                    I=math.exp(-d/.09)+.8*(d>.14)*math.exp(-(d-.14)/.07)+.5*(d>.30)*math.exp(-(d-.30)/.08); g=np.exp(-((X-lx)**2+(Y-ly)**2)/.040)+.28*np.exp(-((X-lx)**2+(Y-ly)**2)/.30); tx=im.mean(2)/(cv2.GaussianBlur(im.mean(2),(0,0),h/90)+.01)
                    ov+=(I*kf*1.15*g*np.clip(tx,.4,1.8)**1.5)[...,None]*np.array([.42,.66,1.0],np.float32); q=np.random.default_rng(300+i); lay=np.zeros((h,w,3),np.float32); P=C+ex*lx+ey*ly; R0=np.linalg.norm(ex)
                    for b in range(3):
                        p=P.copy(); an=q.uniform(0,6.28); pts=[p.copy()]
                        for _ in range(11 if b==0 else 6): an+=q.normal(0,.55); p=p+np.array([math.cos(an),math.sin(an)*.7])*R0*.045; pts.append(p.copy())
                        cv2.polylines(lay,[np.int32(np.array(pts)*16)],False,(1,1,1),max(1,int(h/900+.5)) if b==0 else 1,cv2.LINE_AA,4)
                    ov+=(lay*6+cv2.GaussianBlur(lay,(0,0),h*.004)*4)*np.array([.75,.86,1.0],np.float32)*I*kf
        if 11<t<37.3:
            ice=sm(11.5,13,t)*(1-sm(20,22,t)); parts(300,7.,np.array([.8,13.,-2.4]),(.55*ice,.53*ice,.50*ice),2.2,21)
            rain=sm(21.5,24,t)*(1-sm(30.5,33,t)); parts(620,7.,np.array([1.6,19.,-2]),(.34*rain,.36*rain,.40*rain),2.4,22)
            dust=sm(31,33,t); parts(260,6.,np.array([.5,6.,-1.]),(.34*dust,.20*dust,.10*dust),2.4,23)
        if t>37.2:
            e=sm(37.2,38.5,t); m=sm(44,45,t)*(1-sm(50.8,51.6,t)); parts(300,6.,np.array([.3,8.,.4]),tuple(np.array([1.3,.62,.20])*e*(1-.6*m)),2.,24,.03)
        if pl>.003:  # plasma de entrada
            if not hasattr(s,'pol'):
                yy,xx=np.mgrid[0:h,0:w].astype(np.float32); dx,dy=(xx-w/2)/h,(yy-h*.60)/h; s.pol=(np.arctan2(dy,dx),np.hypot(dx,dy))
            an,rd=s.pol; X_=((an/6.28318+.5)*128*5)%128; Y=(np.log(rd+.05)*17-t*62)%128
            n=cv2.remap(np.pad(s.A[40],((0,1),(0,1)),'wrap'),X_.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR); n2=cv2.remap(np.pad(s.A[90],((0,1),(0,1)),'wrap'),((X_*2.0+t*9)%128).astype(np.float32),((Y*1.7)%128).astype(np.float32),cv2.INTER_LINEAR)
            v=np.clip((n*.6+n2*.4-.38)*2.6,0,1)**1.6*np.clip(rd*2.3-.05,0,1.5)+np.clip(rd-.18,0,1)*.28; v=cv2.GaussianBlur(v,(0,0),h/640); ov+=pl*v[...,None]*np.array([2.4,1.05,.42],np.float32); im=im*(1-pl*np.array([.35,.50,.70],np.float32))   # fuego de entrada (naranja)
        # rayos con ramas
        for i,(a,p) in enumerate(FLASH):
            d=s.T-a
            if 0<=d<.30:
                I=math.exp(-d/.07)+.6*(d>.12)*math.exp(-(d-.12)/.07); q=np.random.default_rng(90+i); lay=np.zeros((h,w,3),np.float32)
                def bolt(x,y,ang,ln,th):
                    pts=[(x,y)]
                    for j in range(int(ln)):
                        ang+=q.normal(0,.34); ang=ang*.90+1.57*.10; x+=math.cos(ang)*h*.017; y+=math.sin(ang)*h*.017; pts.append((x,y))
                        if th>1 and q.random()<.16: bolt(x,y,ang+q.choice([-1,1])*q.uniform(.4,.9),ln*.35,th*.45)
                    cv2.polylines(lay,[np.int32(np.array(pts)*16)],False,(1,1,1),max(1,int(th*h/1280+.5)),cv2.LINE_AA,4)
                bolt(w*(.5+p[0]*.022),h*.22,1.5,30,3.2)
                ov+=(lay*5+cv2.GaussianBlur(lay,(0,0),h*.006)*5+cv2.GaussianBlur(lay,(0,0),h*.03)*6)*np.array([.68,.80,1.0],np.float32)*I
        return im+cv2.GaussianBlur(ov,(0,0),h/1700)
    def grade(s,im,t,fr):
        h,w=im.shape[:2]; ex=np.interp(t,[0,9,10,13,20,25,30,36,38,44,45,51,52,56.5,60],[1.0,1.0,.95,.92,1.05,1.25,1.45,1.75,1.0,1.0,.95,.95,.85,1.0,1.1]); im=np.maximum(im,0)*ex
        s4=cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA); b=np.maximum(s4-.75,0); b=np.minimum(b,4); bl=sum(cv2.GaussianBlur(b,(0,0),h/4*q)*g for q,g in ((.006,.35),(.025,.22),(.08,.14))); im=im+cv2.resize(bl,(w,h),interpolation=cv2.INTER_CUBIC)
        a,b_,c,d,e=2.51,.03,2.43,.59,.14; x=im*.78; x=np.clip(x*(a*x+b_)/(x*(c*x+d)+e),0,1)**(1/2.2)
        if not hasattr(s,'vg'): yy,xx=np.mgrid[0:h,0:w]; s.vg=(1-.30*np.clip(np.hypot((xx-w/2)/w*1.1,(yy-h/2)/h)*1.45-.35,0,1)**1.5)[...,None].astype(np.float32)
        if not hasattr(s,'vis'):
            X=(xx-w/2)/(w/2); Y=(yy-h*.5)/(h/2); e=np.sqrt((np.abs(X)/1.10)**3.4+(np.abs(Y)/1.045)**3.4+1e-6); s.vis=1-np.clip((e-.90)/.12,0,1)**1.3
            s.edge=np.exp(-((e-.905)/.012)**2)*np.clip(.4-Y*.5-X*.5,0,1); s.fogm=np.clip((Y-.42)*1.7,0,1)**1.4*(.75+.5*cv2.GaussianBlur(cv2.resize(s.A[20],(w,h),interpolation=cv2.INTER_CUBIC),(0,0),h/30))
        v=np.interp(t,[0,7.5,12,48,55,60],[1,1,.0,.0,1,1]); x=x*s.vg; x=x*(1-v*(1-s.vis))[...,None]+v*(s.edge*.10)[...,None]*np.array([.8,.9,1.],np.float32)
        fog=vaho(s.T)*v; x=x*(1-(s.fogm*fog*.30)[...,None])+(s.fogm*fog*.30)[...,None]*np.array([.60,.62,.66],np.float32)
        return (np.clip(x,0,1)*255+.5).astype(np.uint8)
ROT=-1.03
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--out',required=True); p.add_argument('--frames'); p.add_argument('--range',nargs=2,type=int); p.add_argument('--h',type=int,default=1280); p.add_argument('--threads',type=int,default=4); a=p.parse_args()
    import time; os.makedirs(a.out,exist_ok=True); r=R(a.h,a.threads)
    for f in ([int(x) for x in a.frames.split(',')] if a.frames else range(*a.range)):
        o=f'{a.out}/f{f:04d}.jpg'
        if a.range and os.path.exists(o): continue
        q=time.time(); im=r.frame(f); cv2.imwrite(o+'.tmp.jpg',im[:,:,::-1],[1,96]); os.replace(o+'.tmp.jpg',o); print(f,round(time.time()-q,2),flush=True)
