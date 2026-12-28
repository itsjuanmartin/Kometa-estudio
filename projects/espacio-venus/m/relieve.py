"""Relieve con cráteres, repetible (4096²). Alturas en km para un cuadro de 160 km."""
import numpy as np
N=4096; L=160.; PX=L/N
def hace():
    r=np.random.default_rng(12); k=np.fft.fftfreq(N)*N; kk=np.hypot(k[:,None],k[None]); kk[0,0]=1
    def fbm(b,lo): 
        y=np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(N,N)))*kk**(-b/2-.5)*(kk>=lo))); return ((y-y.mean())/y.std()).astype(np.float32)
    h=fbm(2.6,2)*.035+fbm(1.8,24)*.006     # Venus: llanuras de lava casi planas
    def crater(cx,cz,R,edad):   # R en km
        n=int(min(N//2-2,np.ceil(R*3.0/PX)+2)); ix,iz=int(cx/PX),int(cz/PX); a=np.arange(-n,n+1); X=(a+ix-cx/PX)*PX; Z=(a+iz-cz/PX)*PX; d=np.hypot(X[None],Z[:,None])/R
        if R>2: d=d*(1+.045*np.sin(np.arctan2(Z[:,None],X[None])*r.integers(3,8)+r.uniform(0,6))+.03*np.sin(np.arctan2(Z[:,None],X[None])*r.integers(9,17)))
        dep=(.36*R if R<4 else 1.44*(R/4)**.32)*edad; rim=dep*.26
        plano=np.clip((R-3)/6,0,.72); u=np.clip((d-plano)/(1-plano+1e-6),0,1); bowl=-dep*(1-u**2.2 if R>3 else 1-u**2)*(d<1); 
        if R>5: bowl+=dep*.42*np.exp(-(d/.13)**2)-0*d; bowl+=dep*.06*np.sin(np.clip(d,.70,1)*60)*((d>.72)&(d<.98))
        out=np.clip((2.9-d)/1.1,0,1)*rim*np.where(d<1,np.clip((d-.72)/.28,0,1)**2,np.exp(-(d-1)*3.2)); i=np.ix_((iz+a)%N,(ix+a)%N); g=h[i]; w=np.clip(1.35-d,0,1)*.80*edad; med=float(g[np.abs(d-1)<.15].mean()) if (np.abs(d-1)<.15).any() else 0
        h[i]=g*(1-w)+med*w+bowl+out
    # tamaños: muchos pequeños, pocos grandes
    # Venus: la atmósfera quema los meteoritos pequeños -> solo cráteres grandes (> 1,5 km), pocos
    X0,Z0=41.3,118.6
    for i in range(26):
        while True:
            c=r.uniform(0,L,2)
            if np.hypot(*(c-[X0,Z0]))>25: break
        crater(*c,r.uniform(1.5,9),r.uniform(.6,1))
    crater(X0+1.0,Z0+7.4,4.4,.95)       # cráter delante: su borde se ve en el horizonte
    crater(X0-11.,Z0+17.,8.5,.9)        # otro grande a la izquierda
    crater(X0+9.5,Z0+6.0,2.6,1.)        # uno pequeño a la derecha
    pass
    h+=fbm(1.6,40)*.012
    return h.astype(np.float32)
if __name__=='__main__':
    import os; h=hace(); print(h.min(),h.max(),h.std()); np.save(os.path.dirname(os.path.abspath(__file__))+'/build/relieve.npy',h)
    import cv2; gx=np.roll(h,-1,1)-np.roll(h,1,1); 0 and cv2.imwrite('/dev/null',np.clip(128+gx/PX*110,0,255).astype(np.uint8))
