"""Sol y galaxia para la página de venta.  MODO=movil|ancho python3 web.py ver i… | render paso resto
a000-a167: de cerca al disco entero (paradas para leer en 48, 88, 128 y 167); b00-b39: una vuelta, detrás del precio."""
import os,sys,numpy as np,cv2; from scipy.interpolate import PchipInterpolator as PC
import escena as E
M=os.environ.get('MODO','movil'); E.W,E.H=(1080,2160) if M=='movil' else (1920,1080); W,H=E.W,E.H; _c=E.camara
KT=PC([0,48,88,128,167],[0.,2.3,8.6,13.6,19.6]); TB=np.linspace(19.6,24.2,40)
def cam(t,dy=0):
    v,s,d,q,p=_c(t); g=E.ss(np.log(1.2),np.log(26),np.log(d))
    if M=='movil': v[12]=W*(1.30-.10*g); v[13]=W*(.52-.02*g); v[14]=H*(.285+.03*g)
    else: v[12]=1330-60*g; v[13]=W*(.70-.03*g); v[14]=H*(.50)
    return v,s,d,q,p
E.camara=cam
T=[('a%03d'%i,float(KT(i))) for i in range(168)]+[('b%03d'%i,float(t)) for i,t in enumerate(TB)]
if __name__=='__main__':
    o=f'build/w_{M}'; os.makedirs(o,exist_ok=True)
    if sys.argv[1]=='ver':
        for i in sys.argv[2:]: n,t=T[int(i)]; im,k=E.cuadro(t); cv2.imwrite(f'build/v_{M}_{n}.jpg',im[...,::-1],[1,92]); print(n,round(t,2),round(k['rp'],1),flush=True)
    else:
        p,r=int(sys.argv[2]),int(sys.argv[3]); O=[n for m in(8,4,2,1) for n in range(len(T)) if n%m==0 and(m==8 or n%(2*m))]
        for n in O[r::p]:
            f=f'{o}/{T[n][0]}.png'
            if not os.path.exists(f): cv2.imwrite(f+'.t.png',E.cuadro(T[n][1])[0][...,::-1],[16,1]); os.replace(f+'.t.png',f)
