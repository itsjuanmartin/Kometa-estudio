"""Diseño sonoro ASMR (100 % sintetizado). python3 sonido.py salida.wav"""
import numpy as np, sys
from scipy.signal import stft, istft, fftconvolve, butter, sosfilt
from scipy.io import wavfile
from escena import RESP, FLASH
SR=48000; D=60; N=SR*D; r=np.random.default_rng(8); T=np.arange(N)/SR
def shaped(fn,seed,wide=True):
    """ruido con envolvente tiempo-frecuencia fn(t,f)"""
    q=np.random.default_rng(seed); o=[]
    base=q.normal(size=N)
    for c in range(2):
        x=q.normal(size=N) if wide else base*.8+q.normal(size=N)*.35
        f,t,Z=stft(x,SR,nperseg=2048,noverlap=1536); M=fn(t[None],np.maximum(f,15)[:,None]); o.append(istft(Z*M,SR,nperseg=2048,noverlap=1536)[1][:N])
    return np.stack(o,1)
I=lambda t,x,y:np.interp(t,x,y)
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
    g=[1.0,1.0,.92,.8,.6,.75,.8][k]; put(breath(i,True,k+1),a,.150*g,-.08); put(breath(o,False,k+40),a+i+.06,.190*g,.08); put(click(900,.006,k),a-.02,.05*g,-.2); put(click(620,.009,k+9),a+i,.055*g,.2)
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
for a,b,n,g in ((12.2,20,170,.055),(22.5,31.5,620,.075),(31.5,36,40,.03)):
    for at in np.sort(q.uniform(a,b,n)): put(tick(q),at,g*q.random()**2.2,q.uniform(-1,1),.12)
# --- truenos
def thunder(seed,near):
    q=np.random.default_rng(seed); n=int(5.0*SR); t=np.arange(n)/SR; o=np.zeros((n,2)); lo=sosfilt(butter(2,[26,170],'band',fs=SR,output='sos'),q.normal(size=(n,2)),axis=0); lo/=lo.std(); md=sosfilt(butter(2,[180,1500],'band',fs=SR,output='sos'),q.normal(size=(n,2)),axis=0); md/=md.std(); hi=sosfilt(butter(2,1800,'high',fs=SR,output='sos'),q.normal(size=(n,2)),axis=0); hi/=hi.std()
    e=np.zeros(n)
    for k in range(9): a=q.uniform(0,2.2)*(k>0); e+=np.where(t>=a,np.exp(-(t-a)/q.uniform(.25,.9)),0)*q.uniform(.3,1)*np.exp(-a/1.4)
    c=sum(np.where(t>=a,np.exp(-(t-a)/.018),0)*g for a,g in zip(np.cumsum(q.exponential(.035,12)),q.uniform(.3,1,12)))
    return lo*(e*(1-np.exp(-t/.03)))[:,None]*.36+md*(np.exp(-t/.45)*e*.5)[:,None]*.17+hi*(c*near)[:,None]*.16
for k,(a,p) in enumerate(FLASH): put(thunder(200+k,[.5,1,.7,1,1,.8,.4][k]),a+.05+p[2]*.007,[.55,.9,.7,.85,1.0,.7,.5][k],0,.35)
# --- sonda Galileo: tela del paracaídas, crujidos y pitido de radio que se corta
fl=lambda t:I(t,[31.2,33.6,35.2,36.8],[0,.8,1,0]); add(shaped(lambda t,f:bell(f,520,.9)*fl(t),30),.0)
flut=shaped(lambda t,f:bell(f,700,.9)*fl(t),31)*(np.clip(np.sin(2*np.pi*9.3*T+3*np.sin(2*np.pi*.7*T)),0,1)**3)[:,None]; add(flut,.55,.3)
def beep(f,d): n=int(d*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*f*t)*np.minimum(1,np.minimum(t/.006,(d-t)/.02))
for k,at in enumerate((31.5,32.35,33.2,34.05,34.9,35.75)):
    g=I(at,[31.5,34,35.75],[.030,.070,.060]); put(beep(1180,.10),at,g,.25,.6); put(beep(1570,.07),at+.15,g*.7,.25,.6)
n=int(1.2*SR); t=np.arange(n)/SR; put(np.sin(2*np.pi*np.cumsum(1180*np.exp(-t*1.3))/SR)*np.exp(-t/.5)*(1+.8*np.sign(np.sin(2*np.pi*31*t)))*.5,36.45,.075,.25,.7)
def creak(seed,f0):
    q=np.random.default_rng(seed); n=int(1.3*SR); t=np.arange(n)/SR; f=f0*np.interp(t,[0,.4,.9,1.3],[1,.86,.95,.7]); ph=np.cumsum(f)/SR; x=np.sum([np.sin(2*np.pi*ph*k+q.random()*6)/k**.8 for k in (1,2.01,3.03,4.6,6.2)],0); return x*np.abs(np.interp(t,np.linspace(0,1.3,40),q.random(40)))**2*np.sin(np.pi*t/1.3)
for k,(at,f) in enumerate(((34.6,145),(36.2,98),(38.7,82),(41.2,71),(43.3,62))): put(creak(50+k,f),at,.13,(-1)**k*.5,.6)
# --- fondo: presión, fluido espeso, latido
add(shaped(lambda t,f:bell(f,48,.6)*I(t,[33,38,44,51,55.4,56.0,60],[0,.8,1.1,1.2,1.6,.0,.0])*(.7+.5*slow(21,2)(t)),40,False),2.3,.1)
add(shaped(lambda t,f:bell(f,210+240*slow(22,3)(t),.5)*slow(23,6)(t)**2*I(t,[36.6,38.5,44,46,51],[0,1,.9,.35,0]),41),.95,.35)
def glug(q):
    n=int(.34*SR); t=np.arange(n)/SR; f=q.uniform(90,330); fr=f*(1+1.4*(t/.34)**1.6); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t/.10)*(1-np.exp(-t/.008))
for at in q.uniform(37.6,51,88): put(glug(q),at,.10*q.random()**1.2*I(at,[37.6,40,51],[.5,1,.9]),q.uniform(-.9,.9),.5)
n=int(.32*SR); t=np.arange(n)/SR; hb=np.sin(2*np.pi*(46*t+18*.03*(1-np.exp(-t/.03))))*np.exp(-t/.085)
at=37.6
while at<55.3: g=I(at,[37.6,41,50,55],[.12,.30,.36,.45]); put(hb,at,g); put(hb*.7,at+.19,g); at+=I(at,[37.6,46,55],[1.05,.82,.60])
# --- metal líquido: resonancias
for k in range(20):
    a=44.6+q.random()*5.8; n=int(3.2*SR); t=np.arange(n)/SR; f=q.choice([146.8,220,293.7,440,587.3,880,1174.7])*q.uniform(.985,1.015); x=sum(np.sin(2*np.pi*f*m*t+q.random()*6)*np.exp(-t/(1.3/m**.6))*g for m,g in ((1,1),(2.76,.5),(5.4,.25),(8.9,.1)))*(1-np.exp(-t/q.uniform(.02,.5))); put(x,a,.020,q.uniform(-1,1),1.0)
# --- núcleo: rugido que crece y silencio de golpe a los 55,6
add(shaped(lambda t,f:(f/160.)**-.6*bell(f,320,2.0)*I(t,[50.4,53,55.3,55.6,55.9],[0,.45,1,.9,0])*(1+.4*slow(33,9)(t)),42),.95,.3)
# --- cama musical muy baja
def pad(fr,a,b,g):
    e=np.interp(T,[a,a+2.5,b-2,b],[0,1,1,0]); 
    for i,f in enumerate(fr):
        for d,p in ((-.3,.3),(.27,.7)): add((np.sin(2*np.pi*(f+d)*T+i)+.25*np.sin(4*np.pi*(f+d)*T))[:,None]*e[:,None]*np.array([1-p,p]),g,.5)
pad([36.7,55,73.4,110],0,12,.018); pad([34.6,51.9,69.3,103.8,123.5],10,37,.012); pad([32.7,49,65.4,77.8],36,55.6,.016); pad([73.4,110,146.8,220,277.2,440],55.6,60,.022)
# golpe de entrada y del corte
for at,g in ((9.6,.6),(37.0,.5),(44.4,.6),(51.2,.5),(55.62,.8)):
    n=int(2*SR); t=np.arange(n)/SR; put(np.sin(2*np.pi*(31*t+55*.07*(1-np.exp(-t/.07))))*np.exp(-t/.55),at,g,0,.3)
# reverberación
n=int(3.2*SR); t=np.arange(n)/SR; ir=np.random.default_rng(1).normal(size=(n,2))*np.exp(-t/.75)[:,None]; ir=sosfilt(butter(1,[140,5200],'band',fs=SR,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0))
mix+=.75*np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in (0,1)],1)
mix=sosfilt(butter(2,24,'high',fs=SR,output='sos'),mix,axis=0); mix*=np.interp(T,[0,.02,59.2,60],[0,1,1,0])[:,None]
mix=np.tanh(mix*1.15)/1.05; mix*=.89/np.abs(mix).max(); wavfile.write(sys.argv[1],SR,(mix*32767).astype(np.int16))
