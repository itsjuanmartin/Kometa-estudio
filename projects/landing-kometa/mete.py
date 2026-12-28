import json,glob,os,cv2
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
S=os.environ['TRABAJO'].rstrip('/'); G=os.environ['SITIO']
A=json.load(open(S+'/sq2/alt.json')); open(G+'/index.html','w').write(open(os.path.dirname(os.path.abspath(__file__))+'/plantilla.html').read().replace('__ALT__',json.dumps(A,separators=(',',':'))))
def c(f):
    o=f.replace(S+'/sq2/',G+'/f/').replace('.png','.webp'); o2=os.path.join(os.path.dirname(o),'s',os.path.basename(o)); z=[]
    for p,(q,e) in ((o,(88,1)),(o2,(66,.5))):
        if not os.path.exists(p) or os.path.getmtime(p)<os.path.getmtime(f):
            os.makedirs(os.path.dirname(p),exist_ok=True); im=Image.open(f); im=im if e==1 else im.resize((im.width//2,im.height//2),Image.LANCZOS); im.save(p,quality=q,method=4,use_sharp_yuv=True)
        z.append(os.path.getsize(p))
    return z
for m in('movil','ancho'):
    F=sorted(glob.glob(f'{S}/sq2/{m}/*.png'))
    with ThreadPoolExecutor(4) as p: z=list(p.map(c,F))
    if z: print(m,len(F),[sum(k)//1024 for k in zip(*z)],'KB', 'primero',[k//1024 for k in z[0]],'max',max(k[0] for k in z)//1024)
