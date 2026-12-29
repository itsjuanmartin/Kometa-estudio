"""Diseño sonoro ASMR (100 % sintetizado). python3 sonido.py salida.wav"""
import numpy as np, sys, os
from scipy.signal import stft, istft, fftconvolve, butter, sosfilt
from scipy.io import wavfile
from tiempo import RESP,D,MARCAS,PASOS,SUELO,SALTO,PASO
SR=48000; D=int(D); N=SR*D; r=np.random.default_rng(8); T=np.arange(N)/SR
def shaped(fn,seed,wide=True):
    """ruido con envolvente tiempo-frecuencia fn(t,f)"""
    q=np.random.default_rng(seed); o=[]
    base=q.normal(size=N)
    for c in range(2):
        x=q.normal(size=N) if wide else base*.8+q.normal(size=N)*.35
        f,t,Z=stft(x,SR,nperseg=2048,noverlap=1536); M=fn(t[None],np.maximum(f,15)[:,None]); o.append(istft(Z*M,SR,nperseg=2048,noverlap=1536)[1][:N])
    return np.stack(o,1)
I=np.interp
bell=lambda f,c,w:np.exp(-(np.log2(f/c)/w)**2)
def slow(seed,rate):   # curva lenta aleatoria 0..1
    q=np.random.default_rng(seed); n=int(D*rate)+3; y=q.random(n); return lambda t:np.interp(t,np.arange(n)/rate,y)
mix=np.zeros((N,2)); wet=np.zeros((N,2))
def add(x,g=1,w=0): 
    global mix,wet; mix+=x*g; wet+=x*g*w
def put(x,at,g=1,pan=0,w=0):
    i=int(at*SR); 
    if i<0 or i>=N: return
    x=x[:N-i]; 
    if x.ndim==1: x=x[:,None]*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.3
    mix[i:i+len(x)]+=x*g; wet[i:i+len(x)]+=x*g*w
def beep(f,d): n=int(d*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*f*t)*np.minimum(1,np.minimum(t/.006,(d-t)/.02))
# --- respiración en el casco: válvula + inspiración aguda + espiración grave
def breath(d,inh,seed):
    n=int((d+.25)*SR); q=np.random.default_rng(seed); t=np.arange(n)/SR; x=q.normal(size=n); F=np.fft.rfftfreq(n,1/SR)+1; X=np.fft.rfft(x)
    if inh: H=bell(F,1150,.42)*1.0+bell(F,2500,.30)*.75+bell(F,4300,.35)*.38+bell(F,420,.5)*.25
    else: H=bell(F,480,.55)*1.0+bell(F,1050,.35)*.65+bell(F,1900,.4)*.28+bell(F,3600,.5)*.08
    y=np.fft.irfft(X*H,n); y/=y.std(); u=np.clip(t/d,0,1); e=np.sin(np.pi*u**(.72 if inh else .52))**1.25*(1+.12*np.sin(2*np.pi*(23 if inh else 17)*t+q.random()*6)); e*=1+.18*np.interp(t,np.linspace(0,d,9),q.normal(size=9)); y*=e
    for dl,g in ((.0021,.45),(.0047,.30),(.0083,.18)): k=int(dl*SR); y[k:]+=g*y[:-k]   # eco pegado del casco
    return y
def click(f,d,seed): q=np.random.default_rng(seed); n=int(.12*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*2.71*t)+q.normal(size=n)*.5)*np.exp(-t/d)
# niveles de respiración: fuerte al llegar, casi nada en el vuelo, protagonista en el silencio
for k,(a,i,o) in enumerate([] if os.environ.get("SIN_RESP") else RESP):
    g=I(a,[0,3,9,15,26,30,33,36,54,59,64,72,78,84,90,97],[1.15,1.05,.85,.85,.72,.72,.7,.75,.85,1.1,1.0,.62,.85,.65,.66,.52]); put(breath(i,True,k+1),a,.150*g,-.08); put(breath(o,False,k+40),a+i+.06,.190*g,.08); put(click(900,.006,k),a-.02,.05*g,-.2); put(click(620,.009,k+9),a+i,.055*g,.2)
mudo=lambda t:I(t,[26.7,27.0,31.0,31.3,89.9,90.0,93.3,93.6],[1,0,0,1,1,.0,.0,1])
add(shaped(lambda t,f:(bell(f,92,.18)+.5*bell(f,184,.1)+.10*bell(f,5200,.5))*(.25+.75*mudo(t)),1,False),.32)   # zumbido del traje
# viento solar: un siseo eléctrico que sube con el Sol
sol=lambda t:I(t,[0,5,8.6,9.2,12.8,16.8,26.6,27,43,43.4,48,53.9,54,59.8,60.0,61.5,65.9,66,68,70.7,70.9,78],[.3,.8,.8,.1,.1,.7,.6,0,.1,.5,1.1,1.3,.03,.05,1.3,.9,.6,.5,.8,.2,.12,0])
add(shaped(lambda t,f:(bell(f,3300,.7)+.5*bell(f,7600,.5))*sol(t)*(.35+.9*slow(3,7)(t)**2),2),.115,.25); add(shaped(lambda t,f:bell(f,130,.8)*sol(t)*(.5+.7*slow(4,3)(t)),4),.85,.2)
q=np.random.default_rng(77); te=np.arange(0,D,.01); pr=q.random(len(te))<sol(te)*.16*mudo(te)
for at in te[pr]: n=int(.012*SR); t=np.arange(n)/SR; put(q.normal(size=n)*np.exp(-t/.0016),at+q.random()*.01,.075*q.random()**1.6,q.uniform(-1,1),.05)   # chasquidos de radiación
# caída: vibra el traje, no hay viento
add(shaped(lambda t,f:(f/90.)**-.5*bell(f,95,1.2)*I(t,[13,15.6,16.7,17.6,22,26.6,26.95,27],[0,.6,1.2,.45,.35,.5,.1,0])*(1+.5*slow(5,11)(t)),5),1.0,.1)
# propulsores: se oyen por el cuerpo
prop=lambda t:I(t,[31.2,31.5,33,34.6,35.3,35.42,35.6],[0,.5,.8,1.25,1.0,.1,0]); add(shaped(lambda t,f:((f/120.)**-.5*bell(f,190,1.7)+.10*bell(f,1500,.6))*prop(t)*(1+.35*slow(6,17)(t)),6),1.15,.12)
# golpes y pasos: graves, secos, con tierra que cruje bajo la bota
def bota(seed,peso,hielo=0):
    z=np.random.default_rng(seed); n=int(.55*SR); t=np.arange(n)/SR; gol=np.sin(2*np.pi*(44*t+3.2*(1-np.exp(-t/.03))))*np.exp(-t/.075); cr=np.zeros(n)
    for a in z.exponential(.045,int(26*peso)+8):
        i=int(min(a,.4)*SR); m=int(.018*SR); u=np.arange(min(m,n-i))/SR; cr[i:i+len(u)]+=(z.normal(size=len(u))*np.exp(-u/.0022)+hielo*np.sin(2*np.pi*z.uniform(2200,6800)*u)*np.exp(-u/.006))*z.random()
    lo=sosfilt(butter(2,[240,2600 if not hielo else 7000],'band',fs=SR,output='sos'),cr); return gol*peso+lo*(.85+.4*hielo)
for k,at in enumerate(PASOS): h=at>79; put(bota(300+k,.8 if not h else .7,1. if h else 0.),at,.34 if not h else .30,(-1)**k*.18,.08)
for at,p in ((SUELO,2.2),(SALTO[0],1.0),(SALTO[1],1.8)): put(bota(int(at*7),p),at,.42,0,.25)
def lluvia(at,n_,d,g):   # polvo que cae sobre las botas y el visor
    for x in at+d*q.random(n_)**1.5: n=int(.02*SR); t=np.arange(n)/SR; put((q.normal(size=n)*np.exp(-t/.0018)+.4*np.sin(2*np.pi*q.uniform(1800,5200)*t)*np.exp(-t/.004)),x,g*q.random()**2,q.uniform(-1,1),.1)
lluvia(SUELO+.35,240,1.8,.06); lluvia(SALTO[1]+.3,120,.9,.045); lluvia(33.4,200,2.0,.045)
# crujido del traje al calentarse y al helarse
def cruje(seed,f0,d=1.2):
    z=np.random.default_rng(seed); n=int(d*SR); t=np.arange(n)/SR; f=f0*np.interp(t,[0,.4,.9,1.3],[1,.86,.95,.7]); ph=np.cumsum(f)/SR; x=np.sum([np.sin(2*np.pi*ph*k+z.random()*6)/k**.8 for k in (1,2.01,3.03,4.6,6.2)],0); return x*np.abs(np.interp(t,np.linspace(0,d,40),z.random(40)))**2*np.sin(np.pi*t/d)
for k,(at,f) in enumerate(((10.4,130),(12.0,96),(50.6,150),(55.9,240),(58.0,190),(60.5,310),(61.7,260),(63.6,205),(81.2,120),(83.2,98))): put(cruje(50+k,f),at,.085,(-1)**k*.5,.5)
# hielo: grietas y campanitas de cristal
def grieta(seed):
    z=np.random.default_rng(seed); n=int(1.4*SR); t=np.arange(n)/SR; f=z.uniform(700,1500)*np.exp(-t*z.uniform(3,7))+180; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.16)+z.normal(size=n)*np.exp(-t/.004)*.8
for k,at in enumerate((81.6,83.7,84.6,85.9,87.3,88.6,95.0)): put(grieta(600+k),at,.080,[-.6,.5,0,.7,-.4,.3,0][k],.9)
def cristal(f,seed): z=np.random.default_rng(seed); n=int(2.4*SR); t=np.arange(n)/SR; return sum(np.sin(2*np.pi*f*m*t+z.random()*6)*np.exp(-t/(.9/m**.8))*g for m,g in ((1,1),(2.71,.45),(5.15,.22),(8.4,.1)))*np.minimum(1,t/.003)
for k in range(34): put(cristal(q.choice([1174.7,1396.9,1760,2093,2349.3,2793.8]),k),84.4+5.2*q.random()**.8,.014+.010*q.random(),q.uniform(-1,1),1.)
add(shaped(lambda t,f:(bell(f,62,.5)+.25*bell(f,310,.2)*slow(9,.8)(t))*I(t,[77.8,79,84,89.8,90],[0,1,.9,.8,0]),8),1.1,.4)   # vacío enorme del cráter
# barrido y pitidos del medidor
for at in MARCAS:
    n=int(.55*SR); t=np.arange(n)/SR; put(np.sin(2*np.pi*np.cumsum(700+1500*(t/.55)**2)/SR)*np.sin(np.pi*t/.55)**2*.6,at,.020,-.2,.5); put(beep(2093,.05),at+.5,.030,.1,.5); put(beep(2794,.07),at+.58,.030,.1,.5)
for k in range(7): put(beep(1480 if k%2 else 1760,.12),PASO+.05+k*.36,.070*(1-k*.09),.15,.4)   # alarma de calor
for k in range(22): put(beep(1050+k*22,.02),66.2+k*.172,.022,.3,.3)                             # contador de días
# latido
n=int(.32*SR); t=np.arange(n)/SR; hb=np.sin(2*np.pi*(46*t+18*.03*(1-np.exp(-t/.03))))*np.exp(-t/.085)
for a,b,g0,g1,p in ((12.8,16.6,.12,.34,.62),(27.1,31.0,.30,.30,.95),(56.6,59.9,.16,.40,.72),(60.0,63.0,.45,.2,.55),(78.5,84.0,.24,.30,1.0),(90.2,93.4,.27,.27,1.0)):
    at=a
    while at<b: g=np.interp(at,[a,b],[g0,g1]); put(hb,at,g); put(hb*.7,at+.19,g); at+=p
# ---------- música: pulso a 100 ppm en mi frigio; respira en cada parada y calla cuando no hay aire
BT=.6; MU=np.zeros((N,2)); MW=np.zeros((N,2))
def pm(x,at,g,pan=0,w=0):
    i=int(at*SR); x=x[:max(0,N-i)]; y=x[:,None]*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.3*g; MU[i:i+len(x)]+=y; MW[i:i+len(x)]+=y*w
def nota(f,d,br,dec):   # sinte oscuro: armónicos que se apagan antes cuanto más agudos
    n=int(d*SR); t=np.arange(n)/SR; o=np.zeros(n)
    for k in range(1,int(min(24,5000/f))+1): o+=(np.sin(2*np.pi*f*k*t)+.8*np.sin(2*np.pi*f*1.006*k*t+k))/k*np.exp(-t*(dec+k*3.2/br))*np.exp(-k/(5*br))
    return o*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.02)
def tambor(f,d,seed,r=.25):
    n=int(d*SR); t=np.arange(n)/SR; q=np.random.default_rng(seed).normal(size=n); q=sosfilt(butter(2,[180,1400],'band',fs=SR,output='sos'),q); return np.sin(2*np.pi*(f*t+f*.05*(1-np.exp(-t/.03))))*np.exp(-t/(d*.24))+r*q*np.exp(-t/.05)
def metalico(seed): n=int(.05*SR); t=np.arange(n)/SR; return sosfilt(butter(2,6000,'high',fs=SR,output='sos'),np.random.default_rng(seed).normal(size=n))*np.exp(-t/.011)
def metalbajo(f,d):    # golpe grave de cine, afinado
    n=int(d*SR); t=np.arange(n)/SR; o=sum((np.sin(2*np.pi*f*k*t*(1+.0015*c)+c*k))/k**.75*np.exp(-((k-1-9*np.exp(-t/.5))/5).clip(0)**2) for k in range(1,16) for c in (-1,0,1)); return np.tanh(o*.5)*np.minimum(1,t/.03)*np.exp(-t/(d*.30))
E2=82.407; st=lambda k:E2*2**(k/12); ARP=[0,7,12,13,12,7,15,12, 0,7,12,17,15,12,13,7]; BAJ=[0,0,1,1,-4,-4,-2,-2]
#        gancho  órbita  picado  vuelo   cráter silencio  baja    suelo   Sol     sombra  LUZ     día     huida   hielo  silencio cierre
NT=[0,.1,4.8,12.6,16.7,16.8,22.2,26.6,26.95,27.0,31.15,31.2,35.35,35.4,43.1,43.2,53.9,54,59.8,59.9,65.9,66,70.8,77.9,78,84.5,89.9,90,93.55,93.6,100]
NV=[.34,.36,.55,.75,1.1,1.0,.85,.8,.3,0,0,.8,1.15,.6,.62,.8,1.05,.40,.62,1.15,.95,1.0,.95,1.1,.42,.6,.75,0,0,.95,.9]; nivel=lambda t:np.interp(t,NT,NV)
for k in range(int(D/BT*4)):
    A_=k*BT/4; bar=int(A_/(BT*4)); g=nivel(A_); q_=k%16
    if g<.02 or A_>99.2: continue
    ini=A_<4.8; som=54<=A_<59.9; hie=78<=A_<90; acc=16.8<=A_<26.6 or 31.2<=A_<35.4 or 59.9<=A_<78 or A_>=93.6; raiz=BAJ[(bar//2)%8]
    if hie:
        if q_%4==0: pm(nota(st(24+[0,7,12,15][(k//4)%4]+raiz),1.2,.9,2.6),A_,.034*g,[-.5,.5][(k//4)%2],.9)
        if q_==0: pm(nota(st(raiz-12),2.35,.6,.5),A_,.075*g); 
        if q_ in (0,10): pm(tambor(50,.6,k),A_,.20*g)
        continue
    if not ini and (not som or q_%2==0):
        br=float(np.interp(A_,[4.8,12,16.7,16.9,26,31.2,35.3,36,43,53.8,54,59.8,60,78,93.6],[.4,.6,1.1,1.1,.8,.8,1.5,.6,.7,1.4,.4,.7,1.6,1.4,1.1])); pm(nota(st(ARP[q_]+raiz+(12 if not som else 0)),.30,br,6),A_,.030*g*(1.25 if q_%4==0 else .85),[-.55,.55][k%2],.22)
    if q_%4==0 and not ini and (acc or q_%8==0): pm(tambor(52,.55,k),A_,.30*g)
    if acc and q_ in (6,14): pm(tambor(86,.35,k,.5),A_,.15*g,.3,.3)
    if (59.9<=A_<78 or 19<A_<26.6) and q_ in (3,11,15): pm(tambor(120,.25,k,.6),A_,.10*g,-.35,.3)
    if acc and k%2==1: pm(metalico(k),A_,.050*g,[.5,-.5][(k//2)%2],.1)
    if 66<=A_<70.8 and q_%2==0: pm(metalico(k)*1.2,A_,.06,[.4,-.4][(k//2)%2],.3)     # tictac del día que pasa
    if q_==0: pm(nota(st(raiz-12),2.35,.8 if not som else .5,.55),A_,.080*g)
for at,g,f in ((0,.10,41.2),(4.8,.12,41.2),(16.8,.21,41.2),(31.2,.17,43.65),(43.2,.21,32.7),(54.0,.13,41.2),(59.9,.24,41.2),(66.0,.17,43.65),(78.0,.17,41.2),(84.6,.16,49.0),(93.6,.17,41.2)): pm(metalbajo(f,3.6),at,g,0,.4)
for b,d in ((4.8,1.4),(16.8,3.6),(35.4,3.4),(43.2,1.8),(59.9,3.0),(66.0,1.6),(84.6,3.0),(90.0,2.6)):
    n=int(d*SR); t=np.arange(n)/SR; u=t/d; x=np.random.default_rng(int(b)).normal(size=n); y=np.zeros(n)
    for c in range(24): lo=300*2**(c/6); y+=0 if lo>5000 else sosfilt(butter(1,[lo,lo*1.12],'band',fs=SR,output='sos'),x)*np.exp(-((np.log2(lo/300)-4*u)/.7)**2)
    fr=st(0)*2**(u*1.0); y=y/y.std()*.05+.035*sum(np.sin(2*np.pi*np.cumsum(fr*k)/SR)/k for k in (1,2,3,4,5)); pm(y*u**2.2*np.minimum(1,(d-t)/.015),b-d,.85,0,.25)
for i,k in enumerate((12,15,19,24)): pm(nota(st(k),1.6,1.3,1.6),93.6+i*BT/2,.060,(-1)**i*.4,.6)
MU*=2.2; MW*=2.2; mix+=MU; wet+=MW
for at,g in ((4.8,.4),(16.8,.6),(35.4,.75),(43.2,.5),(59.9,.75),(66.0,.45),(78.0,.5),(84.6,.45),(90.02,.75)):
    n=int(2*SR); t=np.arange(n)/SR; put(np.sin(2*np.pi*(31*t+55*.07*(1-np.exp(-t/.07))))*np.exp(-t/.55),at,g,0,.3)
corte=lambda t:I(t,[26.75,27.0,27.6,30.9,31.2,89.95,90.05,91,93.4,93.6],[1,1,0,0,1,1,1,.15,.15,1])   # también se apaga la cola de la reverberación
n=int(3.2*SR); t=np.arange(n)/SR; ir=np.random.default_rng(1).normal(size=(n,2))*np.exp(-t/.75)[:,None]; ir=sosfilt(butter(1,[140,5200],'band',fs=SR,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0))
mix+=.75*np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in (0,1)],1)*corte(T)[:,None]
mix=sosfilt(butter(2,24,'high',fs=SR,output='sos'),mix,axis=0); mix*=np.interp(T,[0,.02,99.2,100],[0,1,1,0])[:,None]
for n_,a_,b_ in (('casco',0,4.5),('orbita',5,12.6),('picado',13,16.8),('vuelo',17,26.5),('SIN AIRE',27.6,30.9),('bajada',31.3,35.3),('suelo',36,43),('sol',44,53.8),('sombra',54.2,59.7),('luz',60,65.8),('dia',66,70.7),('huida',71,77.9),('crater',78.2,84.3),('hielo',84.6,89.8),('SILENCIO',90.6,93.4),('final',93.6,99.5)): sl=slice(int(a_*SR),int(b_*SR)); print(n_,'musica %.1f  resto %.1f dB'%(20*np.log10(MU[sl].std()+1e-9),20*np.log10((mix-MU)[sl].std())))
mix=np.tanh(mix*1.15)/1.05; mix*=.89/np.abs(mix).max(); wavfile.write(sys.argv[1],SR,(mix*32767).astype(np.int16))
