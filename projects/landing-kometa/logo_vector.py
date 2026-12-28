import cv2,numpy as np,potrace
INV=True
U=__import__('sys').argv[1]+'/'  # carpeta con la hoja de marca
g=cv2.imread(U+'c5b07ee2-image.jpg',0)[418:622,180:398]; g=cv2.resize(g,None,fx=10,fy=10,interpolation=cv2.INTER_CUBIC); g=cv2.GaussianBlur(g,(0,0),8); m=g>128
n,l,s,_=cv2.connectedComponentsWithStats(m.astype(np.uint8)); print(sorted(s[1:,4])[::-1][:8]); 
for i in range(1,n):
    if s[i,4]<900 or (s[i,0]+s[i,2]<620 and s[i,1]+s[i,3]<260): m[l==i]=0
ys,xs=np.where(m); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max(); m=np.pad(m[y0:y1+1,x0:x1+1],20); H,W=m.shape; k=1000/H
P=potrace.Bitmap(~m if INV else m).trace(turdsize=300,alphamax=1.15,opttolerance=1.2); f=lambda p:f'{p.x*k:.0f} {p.y*k:.0f}'; d=''
for c in P:
    d+='M'+f(c.start_point)
    for q in c.segments: d+=('L'+f(q.c)+'L'+f(q.end_point)) if q.is_corner else ('C'+f(q.c1)+' '+f(q.c2)+' '+f(q.end_point))
    d+='z'
w=round(W*k); print(w,len(d)); G='<linearGradient id="k" x1="0" y1="1" x2="1" y2="0"><stop stop-color="#ff9d2e"/><stop offset=".5" stop-color="#ffc24a"/><stop offset="1" stop-color="#fff0c2"/></linearGradient>'
open('kometa.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 1000"><defs>{G}</defs><path fill="url(#k)" fill-rule="evenodd" d="{d}"/></svg>')
o=(1300-w)/2; open('icono.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1300 1300"><defs>{G}</defs><rect width="1300" height="1300" rx="290" fill="#0c0b0a"/><path transform="translate({o:.0f} 150)" fill="url(#k)" fill-rule="evenodd" d="{d}"/></svg>')
