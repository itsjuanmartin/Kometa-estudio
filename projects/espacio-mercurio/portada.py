# portada: astronauta en la frontera, planeta mitad fuego mitad hielo
import sys; sys.path.insert(0,'.')
import numpy as np,cv2,math
import escena as e, montaje as m
from PIL import Image,ImageDraw,ImageFilter
W,H=1080,1920; r=e.R(1920,2)
s=np.array([1,.06,-.12]); s/=np.linalg.norm(s); p=np.array([.0,.10,-1.]); p*=3.35*2440/np.linalg.norm(p); c=e.cam(p,-p,fov=60,roll=-.20,sh=(.0,.12))
M=r.mapa(); x=r.run('planeta',c,M,M.shape[1],M.shape[0],e.T_,r.A,s.astype(np.float32),2.1,float(e.RS))
R=2440; f=lambda n:e.proy(c,np.array(n,float)*R-p); x0,y0,_=f((0,0,0)); C=np.array([x0*W,y0*H]); d=np.linalg.norm(p)/R; rad=math.tan(math.asin(1/d))/c.t/2*H
n0=p/np.linalg.norm(p); e1=np.cross((0,1,0),n0); e1/=np.linalg.norm(e1); e2=np.cross(n0,e1); be=math.acos(1/d); L_=np.array([f(n0*math.cos(be)+(e1*math.cos(a)+e2*math.sin(a))*math.sin(be))[:2] for a in np.linspace(0,6.28,90)])*(W,H); C=(L_.max(0)+L_.min(0))/2; rad=float((L_.max(0)-L_.min(0)).mean()/2)+2
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X=(xx-C[0])/rad; Y=-(yy-C[1])/rad; rr=np.hypot(X,Y); ang=-.14; X=X-.165; Xr=X*math.cos(ang)-Y*math.sin(ang); dia=1/(1+np.exp((Xr+.0)/.03)); ins=np.clip((1-rr)*rad/2,0,1)
lum=x.mean(2); fuego=np.stack([lum*2.5+.09,lum*.98+.010,lum*.22],-1); az=np.stack([lum*2.6,lum*4.6+.012,lum*8+.05],-1); x=x*(1-ins[...,None])+ins[...,None]*(fuego*dia[...,None]+az*(1-dia)[...,None])
hal=np.exp(-np.clip(rr-1,0,9)*7)*(rr>.985)+.55*np.exp(-((rr-1)/.018)**2); x=x+hal[...,None]*(dia[...,None]*np.array([1.5,.50,.10])+(1-dia)[...,None]*np.array([.12,.55,1.4]))
x=np.maximum(x,0)*1.5; b=np.minimum(np.maximum(x-.8,0),3); x=x+cv2.GaussianBlur(b,(0,0),20)*.3; x=1-np.exp(-x*1.15); x=np.clip(x,0,1)**(1/2.2)*255; x=x+(x-cv2.GaussianBlur(x,(0,0),2))*.5
im=Image.fromarray(np.clip(x,0,255).astype(np.uint8)).convert('RGBA')
def tit(L,y):
    for t,cc,z in L:
        F=m.F(m.A,z)
        while F.getlength(t)>940: z-=2; F=m.F(m.A,z)
        l=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(l).text((W/2,y),t,font=F,fill=cc+(255,),anchor='ma'); a=l.getchannel('A'); sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(a.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(16)).point(lambda v:min(255,int(v*1.1)))); im.alpha_composite(sh,(0,6)); im.alpha_composite(sh,(0,0)); im.alpha_composite(l); y+=int(z*1.04)
v=np.clip((900-yy)/420.,0,1)*120; vv=np.zeros((H,W,4),np.uint8); vv[...,3]=v; im.alpha_composite(Image.fromarray(vv,'RGBA'))
tit([('SI CAES EN MERCURIO',m.B,118),('¿TE QUEMAS',(255,190,74),200),('O TE CONGELAS?',(126,208,255),176)],330)
def et(t,x_,y_,cc): l=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(l).text((x_,y_),t,font=m.F(m.CH,92),fill=cc+(255,),anchor='mm'); m.con_sombra(im,l,1,.9)
et('430 °C',C[0]-rad*.50,C[1]+rad*.28,(255,236,205)); et('−180 °C',C[0]+rad*.47,C[1]+rad*.28,(214,240,255))
im.convert('RGB').save('out/portada_mercurio.jpg',quality=95); print(C,rad)
