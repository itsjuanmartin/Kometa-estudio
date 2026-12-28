"""Monta la página: tpl.html + fotogramas de web.py.  B=carpeta build de espacio-sol, G=worktree de gh-pages"""
import glob,os
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
S=os.environ.get('SC','/tmp/claude-0/s/961481182568/scratchpad'); G=S+'/gh'; B='/home/user/Kometa-estudio/projects/espacio-sol/build'
def c(a):
    m,f=a; n=os.path.basename(f)[:-4]+'.webp'; z=[]
    for d,q,e in (('',74,1),('s/',50,2/3)):
        p=f'{G}/f/{m}/{d}{n}'
        if not os.path.exists(p) or os.path.getmtime(p)<os.path.getmtime(f):
            os.makedirs(os.path.dirname(p),exist_ok=True); im=Image.open(f).convert('RGB'); im=im if e==1 else im.resize((round(im.width*e),round(im.height*e)),Image.LANCZOS); im.save(p,quality=q,method=4,use_sharp_yuv=True)
        z.append(os.path.getsize(p))
    return z
if __name__=='__main__':
    open(G+'/index.html','w').write(open(S+'/tpl.html').read().replace('__ALT__','[168,40]'))
    for m in('movil','ancho'):
        F=sorted(x for x in glob.glob(f'{B}/w_{m}/*.png') if '.t.' not in x)
        with ProcessPoolExecutor(2) as p: z=list(p.map(c,[(m,f) for f in F]))
        print(m,len(F),[sum(k)//1024 for k in zip(*z)],'KB max',[max(k)//1024 for k in zip(*z)])
