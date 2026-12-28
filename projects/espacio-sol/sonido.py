"""Banda sonora original (100 % sintetizada), en bucle exacto. python3 sonido.py salida.wav"""
import numpy as np,sys
from scipy.signal import fftconvolve,butter,sosfilt
from scipy.io import wavfile
SR=48000; D=30; N=SR*D; r=np.random.default_rng(5); T=np.arange(N)/SR
mix=np.zeros((N,2)); wet=np.zeros((N,2)); BPM=96; B=60/BPM   # 48 pulsos = 30 s justos
def put(x,at,g=1,pan=0,w=.4):
    global mix,wet
    y=x[:,None]*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.3 if x.ndim==1 else x
    i=(int(at*SR)+np.arange(len(y)))%N; np.add.at(mix,i,y*g); np.add.at(wet,i,y*g*w)
hz=lambda m:440*2**((m-69)/12)
def env(n,a,d,s=0,rel=.05): t=np.arange(n)/SR; e=np.minimum(1,t/a)*(s+(1-s)*np.exp(-t/d)); return e*np.minimum(1,(n/SR-t)/rel)
def lp(x,f,o=2): return sosfilt(butter(o,f,fs=SR,output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
I=lambda x,y:np.interp(T,x,y)
# acordes: 8 compases de 6 pulsos (3,75 s). Fa mayor luminoso con novena: avanza, no duerme
AC=[(41,[60,64,67,72]),(38,[60,65,69,74]),(46,[62,65,69,74]),(43,[62,67,70,74]),(41,[60,64,69,77]),(38,[60,65,69,76]),(46,[62,65,70,77]),(48,[60,65,67,76])]; C=6*B
NIV=[.45,.6,.8,1,1,1,.85,.55]
def saw(f,n,seed):
    q=np.random.default_rng(seed); o=np.zeros((n,2)); t=np.arange(n)/SR
    for d in (-7,-3,2,6):
        p=q.random()*6.28; fr=f*2**(d/1200); s=sum(np.sin(2*np.pi*fr*k*t+p*k)/k for k in range(1,9)); pan=d/9; o+=s[:,None]*np.array([1-pan,1+pan])*.25
    return o
for b,(ba,ch) in enumerate(AC):
    n=int((C+1.6)*SR); t=np.arange(n)/SR; e=np.minimum(1,t/1.1)*np.clip((C+1.6-t)/1.6,0,1)
    p=sum(saw(hz(m),n,b*9+i) for i,m in enumerate(ch)); p=lp(p,1200+1500*NIV[b]); put(p*e[:,None],b*C-.3,.052*NIV[b]**.5,0,.6)
    x=np.sin(2*np.pi*hz(ba-12)*t)+1.0*np.sin(2*np.pi*hz(ba)*t)+.38*np.sin(2*np.pi*hz(ba)*2*t); put(x*e,b*C-.15,.070*(.7+.3*NIV[b]),0,.1)
    # arpegio: corcheas, sube y baja, como planetas girando
    seq=[0,1,2,3,2,1,3,2,1,2,3,1]
    for k,s in enumerate(seq):
        m=ch[s]+12*(1 if k%5==3 else 0); n2=int(1.1*SR); t2=np.arange(n2)/SR; f=hz(m); y=np.sin(2*np.pi*f*t2+1.7*np.exp(-t2/.09)*np.sin(2*np.pi*2*f*t2))*env(n2,.004,.30)+.25*np.sin(2*np.pi*f*2*t2)*env(n2,.003,.12)
        g=.150*(.55+.45*NIV[b])*(1 if k%3==0 else .72); pan=np.sin(b*1.3+k*.9)*.55; put(y,b*C+k*B/2,g,pan,.7); put(y,b*C+k*B/2+.75*B,g*.33,-pan,.8)
    # pulso cálido y shaker
    for k in range(6):
        n3=int(.35*SR); t3=np.arange(n3)/SR; kk=np.sin(2*np.pi*(46*t3+34*.045*(1-np.exp(-t3/.045))))*np.exp(-t3/.13)*np.minimum(1,t3/.002)
        if NIV[b]>.5 and (k%2==0 or NIV[b]>=1 and k==5): put(kk,b*C+k*B,.30*NIV[b],0,.08)
        if NIV[b]>=.8:
            for h in range(2): n4=int(.09*SR); put(hp(r.normal(size=n4)*env(n4,.012,.028),6500),b*C+k*B+h*B/2,.055*(1 if h else .55),.25,.25)
# melodía sencilla en la parte de la galaxia
for at,m,d in [(4*C,84,1.6),(4*C+3*B,81,1.4),(5*C,79,1.6),(5*C+3*B,81,1),(5*C+4.5*B,84,1),(6*C,86,2.2),(6*C+4*B,84,1),(7*C,79,2.4)]:
    n=int((d+1.2)*SR); t=np.arange(n)/SR; f=hz(m); vb=1+.0025*np.sin(2*np.pi*5*t)*np.minimum(1,t/.8); ph=2*np.pi*np.cumsum(f*vb)/SR; y=(np.sin(ph)+.22*np.sin(2*ph)+.08*np.sin(3*ph))*np.minimum(1,t/.09)*np.exp(-t/1.5)*np.clip((d+1.2-t)/.8,0,1); put(y,at,.125,-.12,.9)
# el Sol: rumor grave que se aleja con la cámara
q=np.fft.rfft(r.normal(size=(N,2)),axis=0); F=np.fft.rfftfreq(N,1/SR)[:,None]+1
def rui(H): x=np.fft.irfft(q*H,N,axis=0); return x/x.std()
cer=I([0,5,9.5,13,16,27.4,29.3,30],[1,.85,.55,.18,0,0,.8,1]); mod=1+.25*np.sin(2*np.pi*T*7/D)+.2*np.sin(2*np.pi*T*13/D+1)
mix+=rui(np.exp(-(np.log2(F/62)/.7)**2))*(.036*cer*mod)[:,None]+rui(np.exp(-(np.log2(F/420)/.6)**2))*(.016*cer*mod)[:,None]
# alejamiento y zambullida: aire que barre
def barr(e,fc,seed):
    o=np.zeros((N,2)); q2=np.random.default_rng(seed); K=9; fs=np.geomspace(180,5200,K)
    for f in fs: b=np.fft.irfft(np.fft.rfft(q2.normal(size=(N,2)),axis=0)*np.exp(-(np.log2(F/f)/.38)**2),N,axis=0); o+=b/b.std()*np.exp(-(np.log2(f/fc)/.55)**2)[:,None]
    return o*e[:,None]
a=barr(I([0,9.5,12.2,15,18.5,30],[0,0,.55,1,0,0])**1.5,np.exp(I([0,9.5,14,18.5,30],np.log([250,250,900,2600,2600]))),3)*.035
c=barr(I([0,24.6,28.2,29.3,29.8,30],[0,0,1,.55,.05,0])**1.6,np.exp(I([0,24.6,28.4,30],np.log([3000,3000,700,220]))),4)*.05; mix+=a+c; wet+=(a+c)*.5
def imp(at,g,f0=52): n=int(2.6*SR); t=np.arange(n)/SR; put((np.sin(2*np.pi*(f0*t+30*.07*(1-np.exp(-t/.07))))*np.exp(-t/.75)+lp(r.normal(size=n),240)*np.exp(-t/.25)*1.2)*np.minimum(1,t/.004),at,g,0,.5)
imp(0,.24); imp(4*C,.32,46)      # arranque y llegada de la galaxia entera
for p,at in [(-.6,2.2),(.6,6.1),(.7,28.6)]: # paso de planeta cerca de cámara
    n=int(1.6*SR); t=np.arange(n)/SR; w=lp(r.normal(size=n),520)*np.exp(-((t-.8)/.28)**2); put(w,at-.8,.10,p,.4)
n=int(2.6*SR); t=np.arange(n)/SR; IR=r.normal(size=(n,2))*np.exp(-t/.62)[:,None]; IR=hp(lp(IR,5200),180); IR/=np.sqrt((IR**2).sum(0))
rev=np.stack([fftconvolve(np.tile(wet[:,k],2),IR[:,k])[N:2*N] for k in (0,1)],1); o=mix+rev*.55; o=np.tile(o,(2,1)); o=hp(o,28)[N:]
o=np.tanh(o/np.abs(o).max()*1.9)/1.0; o*=.87/np.abs(o).max(); wavfile.write(sys.argv[1],SR,(o*32767).astype(np.int16))
