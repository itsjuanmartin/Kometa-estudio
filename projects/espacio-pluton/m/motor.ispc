// Motor de Plutón (copia del de Mercurio: radio 1188 km, hielo de nitrógeno, neblina azul, canal de cielo): planeta desde fuera y suelo con cráteres, rocas, hielo y Sol. CPU (AVX2). Unidades: km.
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
static noinline float tex(const uniform float T[],v3 p){ // 128^3 periódica, coord en celdas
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

static uniform const int TN=4096; static uniform const float TL=160.0f;
// relieve repetible en pirámide de tamaños. T: niveles seguidos; OF: comienzo de cada nivel
static uniform const int OF[9]={0,16777216,20971520,22020096,22282240,22347776,22364160,22368256,22369280};
#pragma ignore warning(perf)
inline float mip(const uniform float T[],float u,float v,int l){   // u,v en fracción de cuadro
  int n=TN>>l; float x=u*n-.5f*(l>0?1:0)*(1-1.0f/(1<<l)); float y=v*n-.5f*(l>0?1:0)*(1-1.0f/(1<<l)); float fx=floor(x); float fy=floor(y); float a=x-fx; float b=y-fy; int m=n-1; int x0=((int)fx)&m; int y0=((int)fy)&m; int x1=(x0+1)&m; int y1=(y0+1)&m; int o=OF[l];
  return mixf(mixf(T[o+y0*n+x0],T[o+y0*n+x1],a),mixf(T[o+y1*n+x0],T[o+y1*n+x1],a),b);}
// interpolación suave (B-spline cuadrática) para que no se vean las aristas de la malla de cerca
inline float fino(const uniform float T[],float x,float y,uniform int bx,uniform int by){ float ix=floor(x+.5f); float iy=floor(y+.5f); float a=x-ix; float b=y-iy; uniform int m=TN-1; float r=0;
  float wx[3]; float wy[3]; wx[0]=.5f*(.5f-a)*(.5f-a); wx[1]=.75f-a*a; wx[2]=.5f*(.5f+a)*(.5f+a); wy[0]=.5f*(.5f-b)*(.5f-b); wy[1]=.75f-b*b; wy[2]=.5f*(.5f+b)*(.5f+b);
  int X0=((int)ix+bx-1)&m; int X1=((int)ix+bx)&m; int X2=((int)ix+bx+1)&m;
  for(uniform int j=0;j<3;j++){int Y=(((int)iy+by+j-1)&m)*TN; r+=wy[j]*(wx[0]*T[Y+X0]+wx[1]*T[Y+X1]+wx[2]*T[Y+X2]);} return r;}
struct Suelo{uniform float off[3][2],esc[3],amp[3],cr[3],sr[3];uniform float oy;uniform int ci[3][2];uniform float cf[3][2],cel[3],pied;uniform int oi[3][2];uniform float of[3][2];
  uniform float sun[3],sunI,amb,edge[4],edgeOn,lamp,hielo,hiB,sx,sz,sombra,polo,expo;};
inline float nivel(const uniform float T[],const uniform Suelo &S,uniform int i,float x,float z,float w,uniform int fi){
  float l=log(max(w*S.esc[i]*TN/TL,1.0f))*1.4427f; float X=x*S.cr[i]-z*S.sr[i]; float Z=x*S.sr[i]+z*S.cr[i]; float u=(X*S.esc[i]+S.off[i][0])/TL; float v=(Z*S.esc[i]+S.off[i][1])/TL; float h=0;
  cif(l<7.9f){int a=(int)l; float f=l-a; float h0; if(i<fi){cif(a==0) h0=fino(T,X*(S.esc[i]*TN/TL)+S.of[i][0],Z*(S.esc[i]*TN/TL)+S.of[i][1],S.oi[i][0],S.oi[i][1]); else h0=mip(T,u,v,a);} else h0=mip(T,u,v,a); cif(f>0) h0=mixf(h0,mip(T,u,v,min(a+1,8)),f); h=h0*S.amp[i]*(i==0?1:sat(7.9f-l));} return h;}
inline float roca(const uniform Suelo &S,uniform int i,float x,float z,varying float &id){
  float X=x/S.cel[i]+S.cf[i][0]; float Z=z/S.cel[i]+S.cf[i][1]; float fx=floor(X); float fz=floor(Z); int cx=((int)fx)+S.ci[i][0]; int cz=((int)fz)+S.ci[i][1]; float h=0; float k=hash(cx,cz,7);
  cif(k<S.pied){ float r=.07f+.30f*pw(hash(cx,cz,9),4.0f); float dx=X-fx-(r+hash(cx,cz,1)*(1-2*r)); float dz=Z-fz-(r+hash(cx,cz,2)*(1-2*r)); float an=hash(cx,cz,3)*3.14f; float c=cos(an); float s=sin(an); float u=(dx*c+dz*s)/r; float v=(dz*c-dx*s)/r*1.25f;
    float q=max(abs(u*.86f+v*.35f),max(abs(v*.92f-u*.22f),abs(u*.5f-v*.8f)))*.86f+sqrt(u*u+v*v)*.22f; cif(q<1){h=min(sqrt(1-q*q),.80f+.22f*u-.18f*v)*r*(.60f+.6f*hash(cx,cz,4))*(1-.25f*u); h=max(h-.05f*r,0.0f)*S.cel[i]; id=hash(cx,cz,5)+.01f;} }
  return h;}
static noinline float alto(const uniform float T[],const uniform Suelo &S,float x,float z,float w,varying float &id,uniform int fi){
  float h=nivel(T,S,0,x,z,w,2)+nivel(T,S,1,x,z,w,2)+nivel(T,S,2,x,z,w,fi); id=0; cif(w<S.cel[0]*.12f) h+=roca(S,0,x,z,id); cif(w<S.cel[1]*.12f) h+=roca(S,1,x,z,id); cif(w<S.cel[2]*.10f) h+=roca(S,2,x,z,id);
  return h-S.oy-(x*x+z*z)*(.5f/1188.0f);}
export void altura(const uniform float T[],const uniform Suelo &S,uniform float x,uniform float z,uniform float w,uniform float out[]){float id; float h=alto(T,S,x,z,w,id,2); out[0]=extract(h,0);}
inline float estrellas(v3 d,uniform float px){
  v3 a=V(abs(d.x),abs(d.y),abs(d.z)); float u,v; int f; cif(a.x>a.y&&a.x>a.z){u=d.y/a.x;v=d.z/a.x;f=d.x>0?1:2;} else cif(a.y>a.z){u=d.x/a.y;v=d.z/a.y;f=d.y>0?3:4;} else {u=d.x/a.z;v=d.y/a.z;f=d.z>0?5:6;}
  float o=0; for(uniform int k=0;k<2;k++){uniform float n=k==0?46.0f:120.0f; float X=u*n; float Y=v*n; int i=(int)floor(X); int j=(int)floor(Y); float h=hash(i+500,j+500,f+10*k); cif(h<(k==0?.10f:.20f)){float dx=X-i-(.2f+.6f*hash(i,j,f+31)); float dy=Y-j-(.2f+.6f*hash(i,j,f+57)); float r=sqrt(dx*dx+dy*dy)/(n*px); o+=ex(-r*r*1.5f)*(.05f+pw(hash(i,j,f+77),5.0f))*(k==0?2.4f:.8f);}} return o;}
inline v3 cielo(v3 d,v3 sn,uniform float I,uniform float px,uniform float rs,const uniform float A[]){
  float c=dot3(d,sn); float an=acos(clamp(c,-1.0f,1.0f)); v3 C=V(.85,.92,1.05)*estrellas(d,px)*sat(an*5-.25f);
  cif(I>0){float q=an/rs; v3 e=d-sn*c; v3 e1=nrm(V(sn.z,0,-sn.x)); float ph=atan2(e.y,dot3(e,e1)); float st=.55f+.9f*tex(A,V(ph*5.1f+40,q*.35f,3))*tex(A,V(ph*13+40,q*.2f,9)); 
    float cor=(.55f*ex(-(q-1)*1.15f)+.11f*ex(-(q-1)*.28f)+.02f*ex(-(q-1)*.07f))*st*2.0f; C=C+V(1.0,.86,.68)*(cor*.55f*I*(q>1?1:0)); float dk=ss(1+px/rs,1-px/rs,q); float mu=sqrt(max(0.0f,1-q*q)); C=mix3(C,V(1.0,.74+.14*mu,.36+.34*mu)*(I*(9+9*mu)*(.90f+.2f*tex(A,V(d.x*900,d.y*900,d.z*900)))),dk);}
  return C;}
export void suelo(uniform int w,uniform int h,uniform int y0,uniform int y1,const uniform Cam &c,const uniform float T[],const uniform float A[],const uniform Suelo &S,uniform float rs,uniform int spp,uniform float out[]){
  uniform float px=2*c.tan_/h; v3 sn=V(S.sun[0],S.sun[1],S.sun[2]);
  foreach_tiled(y=y0...y1,x=0...w){ v3 acc=V(0,0,0); float sk=0; for(uniform int s2=0;s2<spp;s2++){ uniform float jx=(s2+.5f)/spp; uniform float jy=(s2*.618f+.31f)-floor(s2*.618f+.31f);
    v3 d=ray(c,x+jx,y+jy,w,h); float s=.0004f; float s0=s; float id; bool hit=false; v3 C;
    uniform float top=3.4f-S.oy; cif(top<0){ s=d.y<0?top/d.y*.96f:1e6f; }   // por encima de todo: salto directo
    s0=s; cif(s<900) for(uniform int i=0;i<520;i++){ v3 p=d*s; float hg=alto(T,S,p.x,p.z,s*px,id,2); float dh=p.y-hg; if(dh<s*px*.35f){hit=true;break;} s0=s; s+=max(dh*(hg+S.oy<.22f?.62f:.30f),s*px*.8f); if(s>900||(d.y>0&&p.y>top+.5f+s*s*.0002f)) break; }
    cif(!hit){ C=cielo(d,sn,S.sunI,px,rs,A); sk+=1; }
    else { for(uniform int i=0;i<5;i++){float m=.5f*(s+s0); v3 p=d*m; if(p.y-alto(T,S,p.x,p.z,m*px,id,2)<s*px*.35f) s=m; else s0=m;}
      v3 p=d*s; float wv=max(s*px,1.0e-5f); float e=wv*1.1f; float i2; float h0=alto(T,S,p.x,p.z,wv,id,3); float hx=alto(T,S,p.x+e,p.z,wv,i2,3)-alto(T,S,p.x-e,p.z,wv,i2,3); float hz=alto(T,S,p.x,p.z+e,wv,i2,3)-alto(T,S,p.x,p.z-e,wv,i2,3); v3 n=nrm(V(-hx,2*e,-hz)); {float TX=(p.x/S.cel[0]+S.cf[0][0]+(S.ci[0][0]&31))*4; float TZ=(p.z/S.cel[0]+S.cf[0][1]+(S.ci[0][1]&31))*4; float g=sat(1-s*22)*(id>0?.45f:.36f); cif(g>0) n=nrm(n+V(tex(A,V(TX*27,TZ*27,h0*27000))-.5f+.6f*(tex(A,V(TX*53,TZ*53,9))-.5f),0,tex(A,V(TX*27,TZ*27,h0*27000+40))-.5f+.6f*(tex(A,V(TX*53,TZ*53,60))-.5f))*g);} float nv=sat(-dot3(n,d)); float nl=dot3(n,sn);
      // sombra proyectada
      float sh=1; cif(nl<=0) sh=0; else cif(S.sunI>0){ float t=wv*2.5f+1e-6f; v3 q0=p+n*(wv*1.2f); for(uniform int i=0;i<54;i++){v3 q=q0+sn*t; float dd=q.y-alto(T,S,q.x,q.z,max(wv,t*.004f),i2,2); sh=min(sh,.5f+dd/(t*.022f)); if(sh<=0||q.y>top+.3f) break; t+=max(dd*.7f,t*.10f+wv);} sh=ss(0,1,sh);}
      if(S.edgeOn>0){float g=p.x*S.edge[0]+p.z*S.edge[1]+(h0)*S.edge[3]-S.edge[2]; sh*=ss(-1,1,g/(S.edgeOn));}
      if(S.sombra>0){ // sombra del astronauta: cápsula + casco
        v3 q=V(S.sx,h0,S.sz)-V(p.x,h0,p.z); float hl=sqrt(sn.x*sn.x+sn.z*sn.z); float al=(q.x*sn.x+q.z*sn.z)/hl; float la=abs(q.x*sn.z-q.z*sn.x)/hl; float hh=al*sn.y/hl*1000-S.expo; float l0=(q.x*sn.z-q.z*sn.x)/hl*1000; float lx=abs(l0); float u1=clamp(hh,0.05f,.80f); float d1=sqrt((lx-.13f-.03f*(.8f-u1))*(lx-.13f-.03f*(.8f-u1))+(hh-u1)*(hh-u1))-.098f; float bx=max(lx-.17f,0.0f); float by=max(abs(hh-1.12f)-.24f,0.0f); float d2=sqrt(bx*bx+by*by)-.10f; float ta=sat((1.38f-hh)/.56f); float d3=sqrt((lx-.29f-.13f*ta)*(lx-.29f-.13f*ta)+(hh-1.38f+.56f*ta)*(hh-1.38f+.56f*ta))-.078f; float d4=sqrt(l0*l0+(hh-1.63f)*(hh-1.63f))-.185f; float den=-min(min(d1,d2),min(d3,d4)); sh*=1-S.sombra*ss(-.012f-.02f*sat(al*60),.012f+.02f*sat(al*60),den)*(al>0?1:0);}
      // materia
      float TX=(p.x/S.cel[0]+S.cf[0][0]+(S.ci[0][0]&31))*4; float TZ=(p.z/S.cel[0]+S.cf[0][1]+(S.ci[0][1]&31))*4;
      float X=p.x+S.off[0][0]; float Z=p.z+S.off[0][1]; float a1=tex(A,V(X*1.6f,Z*1.6f,5)); float a2=tex(A,V(X*.8f+9,Z*.8f,77)); float a3=tex(A,V(TX,TZ,30))*.6f+tex(A,V(TX*9,TZ*9,71))*.4f; 
      float dx=X-80; float dz=Z-80; float rr=sqrt(dx*dx+dz*dz); float an=atan2(dz,dx); float ray_=0;
      float al=.62f+.34f*(a1-.5f)+.55f*(a2-.5f)+.16f*(a3-.5f)+ray_; float gn=sat(1-s*30); cif(gn>0) al+=gn*(.30f*(tex(A,V(TX*37,TZ*37,15))-.5f)+.26f*(tex(A,V(TX*89,TZ*89,99))-.5f)); al*=.86f+.35f*sat(1-n.y)*(id>0?0:1); v3 tint=mix3(V(.80,.66,.52),V(.95,.90,.84),sat(a2*1.7f-.35f)); { float hm=ss(.10f,.55f,h0+S.oy); tint=mix3(tint,V(.50,.36,.27)*(.75f+.6f*a1),hm); } v3 alb=tint*al; if(id>0) alb=tint*(.40f+.32f*id+.30f*(a3-.5f));
      float ls=2*sat(nl)/(sat(nl)+nv+.08f); v3 L=V(1.0,.95,.87)*(S.sunI*sh*(.55f*ls+.75f*sat(nl)));
      L=L+V(.40,.55,1.0)*(S.amb*(.35f+.65f*n.y))+V(1.0,.80,.60)*(S.amb*.8f*sat(-nl*.6f+.4f)*S.sunI);
      float ld=max(s*1000,1.2f); float cone=ss(.88,.995,dot3(d,V(c.f[0],c.f[1]-.10f,c.f[2])))+.05f; float LA=S.lamp*cone/(1+ld*ld*.010f); L=L+V(.90,.96,1.0)*(LA*(.25f+.75f*nv));
      C=alb*L;
      if(S.hielo>0){ float hw=p.y+S.oy; float m=ss(S.hiB+.0012f,S.hiB-.0006f,h0+S.oy+(tex(A,V(TX*.25f,TZ*.25f,20))-.45f)*.0045f+(tex(A,V(TX,TZ,50))-.5f)*.0010f)*(id>0?0.0f:1.0f)*ss(.35,.8,n.y)*S.hielo*ss(0,.005,p.z-S.polo+(tex(A,V(TX*.5f,TZ*.5f,33))-.5f)*.016f); m=sat(m); cif(m>0){  float f1=tex(A,V(TX*1.0f,TZ*1.0f,11)); float f2=tex(A,V(TX*5+3,TZ*5,44)); float gr=ss(.10,.0,abs(f1-.5f)); 
          v3 nn=nrm(n+V(f2-.5f,0,tex(A,V(TX*5,TZ*5,90))-.5f)*.12f); float sp=pw(sat(-dot3(nn,d)),45)*.8f+pw(sat(-dot3(nrm(n+V(tex(A,V(TX*31,TZ*31,5))-.5f,0,tex(A,V(TX*31,TZ*31,64))-.5f)*2.6f),d)),420)*16; v3 ice=mix3(V(.36,.55,.68),V(.86,.95,1.0),sat(.10f+.75f*ss(.30,.75,f1)+.7f*gr+.5f*(f2-.5f))); v3 ci=ice*(L*.80f)+V(.03,.16,.30)*(LA*.30f+S.amb*1.5f)+V(.9,.97,1.0)*(sp*LA*.8f); C=mix3(C,ci,m);} }
      if(S.sunI>0&&S.lamp<=0) C=C+V(1,.8,.6)*0;
    }
    acc=acc+C;}
    int k=(y*w+x)*4; out[k]=acc.x/spp; out[k+1]=acc.y/spp; out[k+2]=acc.z/spp; out[k+3]=sk/spp;}}
// ---------- desde fuera (radio 2440)
export void planeta(uniform int w,uniform int h,uniform int y0,uniform int y1,const uniform Cam &c,const uniform float M[],uniform int mw,uniform int mh,const uniform float T[],const uniform float A[],const uniform float sun[3],uniform float rot,uniform float rs,uniform float out[]){
  uniform float px=2*c.tan_/h; v3 sn=V(sun[0],sun[1],sun[2]); uniform float R=1188;
  foreach_tiled(y=y0...y1,x=0...w){ v3 acc=V(0,0,0); for(uniform int s2=0;s2<4;s2++){
    v3 d=ray(c,x+.25f+.5f*(s2&1),y+.25f+.5f*(s2>>1),w,h); v3 o=V(c.pos[0],c.pos[1],c.pos[2])*(1/R); float b=dot3(o,d); float q=b*b-dot3(o,o)+1; v3 C;
    cif(q<0||b>0){ C=cielo(d,sn,1.0,px,rs,A); cif(b<0){ float ds=(sqrt(max(0.0f,dot3(o,o)-b*b))-1)*R; float fw=sat(dot3(d,sn)*.5f+.5f); float hz=ex(-ds/55)*(.55f+.45f*pw(sin(ds*.42f)*.5f+.5f,2.0f))*(.50f+1.6f*pw(fw,6.0f)); C=C+V(.30,.55,1.0)*hz*1.0f; } }
    else { float t=-b-sqrt(q); v3 n=o+d*t; float lo=atan2(n.x,-n.z)+rot; float la=asin(clamp(n.y,-1.0f,1.0f)); float u=lo/6.2831853f+.5f; float v=.5f-la/3.14159265f; u=u-floor(u);
      float X=u*mw; float Y=v*mh; float fx=floor(X); float fy=floor(Y); float a=X-fx; float b2=Y-fy; int x0=((int)fx)%mw; int x1=(x0+1)%mw; int yy=clamp((int)fy,1,mh-3); 
      v3 m00=V(M[(yy*mw+x0)*3],M[(yy*mw+x0)*3+1],M[(yy*mw+x0)*3+2]); v3 m10=V(M[(yy*mw+x1)*3],M[(yy*mw+x1)*3+1],M[(yy*mw+x1)*3+2]); v3 m01=V(M[((yy+1)*mw+x0)*3],M[((yy+1)*mw+x0)*3+1],M[((yy+1)*mw+x0)*3+2]); v3 m11=V(M[((yy+1)*mw+x1)*3],M[((yy+1)*mw+x1)*3+1],M[((yy+1)*mw+x1)*3+2]); v3 al=mix3(mix3(m00,m10,a),mix3(m01,m11,a),b2);
      // relieve: el del suelo, a dos tamaños
      float wv=t*R*px/max(.2f,-dot3(n,d)); v3 ea=nrm(V(-n.z,0,n.x)); v3 no=V(ea.y*n.z-ea.z*n.y,ea.z*n.x-ea.x*n.z,ea.x*n.y-ea.y*n.x); float gx=0; float gy=0; float cx=cos(la);
      for(uniform int k=0;k<2;k++){ uniform float sc=k==0?.21f:.93f; float U=n.x*R*sc/TL; float W_=n.y*R*sc/TL; float l=clamp(log(max(wv*sc*TN/TL,1.0f))*1.4427f,0.0f,7.9f); int li=(int)l; float e=(1<<li)*1.0f/TN; float am=(k==0?2.4f:1.6f)*sat(8-l)/(2*e*TL); gx+=(mip(T,U+e,W_,li)-mip(T,U-e,W_,li))*am; gy+=(mip(T,U,W_+e,li)-mip(T,U,W_-e,li))*am;}
      v3 nn=nrm(n-V(gx,gy,0)); float g0=dot3(n,sn); float nl=dot3(nn,sn)*ss(-.05,.06,g0); float nv=sat(-dot3(n,d)); float ls=2*sat(nl)/(sat(nl)+nv+.08f); C=al*V(1.0,.95,.87)*(.62f*ls+.55f*sat(nl)); 
      float ng=sat(dot3(nn,d)*-1); C=C+al*V(.16,.30,.62)*(.17f*(.25f+.75f*ng)*ss(.12,-.15,g0));
      C=C+V(1.0,.45,.15)*(0);}
    acc=acc+C*.25f;}
    int k=(y*w+x)*3; out[k]=acc.x; out[k+1]=acc.y; out[k+2]=acc.z;}}
