"""Portada 1080x1920 (título dentro del recorte 3:4 del perfil)."""
import numpy as np,cv2; from PIL import Image,ImageDraw,ImageFilter; import montaje as M
a=M.fr(0).astype(np.float32)/255; a=np.clip(a**1.06*1.08,0,1); im=Image.fromarray((a*255).astype(np.uint8)).convert('RGBA')
def t(s,z,x,y,c,al='l'):
    f=M.F(M.A,z)
    while f.getlength(s)>940: z-=2; f=M.F(M.A,z)
    w=f.getlength(s); x=x if al=='l' else (1080-w)/2; m=Image.new('L',im.size,0); ImageDraw.Draw(m).text((x,y+6),s,font=f,fill=255,stroke_width=10); k=Image.new('RGBA',im.size,(0,0,0,0)); k.putalpha(m.filter(ImageFilter.GaussianBlur(16)).point(lambda v:int(v*.92))); im.alpha_composite(k); ImageDraw.Draw(im).text((x,y),s,font=f,fill=c); return z
t('¿HACIA DÓNDE',200,70,262,'white'); t('VA EL SOL?',300,70,428,M.G); t('y te lleva con él',108,380,1490,'white'); im.convert('RGB').save('out/portada_sol.jpg',quality=96)
