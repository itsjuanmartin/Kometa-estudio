import sys; sys.path.insert(0,'.')
import numpy as np,cv2,math
from PIL import Image,ImageDraw,ImageFilter
import escena as e, montaje as m
r=e.R(1920,4); f=int(13.0*24); 
import tiempo
_s=e.sm; e.sm=lambda a,b,x:0 if (a,b)==(4.7,5.6) else _s(a,b,x)
im=r.frame(f); im=Image.fromarray(im).convert('RGBA'); t=f/24; W,H=1080,1920
x=np.asarray(im.convert('RGB')).astype(np.float32); x=x+(x-cv2.GaussianBlur(x,(0,0),2.2))*.5; C=np.array(m.mancha(t,0,0))*(W,H); print(C)
yy,xx=np.mgrid[0:H,0:W]; ex=(np.array(m.mancha(t,1,0))*(W,H)-C); ey=(np.array(m.mancha(t,0,1))*(W,H)-C); inv=np.linalg.inv(np.stack([ex,ey],1)); X=inv[0,0]*(xx-C[0])+inv[0,1]*(yy-C[1]); Y=inv[1,0]*(xx-C[0])+inv[1,1]*(yy-C[1]); d=np.exp(-np.clip(np.hypot(X,Y)-1.05,0,9)*.9)
x=x*(.70+.42*d)[...,None]; g=x.mean(2,keepdims=True); x=g+(x-g)*1.32; x=np.clip(x*1.03,0,255); im=Image.fromarray(x.astype(np.uint8)).convert('RGBA')
P=[tuple(np.array(m.mancha(t,1.12*math.cos(a),1.12*math.sin(a)))*(W,H)) for a in np.linspace(0,6.29,120)]; m.linea(im,P,m.G,1,8)
tt=float(e.TM(t)); c,_,_,_,pos=e.cam0(tt,t); D=int(12.742/(2*c.t*(np.linalg.norm(pos)-71.492+2.2))*H); T=Image.open('build/tierra.png').convert('RGBA').resize((D,D),Image.LANCZOS)
z=Image.new('L',(W,H),0); ImageDraw.Draw(z).ellipse((C[0]-D/2-8,C[1]-D/2-8,C[0]+D/2+8,C[1]+D/2+8),fill=255); gl=Image.new('RGBA',(W,H),(110,190,255,0)); gl.putalpha(z.filter(ImageFilter.GaussianBlur(24))); im.alpha_composite(gl); im.alpha_composite(T,(int(C[0]-D/2),int(C[1]-D/2)))
def tit(im,L,y):
    for s,c,z in L:
        f=m.F(m.A,z)
        while f.getlength(s)>940: z-=2; f=m.F(m.A,z)
        l=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(l).text((W/2,y),s,font=f,fill=c+(255,),anchor='ma'); a=l.getchannel('A'); sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(a.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(16)).point(lambda v:min(255,int(v*1.1)))); im.alpha_composite(sh,(0,6)); im.alpha_composite(l); y+=int(z*1.02)
v=np.clip((760-yy)/420.,0,1)*150; vv=np.zeros((H,W,4),np.uint8); vv[...,3]=v; im.alpha_composite(Image.fromarray(vv,'RGBA'))
tit(im,[('SI CAES EN JÚPITER',m.B,130),('¿HAY SUELO?',m.G,216)],350)
im.convert('RGB').save('out/portada_jupiter.jpg',quality=95)
