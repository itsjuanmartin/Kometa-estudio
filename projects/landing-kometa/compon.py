import cv2,numpy as np,sys,json
from concurrent.futures import ThreadPoolExecutor as P
cv2.setNumThreads(1); import os; S=os.environ['TRABAJO'].rstrip('/')+'/'
NA,NB=126,44
def nit(x,a=.45): return np.clip(x+(x-cv2.GaussianBlur(x,(0,0),1.3))*a,0,255)
def grade(x,k,g=1.0): # más contraste y color; k oscurece cuando el planeta llena la pantalla
    y=(x/255)**(1.18+.34*k); l=y.mean(-1,keepdims=True); return np.clip((l+(y-l)*(1.18+.22*k))*(1-.20*k)*g,0,1)*255
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def A(i):
    k=min(499,round(i/(NA-1)*499)); im=cv2.imread(f'{S}v14/{k+1:04d}.png').astype(np.float32); lleno=ss(40,150,k)*(1-ss(380,480,k))
    im=grade(im,lleno); cv2.imwrite(f'{S}sq2/ancho/a{i:03d}.png',nit(im,.25)[:, :].astype(np.uint8),[16,1])
    W,H=1260,2520; e=.97+.78*ss(5,98,k)-.56*ss(404,499,k); ap=1-ss(0,87,k); X=W*(.5+.13*ap); Y=H*(.5-.158*ap); M=np.float32([[e,0,X-1280*e],[0,e,Y-720*e]]); o=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LANCZOS4)
    if e<1.74: # el borde del video se funde con el negro
        a=Y-720*e; z=Y+720*e; f=np.clip((np.arange(H)-a)/60,0,1)*np.clip((z-np.arange(H))/60,0,1); o*=(f*f*(3-2*f))[:,None,None]
    cv2.imwrite(f'{S}sq2/movil/a{i:03d}.png',nit(o).astype(np.uint8),[16,1])
def B(i):
    k=round(i/(NB-1)*470); im=cv2.imread(f'{S}v22/{k+1:04d}.png').astype(np.float32); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); 
    im=grade(im,.1); cv2.imwrite(f'{S}sq2/ancho/b{i:03d}.png',im.astype(np.uint8),[16,1])
    W,H=1260,2520; e=1.75; n=C[k]; o=cv2.warpAffine(im,np.float32([[e,0,W/2-n*e],[0,e,0]]),(W,H),flags=cv2.INTER_LANCZOS4); cv2.imwrite(f'{S}sq2/movil/b{i:03d}.png',nit(o).astype(np.uint8),[16,1])
def cen(k):
    g=cv2.resize(cv2.imread(f'{S}v22/{k+1:04d}.png',0),(640,360)); m=(cv2.GaussianBlur(g,(0,0),3)>200); x=np.where(m)[1]; return (np.percentile(x,3)+np.percentile(x,97))/2*4
K=list(range(0,471,30))+[470]; C=np.interp(np.arange(480),K,[cen(k) for k in K]); C=cv2.GaussianBlur(C[None].astype(np.float32),(0,0),18)[0]; print(C[::60])
json.dump([NA,NB],open(S+'sq2/alt.json','w'))
q=[('A',i) for i in range(NA)]+[('B',i) for i in range(NB)]
if len(sys.argv)>1: q=[('A',int(x)) for x in sys.argv[1].split(',')]+[('B',5),('B',38)]
with P(4) as p: list(p.map(lambda z:(A if z[0]=='A' else B)(z[1]),q))
