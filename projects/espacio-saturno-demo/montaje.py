"""Rótulos + contador + sonido sintetizado. python3 montaje.py FRAMES_DIR salida.mp4 [--still f,f DIR]"""
import sys,subprocess,os,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
R=os.path.dirname(os.path.abspath(__file__))+'/../../assets/fonts/'; FPS=24; SAT=456; END=576; W,H=1080,1920
F=lambda n,s: ImageFont.truetype(R+n,s)
ANT,NUN='Anton-Regular.ttf','Nunito-Black.ttf'; GOLD=(255,205,92); WHT=(255,255,255)
# (ini, fin, líneas[(texto,color,fuente,tamaño)], y)
CAP=[(0,3.1,[('LOS ANILLOS DE SATURNO',WHT,ANT,104),('PUEDEN DESAPARECER',GOLD,ANT,124)],1330),
(3.4,5.8,[('273.000 km de lado a lado',WHT,NUN,66),('21 Tierras en fila',GOLD,NUN,66)],1390),
(6.3,8.6,[('No son sólidos:',WHT,NUN,66),('son trozos de hielo',GOLD,NUN,66)],1390),
(8.9,11.0,[('Desde granos de polvo',WHT,NUN,66),('hasta bloques como casas',GOLD,NUN,66)],1390),
(11.2,12.9,[('Y ya los has cruzado',WHT,NUN,72)],1420),
(13.2,14.9,[('Grosor típico:',WHT,NUN,66),('UNOS 10 METROS',GOLD,ANT,138)],1300),
(15.1,17.1,[('Si midieran como un campo de fútbol,',WHT,NUN,52),('serían más finos',GOLD,NUN,78),('que un pelo',GOLD,NUN,78)],1300),
(17.3,18.9,[('Por eso, vistos de canto,',WHT,NUN,62),('DESAPARECEN',GOLD,ANT,150)],1300),
(19.1,20.6,[('Desde la Tierra, pasó',WHT,NUN,70),('en marzo de 2025',GOLD,NUN,70)],1330),
(20.7,22.1,[('PRÓXIMA VEZ:',WHT,ANT,96),('2038',GOLD,ANT,170)],1290),
(22.2,24,[('SÍGUEME',GOLD,ANT,150),('antes de que desaparezcan',WHT,NUN,70)],1290)]
HERE=os.path.dirname(os.path.abspath(__file__))
TIERRA=Image.open(HERE+'/build/tierra.png').resize((49,49),Image.LANCZOS) if os.path.exists(HERE+'/build/tierra.png') else None
def text(im,x,y,s,f,c,anchor,al):
    x,y=int(x),int(y)
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((x,y+4),s,font=f,fill=(0,0,0,int(230*al)),anchor=anchor,stroke_width=7,stroke_fill=(0,0,0,int(170*al)))
    b=ImageDraw.Draw(sh).textbbox((x,y),s,font=f,anchor=anchor,stroke_width=7); b=tuple(map(int,(max(0,b[0]-30),max(0,b[1]-30),min(W,b[2]+30),min(H,b[3]+34)))); im.alpha_composite(sh.crop(b).filter(ImageFilter.GaussianBlur(7)),(b[0],b[1]))
    ly=Image.new('RGBA',(b[2]-b[0],b[3]-b[1]),c+(0,)); ImageDraw.Draw(ly).text((x-b[0],y-b[1]),s,font=f,fill=c+(int(255*al),),anchor=anchor); im.alpha_composite(ly,(b[0],b[1]))
def es(v,d=0): return f'{v:,.{d}f}'.replace(',','_').replace('.',',').replace('_','.')
def height(t):
    if t<6: k=t/6; e=.25*k+.75*k**2.3; u=1-e; return 1000*(150*u**3+360*u*u*e+135*u*e*e)+62e-3*e**3*1  # km
    k=(t-6)/7; u=.5*np.interp(k,[0,.3,.5,.7,1],[0,.36,.5,.62,1])+.5*k; return (62-108*u)/1000
def over(im,f):
    t=f/FPS; im=im.convert('RGBA')
    if t<13:
        h=height(t); below=h<0; a=abs(h); v,un=(es(a),'km') if a>=1 else (es(a*1000),'m')
        lab='BAJO EL ANILLO' if below else 'SOBRE EL ANILLO'
        if t>=6 and a*1000<5: lab='DENTRO DEL ANILLO'
        text(im,70,240,lab,F(NUN,34),GOLD,'ls',1); f1=F(ANT,92); text(im,70,350,v,f1,WHT,'ls',1); text(im,70+f1.getlength(v)+14,350,un,F(NUN,44),WHT,'ls',1)
    if TIERRA and 3.5<=t<5.8:   # 21 Tierras, a la misma escala, de borde a borde
        n=min(21,int((t-3.5)/.055)+1); fa=min(1,(5.8-t)/.18); e=TIERRA.copy(); e.putalpha(e.getchannel('A').point(lambda v:int(v*fa)))
        for i in range(n): im.alpha_composite(e,(20+int(i*49.6),1300))
    if not SAT<=f<516: text(im,70,400 if t<13 else 240,'Recreación 3D con datos reales',F(NUN,26),(215,215,215),'ls',.9)
    for a,b,L,y in CAP:
        if a<=t<b:
            al=min(1,(t-a)/.18+(.99 if a==0 else .15),(b-t)/.18)
            for s,c,fn,sz in L: text(im,W//2,y+(1-al)*18,s,F(fn,sz),c,'ma',al); y+=int(sz*1.28)
    return im.convert('RGB')
def grade(p,f):
    if f>=516: p=f'{HERE}/build/luna/m{f-SAT+1:03d}.jpg'
    elif f>=SAT: p=f'{HERE}/build/noche/n{f-SAT+1:03d}.jpg'
    im=Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS); x=np.asarray(im,np.float32)/255
    s=im.resize((W//6,H//6)); g=np.asarray(s,np.float32)/255; g=np.clip(g-.62,0,1)*1.6; g=Image.fromarray((np.clip(g,0,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(12)).resize((W,H),Image.BICUBIC); x=1-(1-x)*(1-.55*np.asarray(g,np.float32)/255)
    for c,w in ((144,9),(312,9),(456,9),(516,6)): x=x+(np.array([1,.96,.88])-x)*max(0,1-abs(f-c)/w)**1.6*.9
    x+=np.random.default_rng(f).normal(0,.011,(H//2,W//2,1)).repeat(2,0).repeat(2,1); return Image.fromarray((np.clip(x,0,1)*255).astype('u1'))
def audio(path):
    sr=48000; n=int(END/FPS*sr); t=np.arange(n)/sr; r=np.random.default_rng(3)
    bp=lambda x,lo,hi: sosfilt(butter(2,[lo,hi],'band',fs=sr,output='sos'),x,axis=0); lp=lambda x,c: sosfilt(butter(2,c,fs=sr,output='sos'),x,axis=0); env=lambda xs,ys: np.interp(t,xs,ys)[:,None]
    mix=np.zeros((n,2)); no=r.normal(0,1,(n,2))
    def pad(fr,a,b,g):
        nonlocal mix
        for i,q in enumerate(fr):
            for d in (-.35,0,.4):
                w=np.sin(2*np.pi*(q+d)*t+i*1.3+d*9)+.35*np.sin(4*np.pi*(q+d)*t+i); p=.5+.35*np.sin(i*2.1+d*5)
                mix+=g*w[:,None]*np.array([1-p,p])*env([a,a+1.6,b-1.2,b+.8],[0,1,1,0])
    pad([55,82.4,110,164.8,196],0,6,.030); pad([43.65,87.3,130.8,164.8,220],5.4,12.8,.030); pad([65.4,98,196,246.9,329.6],12.2,19,.034); pad([55,110,164.8,220,277.2],18.6,24,.034)
    mix+=.5*bp(no,120,900)*env([0,.6,2,5.6,6.1,7.5],[.10,.10,.04,.62,.75,0]); mix+=.28*lp(no,140)*env([0,6,9,12.5,13.5,24],[.8,1.4,1.6,1.4,.5,.4])
    def hit(at,g=1,f0=95):
        m=t>=at; q=t[m]-at; w=np.sin(2*np.pi*(34*q+(f0-34)*.09*(1-np.exp(-q/.09))))*np.exp(-q/.75); mix[m]+=g*.55*w[:,None]; mix[m]+=g*.16*lp(no[:m.sum()],900)*np.exp(-q/.12)[:,None]
    for at,g in ((0.02,.8),(6,1.1),(13,1.2),(17.3,1),(19,1),(21.6,1.1)): hit(at,g)
    # hielo pasando y chasquidos
    for at in np.r_[r.uniform(8.0,11.6,16)]:
        L=int(.5*sr); i=int(at*sr); q=np.arange(L)/sr; p=r.random(); e=np.exp(-((q-.22)/.075)**2); mix[i:i+L]+=.20*r.uniform(.4,1)*bp(no[i:i+L],300,2400)*e[:,None]*np.array([1-p,p])
    for at in r.uniform(8.6,11.3,34):
        L=int(.25*sr); i=int(at*sr); q=np.arange(L)/sr; p=r.random(); fq=r.uniform(1800,5200); mix[i:i+L]+=(.035*r.random()*np.sin(2*np.pi*fq*q)*np.exp(-q/.045))[:,None]*np.array([1-p,p])
    # eco
    for d,g in ((.11,.22),(.23,.16),(.41,.11),(.67,.07)): k=int(d*sr); mix[k:]+=g*mix[:-k][:,::-1]
    mix*=env([0,.03,23.1,24],[0,1,1,0]); mix=np.tanh(mix/np.percentile(np.abs(mix),99.7)*.8)*.9; wavfile.write(path,sr,(mix*32767).astype('i2'))
if __name__=='__main__':
    D,out=sys.argv[1:3]
    if len(sys.argv)>3:
        for f in map(int,sys.argv[4].split(',')): over(grade(f'{D}/f{f:04d}.jpg',f),f).resize((540,960)).save(f'{out}/s{f:04d}.jpg')
        sys.exit()
    from multiprocessing import Pool
    audio(out+'.wav')
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',out+'.wav','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-af','loudnorm=I=-15:TP=-1.5','-ar','48000','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    global job
    def job(f): return over(grade(f'{D}/f{f:04d}.jpg',f),f).tobytes()
    with Pool(3) as p:
        for b in p.imap(job,range(END),chunksize=4): ff.stdin.write(b)
    ff.stdin.close(); sys.exit(ff.wait())
