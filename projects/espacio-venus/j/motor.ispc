// Motor propio: nubes volumétricas, planeta, fluido, metal líquido y sonda. Todo por CPU (AVX2).
typedef float<3> v3; typedef uniform float<3> u3;
static uniform const int N=128;
inline float ex(float x){return exp(clamp(x,-60.0f,20.0f));}
inline float pw(float x,float y){return ex(y*log(max(x,1e-5f)));}
inline float dot3(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline float len(v3 a){return sqrt(dot3(a,a));}
inline v3 nrm(v3 a){return a*(1.0f/max(1e-9f,len(a)));}
inline float sat(float x){return clamp(x,0.0f,1.0f);}
inline float mixf(float a,float b,float t){return a+(b-a)*t;}
inline v3 mix3(v3 a,v3 b,float t){return a+(b-a)*t;}
inline float ss(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*(3-2*t);}
inline v3 V(float x,float y,float z){v3 r={x,y,z};return r;}
inline float tex(const uniform float T[],v3 p){ // 128^3 periódica, coord en celdas
  float fx=floor(p.x),fy=floor(p.y),fz=floor(p.z); float a=p.x-fx,b=p.y-fy,c=p.z-fz;
  int x=((int)fx)&127,y=((int)fy)&127,z=((int)fz)&127; int x1=(x+1)&127,y1=((y+1)&127)*N,z1=((z+1)&127)*N*N; y*=N; z*=N*N;
  #pragma ignore warning(perf)
  float c00=mixf(T[z+y+x],T[z+y+x1],a),c10=mixf(T[z+y1+x],T[z+y1+x1],a),c01=mixf(T[z1+y+x],T[z1+y+x1],a),c11=mixf(T[z1+y1+x],T[z1+y1+x1],a);
  return mixf(mixf(c00,c10,b),mixf(c01,c11,b),c);
}
inline float hash(int x,int y,int f){unsigned int n=x*374761393+y*668265263+f*1274126177;n=(n^(n>>13))*1274126177;return ((n^(n>>16))&0xffffff)/16777216.0f;}
struct Cam{uniform float pos[3],r[3],u[3],f[3];uniform float tan_;};
inline v3 ray(const uniform Cam &c,float px,float py,uniform int w,uniform int h){
  float sx=(2*px/w-1)*c.tan_*w/h; float sy=(1-2*py/h)*c.tan_;
  return nrm(V(c.f[0]+c.r[0]*sx+c.u[0]*sy,c.f[1]+c.r[1]*sx+c.u[1]*sy,c.f[2]+c.r[2]*sx+c.u[2]*sy));}
// ---------- NUBES. y = altitud (km sobre 1 bar)
static uniform const float LB[3]={0,-40,-98},LT[3]={26,-13,-50},LC[3]={.50,.50,.47},LD[3]={.55,.6,.75},LS[3]={3.1,2.7,3.6};
static uniform float CX,CZ,CR;
inline float dens(const uniform float A[],const uniform float B[],v3 p,uniform float t,uniform bool fine){
  float d=0; int i=-1; cif(p.y>LB[0]&&p.y<LT[0])i=0; else cif(p.y>LB[1]&&p.y<LT[1])i=1; else cif(p.y>LB[2]&&p.y<LT[2])i=2;
  cif(i>=0){
    #pragma ignore warning(perf)
    float b=LB[i],tp=LT[i],s=LS[i],cv=LC[i],dn=LD[i]; float h=(p.y-b)/(tp-b);
    v3 q=V(p.x+t*.5f+i*37,p.y*1.15f+i*50,p.z+i*91)*s;
    float m=tex(A,V(q.x*.21f+11,i*31+7.5f,q.z*.21f+5));                       // torres grandes
    float n=.68f*tex(A,q)+.32f*tex(A,V(q.z*2.17f+9,q.y*2.17f,q.x*2.17f+40));
    float topv=.12f+1.12f*m; float prof=ss(0,.10,h)*(1-ss(topv*.55f,topv,h));
    float c=n*.62f+m*.38f; float dx=p.x-CX,dz=p.z-CZ; float hole=1-ss(CR*.45f,CR*1.9f,sqrt(dx*dx+dz*dz)+(n-.5f)*CR*1.1f); d=sat((c-hole*.55f-(1-cv*(.55f+.75f*prof)))*5.2f)*prof;
    cif(d>.001f && fine){v3 e=q*4.9f; float w=.52f*tex(B,V(e.x+t*2,e.y,e.z))+.30f*tex(B,V(e.y*2.3f,e.z*2.3f,e.x*2.3f))+.18f*tex(B,V(e.z*5.1f,e.x*5.1f,e.y*5.1f)); d=sat((d-(1-w)*.62f*(1-d*.45f))*1.9f);}
    d*=dn;}
  return d;}
export void nubes(uniform int w,uniform int h,uniform int y0,uniform int y1,const uniform Cam &c,const uniform float A[],const uniform float B[],uniform float t,uniform int fr,uniform float cx,uniform float cz,uniform float cr,const uniform float L[],uniform float out[]){
  // L: [x,y,z,I]*3 relámpagos
  uniform float cy=c.pos[1]; CX=cx;CZ=cz;CR=cr; const uniform float SX=.60,SY=.42,SZ=.68; 
  foreach_tiled(y=y0...y1,x=0...w){
    v3 d=ray(c,x+.5f,y+.5f,w,h); v3 o=V(c.pos[0],c.pos[1],c.pos[2]); float T=1; v3 C=V(0,0,0);
    float mu=d.x*SX+d.y*SY+d.z*SZ; float g=.72f,g2=-.18f;
    float ph=.62f*(1-g*g)/pw(1+g*g-2*g*mu,1.5f)*.5f+.55f*(1-g2*g2)/pw(1+g2*g2-2*g2*mu,1.5f);
    float s=.05f+hash(x,y,fr)*.11f; 
    for(uniform int i=0;i<330;i++){
      if(T<.012f||s>420) break;
      v3 p=o+d*s; float ds=max(.10f,s*.0105f);
      if((p.y>LT[0]&&d.y>0)) break;
      // hueco sin nubes: salto
      bool gap=(p.y>LT[0])||(p.y<LB[0]&&p.y>LT[1])||(p.y<LB[1]&&p.y>LT[2])||p.y<LB[2];
      if(gap) ds=max(ds,.55f);
      float depth=sat((26-p.y)/150); // 0 arriba, 1 abajo
      float sun=ex(-max(0.0f,-p.y)*.022f)*1.0f;
      v3 haze=mix3(mix3(V(.80,.66,.47),V(.60,.27,.08),ss(.12,.40,depth)),mix3(V(.085,.105,.15),V(.030,.016,.022),ss(.72,.95,depth)),ss(.44,.60,depth));
      float hz=.0011f+.0030f*ss(.05,.5,depth)+.006f*ss(.75,1,depth); hz*=1-ss(26,60,p.y);
      float de=dens(A,B,p,t,true);
      v3 em=V(0,0,0);
      cif(de>.002f){
        float od=0,ls=.7f; v3 q=p; for(uniform int k=0;k<5;k++){q=q+V(SX,SY,SZ)*ls; od+=dens(A,B,q,t,false)*ls; ls*=1.75f;}
        float be=ex(-od*1.7f)+.26f*ex(-od*.42f)+.05f*ex(-od*.08f); float pw=1-.55f*ex(-de*7);
        v3 al=mix3(mix3(V(1.0,.85,.70),V(.86,.52,.27),ss(-6,-15,p.y)),V(.60,.66,.76),ss(-44,-54,p.y));
        v3 sc=mix3(V(1.0,.86,.66),mix3(V(1.0,.52,.20),V(.62,.66,.78),ss(-44,-56,p.y)),ss(0,-30,p.y))*sun*1.55f; 
        v3 am=mix3(mix3(haze*.55f,V(.27,.33,.46),ss(-2,14,p.y)*.8f),V(.25,.32,.44),ss(-44,-56,p.y))*(.55f+.45f*ss(LB[2],LT[0],p.y))*.50f*(1-.62f*ss(-58,-90,p.y));
        em=al*(sc*(be*ph*pw)+am);}
      for(uniform int k=0;k<3;k++){cif(L[k*4+3]>0){v3 dl=p-V(L[k*4],L[k*4+1],L[k*4+2]); float r2=dot3(dl,dl); float I=L[k*4+3]*(1/(r2+5))*ex(-sqrt(r2)*.055f); em=em+V(.62,.74,1.0)*(I*(.25f+de*3));}}
      float sig=(de*3.0f+hz); float a=1-ex(-sig*ds); float f=de*3.0f/max(1e-6f,sig);
      haze=haze*(1-.5f*ss(-58,-90,p.y)); v3 hc=haze*(.10f+.72f*sun*(.55f+.45f*ph)); C=C+(em*f+hc*(1-f)+em*(1-f)*.25f)*(a*T); T*=1-a; s+=ds;}
    // fondo: cielo negro/limbo arriba, bruma abajo
    float up=d.y; v3 bg=V(0,0,0); uniform float alt=clamp(cy/70,0.0f,1.0f);
    cif(o.y+d.y*200>0){float lim=ex(-abs(up)*14); bg=V(.75,.62,.46)*lim*.5f+V(.05,.07,.12)*ex(-max(0.0f,up)*4)*(1-alt*.5f); float hs=hash(x/2,y/2,7); bg=bg+V(1,1,1)*(hs>.9993f?.35f*alt:0.0f);
      float sd=mu; bg=bg+V(1,.93,.8)*(pw(sat(sd),900)*6+pw(sat(sd),40)*.25f);}
    else {float dd=sat((26-cy)/150);bg=mix3(V(.50,.30,.13),V(.018,.016,.024),ss(.1,.65,dd))*.5f;}
    C=C+bg*T; uniform int k3; int k=(y*w+x)*3; out[k]=C.x; out[k+1]=C.y; out[k+2]=C.z;}}
// ---------- PLANETA (radio 71.492 = miles de km)
export void planeta(uniform int w,uniform int h,uniform int y0,uniform int y1,const uniform Cam &c,const uniform float M[],uniform int mw,uniform int mh,const uniform float A[],const uniform float B[],uniform float rot,uniform float near_,uniform float t,uniform float out[]){
  const uniform float R=71.492,SX=-.55,SY=.30,SZ=-.78; uniform float fl=1/.935;
  foreach_tiled(y=y0...y1,x=0...w){ v3 acc=V(0,0,0);
   for(uniform int s=0;s<4;s++){
    v3 d=ray(c,x+.25f+.5f*(s&1),y+.25f+.5f*(s>>1),w,h); v3 o=V(c.pos[0],c.pos[1],c.pos[2]);
    v3 oo=V(o.x,o.y*fl,o.z),dd=V(d.x,d.y*fl,d.z); float a=dot3(dd,dd); float b=dot3(oo,dd); float q=b*b-a*(dot3(oo,oo)-R*R); v3 C=V(0,0,0);
    cif(q>0&&b<0){float tt=(-b-sqrt(q))/a; v3 n=(oo+dd*tt)*(1/R); float lat=asin(clamp(n.y,-1.0f,1.0f)),lon=atan2(n.x,-n.z)+rot;
      float u=lon/6.2831853f+.5f,v=.5f-lat/3.14159265f; 
      float n1=tex(A,V(n.x*150+t*.15f,n.y*420,n.z*150)),n2=tex(A,V(n.x*620,n.y*1300,n.z*620+t*.3f)),n3=tex(B,V(n.x*1900,n.y*3000,n.z*1900));
      u+=near_*((n1-.5f)*.0022f+(n2-.5f)*.0009f); v+=near_*((tex(A,V(n.z*170+30,n.y*300,n.x*170))-.5f)*.0022f+(n3-.5f)*.0005f);
      u=u-floor(u); float fx=u*mw-.5f,fy=clamp(v*mh-.5f,0.0f,mh-1.001f); int ix=(int)floor(fx),iy=(int)fy; float ax=fx-ix,ay=fy-iy; ix=(ix+mw)%mw; int ix1=(ix+1)%mw,iy1=min(iy+1,mh-1); v3 col;
      #pragma ignore warning(perf)
      {int p00=(iy*mw+ix)*3,p10=(iy*mw+ix1)*3,p01=(iy1*mw+ix)*3,p11=(iy1*mw+ix1)*3;
      col.x=mixf(mixf(M[p00],M[p10],ax),mixf(M[p01],M[p11],ax),ay); col.y=mixf(mixf(M[p00+1],M[p10+1],ax),mixf(M[p01+1],M[p11+1],ax),ay); col.z=mixf(mixf(M[p00+2],M[p10+2],ax),mixf(M[p01+2],M[p11+2],ax),ay);}
      float rel=near_*((n2-.5f)*.20f+(n3-.5f)*.42f+(n1-.5f)*.10f+(tex(B,V(n.x*5200,n.y*7000,n.z*5200))-.5f)*.35f*near_); col=col*(1+rel);
      v3 nn=nrm(V(n.x,n.y*fl,n.z)); float nl=nn.x*SX+nn.y*SY+nn.z*SZ+rel*.10f; float vz=sat(-dot3(nn,d)); float li=ss(-.06,.9,nl)*1.15f; li=li*pw(vz,.32f);
      C=col*li*1.55f; float rim=pw(1-vz,4.5f)*ss(-.1,.5,nl); C=C+V(.55,.52,.50)*rim*.5f;}
    else {float ha=hash((int)floor((atan2(d.x,d.z)+9)*520),(int)floor((d.y+2)*520),3); float st=ha>.9982f?pw((ha-.9982f)/.0018f,3)*1.1f:0.0f; C=V(st,st,st*1.05f);
      float bb=-b/sqrt(a); float ds=sqrt(max(0.0f,dot3(oo,oo)-bb*bb))-R; C=C+V(.50,.46,.46)*(b<0?ex(-ds*1.6f)*.16f:0.0f);}
    acc=acc+C;}
   int k=(y*w+x)*3; out[k]=acc.x*.25f; out[k+1]=acc.y*.25f; out[k+2]=acc.z*.25f;}}
// ---------- FLUIDO profundo / NÚCLEO: cortinas que se abren al caer. modo 0 = hidrógeno fluido, 1 = núcleo
export void fluido(uniform int w,uniform int h,uniform int y0,uniform int y1,const uniform Cam &c,const uniform float A[],const uniform float B[],uniform float t,uniform float k01,uniform float modo,uniform int fr,uniform float out[]){
  foreach_tiled(y=y0...y1,x=0...w){ v3 d=ray(c,x+.5f,y+.5f,w,h),o=V(c.pos[0],c.pos[1],c.pos[2]); float T=1; v3 C=V(0,0,0); float s=.15f+hash(x,y,fr)*.25f;
    float ax=sat(-d.y); // hacia abajo = centro
    for(uniform int i=0;i<90;i++){ if(T<.012f) break; v3 p=o+d*s; float ds=.16f+s*.030f;
      v3 q=V(p.x*3.2f,p.y*1.25f,p.z*3.2f); float w1=tex(A,V(q.x*.5f+t*.6f,q.y*.5f,q.z*.5f)),w2=tex(A,V(q.z*.5f+50,q.y*.5f+t*.5f,q.x*.5f+20));
      v3 e=V(q.x+w1*26,q.y+w2*20+t,q.z+w2*26); float n=.62f*tex(A,e)+.26f*tex(A,V(e.z*2.3f,e.y*2.1f,e.x*2.3f))+.12f*tex(B,V(e.x*4,e.y*3,e.z*4));
      float rid=1-abs(2*n-1); rid=rid*rid*rid; float rad=sqrt(p.x*p.x+p.z*p.z); float open=ss(.5,3.2,rad); float de=sat((n-.44f)*3.2f)*(.12f+.88f*open);
      float heat=sat(rid*rid*.95f+.18f*w2);
      v3 e0=mix3(V(.20,.055,.012),V(1.6,.62,.13),heat*heat); v3 e1=mix3(mix3(V(.16,.04,.010),V(.045,.055,.10),ss(.25,.8,k01)),mix3(V(2.4,1.2,.42),V(1.9,2.05,2.5),ss(.25,.8,k01)),heat*heat*(1.6f-.6f*heat));
      v3 em=mix3(e0*(.13f+1.15f*k01),e1*(.60f+.25f*k01),modo); em=em*(.45f+.9f*ss(-.2,1,-d.y));
      float sig=de*.62f+.022f+.02f*modo; float a=1-ex(-sig*ds); C=C+em*(a*T); T*=1-a; s+=ds;}
    v3 bg=mix3(V(.05,.014,.004)*(1+k01)+V(1.1,.42,.10)*(pw(ax,7)*(.10f+k01)),mix3(V(.30,.09,.02),V(.16,.19,.30),ss(.25,.8,k01))+mix3(V(5.0,3.2,1.6),V(4.2,4.4,5.0),ss(.25,.8,k01))*(pw(ax,14-6*k01)*(.35f+1.5f*k01)),modo);
    C=C+bg*T; int k=(y*w+x)*3; out[k]=C.x; out[k+1]=C.y; out[k+2]=C.z;}}
// ---------- HIDRÓGENO METÁLICO: pliegues de metal líquido alrededor de la caída
inline float msdf(const uniform float A[],v3 p,uniform float t){
  float r=sqrt(p.x*p.x+p.z*p.z),an=atan2(p.z,p.x);
  float n=tex(A,V(p.x*3.4f+t*1.1f,p.y*1.9f,p.z*3.4f))*1.5f+tex(A,V(p.z*7.5f+20,p.y*4.6f-t*2,p.x*7.5f))*.50f;
  return (3.55f-r-1.9f*(n-.55f)-.35f*sin(p.y*.55f+an*2+t*.6f))*.42f;}
inline v3 menv(v3 d,uniform float k01){ float u=d.y; v3 e=mix3(V(.05,.030,.026),V(.30,.20,.15),ss(-.2,.9,u)); 
  e=e+V(2.6,1.15,.36)*(pw(sat(-u),7)*(.5f+.7f*k01)); float b=ss(.55,.95,sin(d.x*5+d.y*3)*.5f+.5f); e=e+V(.62,.74,1.0)*(b*.75f*ss(-.6,.6,u)); return e;}
export void metal(uniform int w,uniform int h,uniform int y0,uniform int y1,const uniform Cam &c,const uniform float A[],uniform float t,uniform float k01,uniform float out[]){
  foreach_tiled(y=y0...y1,x=0...w){ v3 acc=V(0,0,0); for(uniform int s2=0;s2<2;s2++){
    v3 d=ray(c,x+.25f+.5f*s2,y+.25f+.5f*s2,w,h),o=V(c.pos[0],c.pos[1],c.pos[2]); float s=.05f; 
    for(uniform int i=0;i<90;i++){v3 p=o+d*s; float e=msdf(A,p,t); if(e<.0025f*s||s>60) break; s+=max(e,.004f);}
    v3 bg=mix3(V(.16,.24,.46),V(1.25,.62,.24),ss(.80,1,k01))*(.45f+.8f*k01); v3 C=bg;   // plata azulada; al final asoma el fuego del núcleo
    cif(s<60){v3 p=o+d*s; float e=.03f+.004f*s; float f0=msdf(A,p,t); v3 n=nrm(V(msdf(A,p+V(e,0,0),t)-f0,msdf(A,p+V(0,e,0),t)-f0,msdf(A,p+V(0,0,e),t)-f0)); float nd=-dot3(n,d); v3 r=d+n*(2*nd);
      float fr=.62f+.38f*pw(1-sat(nd),4); v3 col=menv(r,k01)*V(1.0,.93,.86)*fr; v3 r2=nrm(r+V(.25,.1,-.2)); col=col*.7f+menv(r2,k01)*V(1,.9,.8)*.3f;
      float ao=sat(msdf(A,p+n*.5f,t)*2.6f+.25f); col=col*ao; float L=dot3(col,V(.30,.55,.15)); v3 pl=mix3(V(.035,.060,.13)+V(.62,.74,1.0)*L*1.05f,V(1.05,1.0,.96)*L*1.15f,ss(.45,1.5,L)); col=mix3(pl,col,.10f+.65f*ss(.84,1,k01)); C=mix3(bg,col,ex(-s*.045f));}
    acc=acc+C*.5f;}
    int k=(y*w+x)*3; out[k]=acc.x; out[k+1]=acc.y; out[k+2]=acc.z;}}
// ---------- SONDA Galileo (metros). out RGBA
inline float smin(float a,float b,float k){float h=max(k-abs(a-b),0.0f)/k;return min(a,b)-h*h*k*.25f;}
inline float sonda(v3 p,varying int &m){
  v3 q=V(p.x,p.y*1.12f,p.z); float d=len(q)-.36f; m=0; float r=sqrt(p.x*p.x+p.z*p.z); float an=atan2(p.z,p.x);
  float ring=max(abs(p.y)-.035f,r-.42f); if(ring<d){d=ring;m=1;}
  float a6=an*8/6.2831853f; a6=(a6-round(a6))*6.2831853f/8; v3 bx=V(r*cos(a6)-.38f,p.y-.10f,r*sin(a6)); float b=max(max(abs(bx.x)-.05f,abs(bx.y)-.06f),abs(bx.z)-.055f); if(b<d){d=b;m=2;}
  float top=max(abs(p.y-.37f)-.06f,r-.12f); if(top<d){d=top;m=1;}
  // paracaídas
  v3 pc=V(p.x,p.y-5.1f,p.z); float rr=sqrt(pc.x*pc.x+pc.z*pc.z); float R=1.62f*(1+.035f*sin(an*12)); v3 pe=V(pc.x,pc.y*1.5f,pc.z); float sh=abs(len(pe)-R)-.018f; sh=max(sh,-pc.y-.05f); sh=max(sh,.17f-rr); if(sh*.6f<d){d=sh*.6f;m=3;}
  float l12=an*12/6.2831853f; l12=(l12-round(l12))*6.2831853f/12; float yy=sat((p.y-.43f)/4.6f); float ld=len(V(r*cos(l12)-yy*1.6f,0,r*sin(l12)))-.010f; ld=max(ld,max(.43f-p.y,p.y-5.05f)); if(ld*.8f<d){d=ld*.8f;m=4;}
  return d;}
export void probe(uniform int w,uniform int h,uniform int y0,uniform int y1,const uniform Cam &c,const uniform float px[],const uniform float ax[],const uniform float A[],const uniform float B[],uniform float out[]){
  // px: posición; ax: matriz 3x3 mundo->local
  foreach_tiled(y=y0...y1,x=0...w){ float r0=0,r1=0,r2=0,al=0; for(uniform int sm=0;sm<4;sm++){
    v3 d=ray(c,x+.25f+.5f*(sm&1),y+.25f+.5f*(sm>>1),w,h); v3 oc=V(c.pos[0]-px[0],c.pos[1]-px[1],c.pos[2]-px[2]);
    v3 o=V(dot3(oc,V(ax[0],ax[1],ax[2])),dot3(oc,V(ax[3],ax[4],ax[5])),dot3(oc,V(ax[6],ax[7],ax[8]))); v3 e=V(dot3(d,V(ax[0],ax[1],ax[2])),dot3(d,V(ax[3],ax[4],ax[5])),dot3(d,V(ax[6],ax[7],ax[8])));
    v3 ce=V(-o.x,3-o.y,-o.z); float b=dot3(ce,e); if(dot3(ce,ce)-b*b>16||b<0) continue;
    float s=max(.05f,b-5); int m=0; bool hit=false; for(uniform int i=0;i<160;i++){float dd=sonda(o+e*s,m); if(dd<.0008f*s){hit=true;break;} s+=dd*.85f; if(s>b+6)break;}
    if(!hit) continue; v3 p=o+e*s; int mm; float h_=.004f; float f0=sonda(p,mm); v3 n=nrm(V(sonda(p+V(h_,0,0),mm)-f0,sonda(p+V(0,h_,0),mm)-f0,sonda(p+V(0,0,h_),mm)-f0));
    if(dot3(n,e)>0) n=n*-1.0f; float li=sat(n.y*.72f+n.x*.45f-n.z*.3f)*1.1f+.20f+.12f*n.y; float g=tex(B,p*46)*.35f+.8f; v3 col=m==0?V(.60,.47,.25):m==1?V(.42,.42,.43):m==2?V(.13,.13,.14):m==3?V(.80,.74,.66):V(.5,.48,.44);
    if(m==3){float an=atan2(p.z,p.x)*12/6.2831853f; float st=an-floor(an); col=col*(((int)floor(an)&3)==0?.62f:1.0f)*(.78f+.22f*ss(0,.07,min(st,1-st))); float hy=(p.y-5.1f)*7; hy=hy-floor(hy); col=col*(.8f+.2f*ss(0,.12,min(hy,1-hy))); li=li*.8f+.22f;}
    v3 rf=e+n*(-2*dot3(n,e)); float sp=m<2?pw(sat(rf.y*.72f+rf.x*.45f-rf.z*.3f),22)*.9f:0.0f; col=col*(li*g)+V(1,.8,.55)*sp; r0+=col.x*.25f; r1+=col.y*.25f; r2+=col.z*.25f; al+=.25f;}
    int k=(y*w+x)*4; out[k]=r0; out[k+1]=r1; out[k+2]=r2; out[k+3]=al;}}

// ---------- Venera 13: esfera presurizada sobre anillo de aterrizaje, disco de frenado y antena. Unidades: metros, origen en el suelo.
inline float cap(v3 p,v3 a,v3 b,float r){ v3 pa=p-a; v3 ba=b-a; float h=sat(dot3(pa,ba)/dot3(ba,ba)); return len(pa-ba*h)-r; }
inline float venera13(v3 p,varying int &m){
  float r=sqrt(p.x*p.x+p.z*p.z); float an=atan2(p.z,p.x);
  float d=len(p-V(0,1.18f,0))-.62f; m=0;                                              // esfera
  float bd=len(V(r-.62f,p.y-1.18f,0))-.045f; if(bd<d){d=bd;m=3;}                     // cinta dorada del ecuador
  float tor=len(V(r-.92f,p.y-.20f,0))-.20f; tor=max(tor,-(len(V(r-.92f,p.y-.20f,0))-.13f)); tor=max(tor,-.02f-p.y+.02f); if(tor<d){d=tor;m=1;}   // anillo de aterrizaje
  float a6=an*6/6.2831853f; a6=(a6-round(a6))*6.2831853f/6; v3 q=V(r*cos(a6),p.y,r*sin(a6));
  float st=cap(q,V(.88f,.30f,0),V(.42f,.80f,0),.045f); if(st<d){d=st;m=1;}           // patas
  float nk=max(abs(p.y-1.88f)-.14f,r-.24f); if(nk<d){d=nk;m=1;}                        // cuello
  float dy=p.y-2.06f+.10f*sat(r/1.05f); float ds=max(abs(dy)-.025f,r-1.05f); ds=ds-.01f; if(ds<d){d=ds;m=2;}  // disco de frenado
  float ant=max(abs(p.y-2.32f)-.22f,r-.10f); if(ant<d){d=ant;m=1;}
  float tp=len(p-V(0,2.56f,0))-.12f; if(tp<d){d=tp;m=0;}
  float a12=an*24/6.2831853f; a12=(a12-round(a12))*6.2831853f/24; float rib=max(abs(r*sin(a12))-.012f,max(abs(dy-.03f)-.012f,max(r-1.0f,.28f-r))); if(rib<d){d=rib;m=1;}  // costillas del disco
  return d;}
export void venera(uniform int w,uniform int h,uniform int y0,uniform int y1,const uniform Cam &c,const uniform float px[],const uniform float ax[],const uniform float A[],uniform float heat,uniform float chr,uniform float t,uniform float out[]){
  foreach_tiled(y=y0...y1,x=0...w){ float r0=0,r1=0,r2=0,al=0,em=0; for(uniform int sm=0;sm<4;sm++){
    v3 d=ray(c,x+.25f+.5f*(sm&1),y+.25f+.5f*(sm>>1),w,h); v3 oc=V(c.pos[0]-px[0],c.pos[1]-px[1],c.pos[2]-px[2]);
    v3 o=V(dot3(oc,V(ax[0],ax[1],ax[2])),dot3(oc,V(ax[3],ax[4],ax[5])),dot3(oc,V(ax[6],ax[7],ax[8]))); v3 e=V(dot3(d,V(ax[0],ax[1],ax[2])),dot3(d,V(ax[3],ax[4],ax[5])),dot3(d,V(ax[6],ax[7],ax[8])));
    v3 ce=V(-o.x,1.3f-o.y,-o.z); float b=dot3(ce,e); if(dot3(ce,ce)-b*b>3.6f||b<0) continue;
    float s=max(.05f,b-2.5f); int m=0; bool hit=false; for(uniform int i=0;i<180;i++){float dd=venera13(o+e*s,m); if(dd<.0005f*s){hit=true;break;} s+=dd*.8f; if(s>b+3)break;}
    if(!hit) continue; v3 p=o+e*s; int mm; float h_=.003f; float f0=venera13(p,mm); v3 n=nrm(V(venera13(p+V(h_,0,0),mm)-f0,venera13(p+V(0,h_,0),mm)-f0,venera13(p+V(0,0,h_),mm)-f0));
    if(dot3(n,e)>0) n=n*-1.0f;
    float ao=sat(venera13(p+n*.08f,mm)/.08f)*.6f+.4f; ao*=.55f+.45f*sat(p.y/.6f+.3f);
    float li=(.50f+.42f*n.y+.18f*n.x)*ao;   // luz difusa del cielo de Venus
    float g1=tex(A,p*9); float g2=tex(A,p*31+V(7,3,1));
    v3 col=m==0?V(.78,.76,.72):m==1?V(.46,.46,.47):m==2?V(.62,.60,.56):V(.85,.62,.22);
    if(m==0){ float pan=sin(atan2(p.z,p.x)*8)*sin((p.y-1.18f)*16); col=col*(.92f+.08f*ss(-.1,.1,pan)); }   // paneles del aislante
    col=col*(.85f+.3f*g1);
    // carbonizado: manchas negras que avanzan desde abajo
    float cz=sat(chr*1.6f-p.y*.35f+(g1-.5f)*.9f+(g2-.5f)*.4f); col=mix3(col,V(.045,.038,.034)*(.7f+.6f*g2),ss(.15,.75,cz));
    v3 rf=e+n*(-2*dot3(n,e)); float sp=(m!=0?.45f:.25f)*pw(sat(rf.y*.8f+.3f),8)*(1-cz);
    v3 C=col*li*V(1.0,.80,.55)+V(1,.75,.45)*sp*.5f;
    // calor: incandescencia desde la base, con vetas
    float hz=heat*1.5f-p.y*.42f+(g1-.5f)*.7f+(g2-.5f)*.35f+.15f*sin(t*7+p.y*9+g2*6); float E=ss(.05,.95,hz)*heat;
    E*=.75f+.25f*sin(t*11+g1*13);
    v3 bb=mix3(mix3(V(.55,.04,.0),V(1.6,.45,.06),ss(.1,.55,E)),V(2.6,1.6,.7),ss(.6,1.0,E));
    C=C*(1-.55f*E)+bb*E*1.05f;
    r0+=C.x*.25f; r1+=C.y*.25f; r2+=C.z*.25f; al+=.25f; em+=E*.25f;}
    int k=(y*w+x)*5; out[k]=r0; out[k+1]=r1; out[k+2]=r2; out[k+3]=al; out[k+4]=em;}}
