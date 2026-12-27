"""fotogramas para el scroll de la landing: python3 sec.py movil|ancho k n"""
import sys,os,time,json,numpy as np,cv2
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','espacio-jupiter'); sys.path.insert(0,P); import escena as E, tiempo
S=os.environ.get('SALIDA','.')
src=open(P+'/escena.py').read(); a="v=np.interp(t,[0,7.5,12,48,55,60],[1,1,.0,.0,1,1]);"; assert a in src
exec(compile(src.split("if __name__=='__main__'")[0].replace(a,"v=0.;"),P+'/escena.py','exec'),E.__dict__)
E.FPS=240; E.TM=lambda T:float(T); E.FLASH=[(float(tiempo.TM(q)),p) for q,p in tiempo.FLASH]; E.LEJOS=[(float(tiempo.TM(q)),x,y) for q,x,y in tiempo.LEJOS]
TA=np.concatenate([np.linspace(0,9.5,46,endpoint=False),np.linspace(9.5,12,14,endpoint=False),np.linspace(12,25.4,60)]); TB=np.linspace(37.6,50.4,48)
if __name__=='__main__':
    m,k,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); h,w=(1200,600) if m=='movil' else (760,1344)
    r=E.R(h,1); r.w=w; o=f'{S}/sq/{m}'; os.makedirs(o,exist_ok=True)
    L=[('a',i,t) for i,t in enumerate(TA)]+[('b',i,t) for i,t in enumerate(TB)]
    if len(sys.argv)>4: L=L[::int(sys.argv[4])]
    for q in L[k::n]:
        f=f'{o}/{q[0]}{q[1]:03d}.png'
        if os.path.exists(f): continue
        t0=time.time(); im=r.frame(int(round(q[2]*240))); cv2.imwrite(f,im[:,:,::-1]); print(f[-8:],round(q[2],2),round(time.time()-t0,1),flush=True)
    if k==0: json.dump([[round(E.alt(t),2) for t in TA],[round(E.alt(t),1) for t in TB]],open(S+'/sq/alt.json','w'))
