import numpy as np, cv2, os
T='/tmp/claude-0/s/961481182568/scratchpad/sol/tex/'; B='build/'; J='../'
def g(p,w=2048): return cv2.resize(cv2.imread(p),(w,w//2),interpolation=cv2.INTER_AREA)
r=np.random.default_rng(4)
def ruido(w,o,sx=1):
    h=w//2; s=np.zeros((h,w),np.float32); a=1
    for k in range(o):
        n=4*2**k; q=r.normal(size=(n//2+2,max(2,int(n*sx)))).astype(np.float32); q=np.concatenate([q,q[:,:1]],1); s+=a*cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC); a*=.55
    return s/s.std()
def col(x,C): xs=np.linspace(0,1,len(C)); return np.stack([np.interp(x,xs,[c[i] for c in C]) for i in (2,1,0)],-1)
n=ruido(2048,8); m=ruido(2048,8); la=np.abs(np.linspace(-1,1,1024))[:,None]
M=col(np.clip(.5+.17*n+.08*m,0,1),[(70,34,22),(120,58,34),(178,92,50),(206,128,78),(226,164,112)]); ice=np.clip((la+.03*m-.90)/.03,0,1)[...,None]; M=M*(1-ice)+np.array([240,238,236])*ice
v=ruido(2048,7,.18); yy,xx=np.mgrid[0:1024,0:2048].astype(np.float32); v=cv2.remap(v,xx,(yy+60*np.sin(xx/2048*2*np.pi*2)*np.cos((yy/1024-.5)*np.pi)+10*n).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
V=col(np.clip(.5+.16*v+.03*n,0,1),[(150,104,54),(200,152,88),(226,186,122),(244,220,168)])
W={'mercurio':g('../espacio-mercurio/build/mapa.jpg'),'venus':V,'tierra':g('build/tg/package/example/img/earth-blue-marble.jpg'),'marte':M,'jupiter':g(T+'8k_jupiter.jpg'),'saturno':g(T+'8k_saturn.jpg'),'urano':g(T+'2k_uranus.jpg'),'neptuno':g(T+'2k_neptune.jpg')}
Z={k:((np.asarray(v,np.float32)[...,::-1]/255)**2.2*255).round().clip(0,255).astype(np.uint8) if 0 else ((np.asarray(v,np.float32)[...,::-1]/255)**2.2).astype(np.float16) for k,v in W.items()}
a=cv2.imread(T+'2k_saturn_ring_alpha.png',-1).astype(np.float32)[60]/255; Z['anillo']=np.concatenate([(a[:,2::-1])**2.2,a[:,3:4]],1).astype(np.float32); np.savez(B+'tex.npz',**Z); print({k:Z[k].shape for k in Z})
