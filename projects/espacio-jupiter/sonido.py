"""Diseño sonoro ASMR (100 % sintetizado). python3 sonido.py salida.wav"""
import numpy as np, sys
from scipy.signal import stft, istft, fftconvolve, butter, sosfilt
from scipy.io import wavfile
from tiempo import RESP,FLASH,LEJOS,D,TM,TI
SR=48000; D=int(D); N=SR*D; r=np.random.default_rng(8); T=np.arange(N)/SR
def shaped(fn,seed,wide=True):
    """ruido con envolvente tiempo-frecuencia fn(t,f)"""
    q=np.random.default_rng(seed); o=[]
    base=q.normal(size=N)
    for c in range(2):
        x=q.normal(size=N) if wide else base*.8+q.normal(size=N)*.35
        f,t,Z=stft(x,SR,nperseg=2048,noverlap=1536); M=fn(t[None],np.maximum(f,15)[:,None]); o.append(istft(Z*M,SR,nperseg=2048,noverlap=1536)[1][:N])
    return np.stack(o,1)
I=lambda t,x,y:np.interp(TM(t),x,y)   # envolventes escritas en tiempo de caída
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
for k,(a,i,o) in enumerate(RESP):
    g=[1.1,1.05,.9,.8,.9,.85,.65,.7,.85,.8,.55][k]; put(breath(i,True,k+1),a,.150*g,-.08); put(breath(o,False,k+40),a+i+.06,.190*g,.08); put(click(900,.006,k),a-.02,.05*g,-.2); put(click(620,.009,k+9),a+i,.055*g,.2)
# --- vacío: zumbido leve del traje
add(shaped(lambda t,f:(bell(f,92,.18)+.5*bell(f,184,.1)+.10*bell(f,5200,.5))*I(t,[0,8,10,50,55,60],[1,1,0,0,.8,1]),1,False),.35)
# --- entrada: rugido de plasma
add(shaped(lambda t,f:(f/200.)**-.55*bell(f,260,2.1)*I(t,[7.2,8.6,9.7,10.6,12.6],[0,.35,1,1,0])*(1+.5*slow(3,14)(t)),2),1.35,.15)
# --- viento, en capas con ráfagas
g1,g2,g3=slow(5,.7),slow(6,1.3),slow(7,.45)
lv=lambda t:I(t,[10.3,12.5,16,22,26,31,34,37.5,39],[0,.75,.62,.85,1.0,.55,.38,.28,0])
add(shaped(lambda t,f:bell(f,150+260*g1(t),1.15)*(.35+1.0*g2(t))*lv(t),10),.95,.2)
add(shaped(lambda t,f:bell(f,620+900*g2(t),.55)*(.10+1.1*g1(t)**1.8)*lv(t),11),.42,.25)
add(shaped(lambda t,f:(bell(f,900+700*g3(t),.045)+.6*bell(f,1420+900*g1(t),.04))*g2(t)**2*lv(t),12),.75,.5)   # silbido
add(shaped(lambda t,f:bell(f,6500,.8)*(.2+.8*g2(t))*lv(t)*I(t,[11,14,20,24,30,32],[.7,.9,.3,1,1,.1]),13),.13)      # aire fino/lluvia
# --- hielo y granizo sobre la visera
def tick(q):
    n=int(.09*SR); t=np.arange(n)/SR; f=q.uniform(1700,6200); return (np.sin(2*np.pi*f*t)*np.exp(-t/q.uniform(.004,.014))+.5*np.sin(2*np.pi*f*1.63*t)*np.exp(-t/.004)+.7*q.normal(size=n)*np.exp(-t/.0016))
q=np.random.default_rng(77)
for a,b,n,g in ((TI(12.2),TI(20),330,.055),(TI(22.5),TI(31.5),760,.075),(TI(31.5),TI(36),60,.03)):
    for at in np.sort(q.uniform(a,b,n)): put(tick(q),at,g*q.random()**2.2,q.uniform(-1,1),.12)
# --- truenos
def thunder(seed,near):
    q=np.random.default_rng(seed); n=int(5.0*SR); t=np.arange(n)/SR; o=np.zeros((n,2)); lo=sosfilt(butter(2,[26,170],'band',fs=SR,output='sos'),q.normal(size=(n,2)),axis=0); lo/=lo.std(); md=sosfilt(butter(2,[180,1500],'band',fs=SR,output='sos'),q.normal(size=(n,2)),axis=0); md/=md.std(); hi=sosfilt(butter(2,1800,'high',fs=SR,output='sos'),q.normal(size=(n,2)),axis=0); hi/=hi.std()
    e=np.zeros(n)
    for k in range(9): a=q.uniform(0,2.2)*(k>0); e+=np.where(t>=a,np.exp(-(t-a)/q.uniform(.25,.9)),0)*q.uniform(.3,1)*np.exp(-a/1.4)
    c=sum(np.where(t>=a,np.exp(-(t-a)/.018),0)*g for a,g in zip(np.cumsum(q.exponential(.035,12)),q.uniform(.3,1,12)))
    return lo*(e*(1-np.exp(-t/.03)))[:,None]*.36+md*(np.exp(-t/.45)*e*.5)[:,None]*.17+hi*(c*near)[:,None]*.16
for k,(a,p) in enumerate(FLASH): put(thunder(200+k,[.6,1,.9,1,1,.7][k]),a+.05+p[2]*.007,[.6,1,.85,.9,1.0,.7][k],0,.35)
# --- relámpagos lejanos en la Mancha Roja: trueno sordo y silbido de radio que cae
for k,(a,x,y) in enumerate(LEJOS):
    th=thunder(400+k,.0); th=sosfilt(butter(2,210,'low',fs=SR,output='sos'),th,axis=0); put(th,a+.12,.26,0,.5)
    n=int(.9*SR); t=np.arange(n)/SR; f=5200/(1+t*7)+420; put(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.28)*np.minimum(1,t/.01),a+.03,.016,x,.6)
    n=int(.25*SR); t=np.arange(n)/SR; c_=np.random.default_rng(500+k); put(c_.normal(size=n)*(c_.random(n)<.02)*np.exp(-t/.09)*3,a,.05,x,.2)
add(shaped(lambda t,f:bell(f,70,.7)*np.interp(t,[4.5,6,12.6,14],[0,1,1,0])*(.6+.6*slow(61,2)(t)),60,False),.45)
# --- barrido del escáner cada vez que se resalta algo
from tiempo import MARCAS
for at in MARCAS:
    n=int(.55*SR); t=np.arange(n)/SR; put(np.sin(2*np.pi*np.cumsum(700+1500*(t/.55)**2)/SR)*np.sin(np.pi*t/.55)**2*.6,at,.020,-.2,.5); put(beep(2093,.05),at+.5,.030,.1,.5); put(beep(2794,.07),at+.58,.030,.1,.5)
# --- sonda Galileo: tela del paracaídas, crujidos y pitido de radio que se corta
fl=lambda t:I(t,[31.2,33.6,35.2,36.8],[0,.8,1,0]); add(shaped(lambda t,f:bell(f,520,.9)*fl(t),30),.0)
flut=shaped(lambda t,f:bell(f,700,.9)*fl(t),31)*(np.clip(np.sin(2*np.pi*9.3*T+3*np.sin(2*np.pi*.7*T)),0,1)**3)[:,None]; add(flut,.55,.3)
for k,at in enumerate(np.arange(55.2,63.4,1.2)): put(beep(1180,.10),at,.055,.25,.6); put(beep(1570,.07),at+.15,.038,.25,.6)
n=int(1.2*SR); t=np.arange(n)/SR; put(np.sin(2*np.pi*np.cumsum(1180*np.exp(-t*1.3))/SR)*np.exp(-t/.5)*(1+.8*np.sign(np.sin(2*np.pi*31*t)))*.5,63.55,.075,.25,.7)
def creak(seed,f0):
    q=np.random.default_rng(seed); n=int(1.3*SR); t=np.arange(n)/SR; f=f0*np.interp(t,[0,.4,.9,1.3],[1,.86,.95,.7]); ph=np.cumsum(f)/SR; x=np.sum([np.sin(2*np.pi*ph*k+q.random()*6)/k**.8 for k in (1,2.01,3.03,4.6,6.2)],0); return x*np.abs(np.interp(t,np.linspace(0,1.3,40),q.random(40)))**2*np.sin(np.pi*t/1.3)
for k,(at,f) in enumerate(((58.4,150),(61.2,120),(63.8,98),(67.2,82),(70.6,71),(73.0,62))): put(creak(50+k,f),at,.13,(-1)**k*.5,.6)
# --- fondo: presión, fluido espeso, latido
add(shaped(lambda t,f:bell(f,48,.6)*I(t,[33,38,44,51,55.4,56.0,60],[0,.8,1.1,1.2,1.6,.0,.0])*(.7+.5*slow(21,2)(t)),40,False),2.3,.1)
add(shaped(lambda t,f:bell(f,210+240*slow(22,3)(t),.5)*slow(23,6)(t)**2*I(t,[36.6,38.5,44,46,51],[0,1,.9,.35,0]),41),.95,.35)
def glug(q):
    n=int(.34*SR); t=np.arange(n)/SR; f=q.uniform(90,330); fr=f*(1+1.4*(t/.34)**1.6); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t/.10)*(1-np.exp(-t/.008))
for at in q.uniform(TI(37.6),TI(51),110): put(glug(q),at,.10*q.random()**1.2*I(at,[37.6,40,51],[.5,1,.9]),q.uniform(-.9,.9),.5)
n=int(.32*SR); t=np.arange(n)/SR; hb=np.sin(2*np.pi*(46*t+18*.03*(1-np.exp(-t/.03))))*np.exp(-t/.085)
at=TI(37.6)
while at<TI(55.3): g=I(at,[37.6,41,50,55],[.12,.30,.36,.45]); put(hb,at,g); put(hb*.7,at+.19,g); at+=float(I(at,[37.6,46,55],[1.05,.82,.60]))
# --- metal líquido: resonancias
for k in range(28):
    a=TI(44.6)+q.random()*8.4; n=int(3.2*SR); t=np.arange(n)/SR; f=q.choice([146.8,220,293.7,440,587.3,880,1174.7])*q.uniform(.985,1.015); x=sum(np.sin(2*np.pi*f*m*t+q.random()*6)*np.exp(-t/(1.3/m**.6))*g for m,g in ((1,1),(2.76,.5),(5.4,.25),(8.9,.1)))*(1-np.exp(-t/q.uniform(.02,.5))); put(x,a,.020,q.uniform(-1,1),1.0)
# --- núcleo: rugido que crece y silencio de golpe a los 55,6
add(shaped(lambda t,f:(f/160.)**-.6*bell(f,320,2.0)*I(t,[50.4,53,55.3,55.6,55.9],[0,.45,1,.9,0])*(1+.4*slow(33,9)(t)),42),.95,.3)
# --- música: pulso de tensión a 100 ppm (los cortes caen a compás), en re menor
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
D2=73.416; MT=lambda T:np.interp(T,[0,18,43.2,54.0,64.8,74.4,84,90,93.6,100],[0,9.6,24,31.2,37,44.4,51.2,55.6,57.6,60]); st=lambda k:D2*2**(k/12); ARP=[0,7,12,7,15,12,7,14, 0,7,12,7,15,14,12,7]; BAJ=[0,0,-4,-4,3,3,-2,-2]
nivel=lambda T:np.interp(MT(T),[0,.1,4.8,9.5,9.6,12,16.8,24,31.1,31.3,36.9,37.0,44.4,51.2,55.5,55.6,57.55,57.6,60],[.34,.36,.45,.85,1,.62,.72,1.0,1.0,.30,.36,.62,.74,.9,1.25,0,0,.85,.85])
for k in range(int(D/BT*4)):
    A_=k*BT/4; at=float(MT(A_)); bar=int(A_/(BT*4)); g=nivel(A_); q=k%16
    if A_>89.85 and A_<93.5 or A_>99.2: continue
    ini=at<9.6; son=31.2<at<36.9; hon=37<=at<55.6; raiz=BAJ[(bar//2)%8] if not hon else [0,1,0,-2][(bar//2)%4]
    if (not ini or at>4.8) and not son and (not hon or q%2==0):
        br=float(np.interp(at,[4.8,9.6,9.7,16,28,31,37,44,51,55],[.35,.9,1,.65,1.35,1.3,.45,.6,.8,1.6])); pm(nota(st(ARP[q]+raiz+(0 if hon else 12))*(.5 if hon else 1),.30,br,6),A_,.030*g*(1.25 if q%4==0 else .85),[-.55,.55][k%2],.22)
    if q%4==0 and not ini and not son: pm(tambor(52,.55,k),A_,.30*g)
    if q in (6,14) and (16.8<at<31.2 or 44.4<at<55.5): pm(tambor(84,.35,k,.5),A_,.15*g,.3,.3)
    if q in (3,11,15) and (22<at<31.2 or at>51.2 and at<55.5): pm(tambor(118,.25,k,.6),A_,.10*g,-.35,.3)
    if k%2==1 and (12<at<31.2 or at>57.5): pm(metalico(k),A_,.050*g,[.5,-.5][(k//2)%2],.1)
    if son and q%4==0: pm(metalico(k)*.8,A_,.055,.2,.5)      # solo un tictac junto a la sonda
    if q==0 and not son: x=nota(st(raiz-12),2.35,.8,.55); pm(x,A_,.080*g)
    if at>=53 and at<55.45 and q%2==0: pm(tambor(96,.18,k,.5),A_,.16*(at-52)/3.5)
for at,g,f in ((0,.10,36.7),(4.8,.12,34.6),(18.0,.22,36.7),(43.2,.17,29.1),(64.8,.20,36.7),(74.4,.20,38.9),(84.0,.20,36.7),(93.6,.16,36.7)): pm(metalbajo(f,3.6),at,g,0,.4)
for b,d in ((4.8,1.4),(18.0,4.0),(43.2,2.4),(74.4,2.0),(84.0,2.0),(90.0,3.0)):   # subidas que desembocan en cada corte
    n=int(d*SR); t=np.arange(n)/SR; u=t/d; x=np.random.default_rng(int(b)).normal(size=n); y=np.zeros(n)
    for c in range(24): lo=300*2**(c/6); y+=0 if lo>5000 else sosfilt(butter(1,[lo,lo*1.12],'band',fs=SR,output='sos'),x)*np.exp(-((np.log2(lo/300)-4*u)/.7)**2)
    fr=st(0)*2**(u*1.0); y=y/y.std()*.05+.035*sum(np.sin(2*np.pi*np.cumsum(fr*k)/SR)/k for k in (1,2,3,4,5)); pm(y*u**2.2*np.minimum(1,(d-t)/.015),b-d,1.0,0,.25)
for i,k in enumerate((12,15,19,24)): pm(nota(st(k),1.6,1.3,1.6),93.6+i*BT/2,.060,(-1)**i*.4,.6)
for f,g in ((36.7,.05),(38.9,.03),(73.4,.022),(77.8,.016)): MU+=(np.sin(2*np.pi*f*T)*(1+.4*np.sin(2*np.pi*.21*T+f))*I(T,[31,32.5,36.6,37.2],[0,1,1,0]))[:,None]*g   # roce grave junto a la sonda
GM=I(T,[0,4.8,9.5,12,24,31,37,55.5,57.6],[3.0,2.6,2.0,2.1,2.3,1.6,2.0,2.0,2.1])[:,None]; MU*=GM; MW*=GM
mix*=I(T,[23,24.5,30.8,32],[1,.66,.66,1])[:,None]; mix+=MU; wet+=MW
# golpe de entrada y del corte
for at,g in ((4.8,.45),(18.0,.6),(64.8,.5),(74.4,.6),(84.0,.5),(90.02,.8)):
    n=int(2*SR); t=np.arange(n)/SR; put(np.sin(2*np.pi*(31*t+55*.07*(1-np.exp(-t/.07))))*np.exp(-t/.55),at,g,0,.3)
# reverberación
n=int(3.2*SR); t=np.arange(n)/SR; ir=np.random.default_rng(1).normal(size=(n,2))*np.exp(-t/.75)[:,None]; ir=sosfilt(butter(1,[140,5200],'band',fs=SR,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0))
mix+=.75*np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in (0,1)],1)
mix=sosfilt(butter(2,24,'high',fs=SR,output='sos'),mix,axis=0); mix*=np.interp(T,[0,.02,99.2,100],[0,1,1,0])[:,None]
for n_,a_,b_ in (('casco',0,4.5),('mancha',5,13),('plasma',18,21),('nubes',23,42),('tormenta',44,53),('sonda',56,63),('fondo',66,74),('metal',75,83),('nucleo',85,90),('silencio',90.3,93.4),('final',93.6,99.5)): sl=slice(int(a_*SR),int(b_*SR)); print(n_,'musica %.1f  resto %.1f dB'%(20*np.log10(MU[sl].std()),20*np.log10((mix-MU)[sl].std())))
mix=np.tanh(mix*1.15)/1.05; mix*=.89/np.abs(mix).max(); wavfile.write(sys.argv[1],SR,(mix*32767).astype(np.int16))
