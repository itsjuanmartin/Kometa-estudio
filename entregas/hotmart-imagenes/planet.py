import numpy as np, sys
from PIL import Image, ImageFilter
m=np.asarray(Image.open('jup.jpg').convert('RGB')).astype(np.float32)/255; H,W,_=m.shape
N=2200; lon0=float(sys.argv[1]); out=sys.argv[2]
y,x=np.mgrid[0:N,0:N]; X=(x-N/2+.5)/(N*.47); Y=-(y-N/2+.5)/(N*.47)/.965; r=np.hypot(X,Y); Z=np.sqrt(np.clip(1-r*r,0,1))
a=np.radians(-14); xr=X*np.cos(a)-Y*np.sin(a); yr=X*np.sin(a)+Y*np.cos(a)
b=np.radians(-12); yy=yr*np.cos(b)+Z*np.sin(b); zz=-yr*np.sin(b)+Z*np.cos(b)
lat=np.arcsin(np.clip(yy,-1,1)); lon=np.arctan2(xr,zz)
u=((lon/(2*np.pi)+lon0)%1)*W; v=np.clip((.5-lat/np.pi)*H,0,H-2); u0=np.floor(u).astype(int); v0=np.floor(v).astype(int); fu=(u-u0)[...,None]; fv=(v-v0)[...,None]
c=(m[v0,u0%W]*(1-fu)+m[v0,(u0+1)%W]*fu)*(1-fv)+(m[v0+1,u0%W]*(1-fu)+m[v0+1,(u0+1)%W]*fu)*fv
c=c**2.0; g=c.mean(2,keepdims=True); c=np.clip(g+(c-g)*1.45,0,1)
L=np.array([-.62,.42,.66]); L/=np.linalg.norm(L); q=np.clip((X*L[0]+Y*L[1]+Z*L[2]+.12)/1.12,0,1); d=q*q*(3-2*q)*.6+q*.4; sh=d**1.25*(.45+.55*Z**.5)
c=c*sh[...,None]*1.75; c=c/(1+c*.35); c=np.clip(c*np.array([1.06,.97,.86]),0,1)**(1/2.0)
al=np.clip((1-r)*N*.47/1.5,0,1)
Image.fromarray((np.dstack([c,al])*255).astype(np.uint8),'RGBA').save(out)
