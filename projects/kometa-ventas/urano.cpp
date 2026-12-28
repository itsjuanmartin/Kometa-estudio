// Urano en orbita (anillos, eje, estrellas) y caida por sus nubes. g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC urano.cpp -o build/urano.so
#include <cmath>
#include <cstdint>
#include <vector>
#include <algorithm>
struct V{float x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};} static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator*(V a,float s){return{a.x*s,a.y*s,a.z*s};} static inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline V nor(V a){return a*(1/std::sqrt(dot(a,a)));} static inline V mix(V a,V b,float t){return a*(1-t)+b*t;}
static inline float cl(float x,float a=0,float b=1){return x<a?a:x>b?b:x;} static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static const int N3=64; static std::vector<float> G; 
static inline uint32_t h3(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static void ini(){ if(!G.empty())return; G.resize(N3*N3*N3); for(int z=0;z<N3;z++)for(int y=0;y<N3;y++)for(int x=0;x<N3;x++)G[(z*N3+y)*N3+x]=(h3(x,y,z)&0xffffff)/16777215.f; }
static inline float ns(V p){float fx=std::floor(p.x),fy=std::floor(p.y),fz=std::floor(p.z);int x=(int)fx&63,y=(int)fy&63,z=(int)fz&63;float u=p.x-fx,v=p.y-fy,w=p.z-fz;u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w);
 int X=(x+1)&63,Y=(y+1)&63,Z=(z+1)&63;auto g=[&](int a,int b,int c){return G[(c*N3+b)*N3+a];};
 float a=g(x,y,z)*(1-u)+g(X,y,z)*u,b=g(x,Y,z)*(1-u)+g(X,Y,z)*u,c=g(x,y,Z)*(1-u)+g(X,y,Z)*u,d=g(x,Y,Z)*(1-u)+g(X,Y,Z)*u;a=a*(1-v)+b*v;c=c*(1-v)+d*v;return a*(1-w)+c*w;}
static inline float fbm(V p,int o){float a=.5,s=0,t=0;for(int i=0;i<o;i++){s+=a*ns(p);t+=a;a*=.5f;p={p.x*2.03f+7.1f,p.y*2.01f+3.7f,p.z*2.02f+1.3f};}return s/t;}
static inline float tone(float x){x=std::max(0.f,x);x=x*(2.51f*x+.03f)/(x*(2.43f*x+.59f)+.14f);return std::pow(cl(x),1/2.2f);}
static V estrellas(V d){V o{0,0,0};for(int k=0;k<2;k++){float K=k?70.f:170.f;V q=d*K;int x=std::floor(q.x),y=std::floor(q.y),z=std::floor(q.z);uint32_t h=h3(x+500,y+500,z+500+k*91);if((h&255)>(k?4u:9u))continue;
  V c{x+.25f+.5f*((h>>8)&255)/255.f,y+.25f+.5f*((h>>16)&255)/255.f,z+.25f+.5f*((h>>24)&255)/255.f};V e=nor(c)-d;float r2=dot(e,e);float s=k?.0011f:.0007f;float b=std::exp(-r2/(2*s*s))*(k?1.5f:.7f)*(.06f+std::pow(((h>>5)&127)/127.f,3.f));float w=((h>>11)&63)/63.f;o=o+V{.8f+.3f*w,.9f,1.15f-.3f*w}*b;}
 float n=fbm(d*2.2f,4);float m=ss(.5f,.85f,n);return o+V{.010f,.016f,.028f}*m;}
// anillos: radio en radios de Urano (1,64-2,00), el epsilon es el brillante
static float anillo(float r){static const float R[]={1.637f,1.652f,1.666f,1.750f,1.786f,1.834f,1.863f,1.900f,1.957f,2.006f},A[]={.22f,.2f,.22f,.42f,.42f,.24f,.36f,.42f,.24f,.95f},Wd[]={.0022f,.0022f,.0022f,.0035f,.0035f,.0022f,.0025f,.003f,.0025f,.0075f};
 float s=0;for(int i=0;i<10;i++){float e=(r-R[i])/Wd[i];s+=A[i]*std::exp(-e*e);}s+=.035f*ss(1.6f,1.66f,r)*(1-ss(2.0f,2.02f,r));return std::min(1.f,s);}
extern "C" void espacio(uint8_t*out,int W,int H,const float*c,const float*pol,float giro,const float*sun,float foco,float gan,float ar,int AA){ ini();
 V O{c[0],c[1],c[2]},F{c[3],c[4],c[5]},R{c[6],c[7],c[8]},U{c[9],c[10],c[11]},P=nor({pol[0],pol[1],pol[2]}),L=nor({sun[0],sun[1],sun[2]});
 V a=nor(cross(P,std::fabs(P.z)<.9f?V{0,0,1}:V{1,0,0})),b=cross(P,a);
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){V s{0,0,0};for(int k=0;k<AA*AA;k++){float px=x+(k%AA+.5f)/AA,py=y+(k/AA+.5f)/AA;V d=nor(F+R*((px-W*.5f)/foco)+U*((H*.5f-py)/foco));V col=estrellas(d);
  float B=dot(O,d),C=dot(O,O)-1,D=B*B-C,tp=1e9;float cer=std::sqrt(std::max(0.f,dot(O,O)-B*B));V nea=nor(O-d*B);
  if(B<0){float g=std::exp(-std::max(cer-1,0.f)*60)*.30f+std::exp(-std::max(cer-1,0.f)*13)*.06f;col=col+V{.25f,.75f,.95f}*(g*ss(-.35f,.6f,dot(nea,L)));}
  if(D>0&&B<0){tp=-B-std::sqrt(D);V n=O+d*tp;float la=dot(n,P),lo=std::atan2(dot(n,b),dot(n,a))+giro;float cx=std::cos(lo),sx=std::sin(lo),rr=std::sqrt(std::max(0.f,1-la*la));
   V q{cx*rr*2.2f+9,sx*rr*2.2f+9,la*9+20};float w1=fbm(q,4)-.5f;V q2{cx*rr*5+w1*1.6f+30,sx*rr*5+30,la*34+w1*3.5f+50};float w2=fbm(q2,5)-.5f;V q3{cx*rr*16+w2*2+3,sx*rr*16+5,la*95+w1*8+11};float w3=fbm(q3,4)-.5f;
   float bd=std::sin(la*21+w1*2.2f)*.5f+std::sin(la*47+w2*2)*.28f;
   V k1=mix({.115f,.43f,.55f},{.30f,.62f,.68f},ss(.30f,.95f,std::fabs(la)));k1=k1*(1+bd*.13f+w2*.75f+w3*.45f);
   float nb=ss(.13f,.30f,w2+w1*.35f)*std::exp(-std::pow((la-.52f)/.16f,2.f))+.7f*ss(.15f,.31f,w2-w1*.3f)*std::exp(-std::pow((la+.28f)/.12f,2.f));k1=mix(k1,{.92f,.97f,.98f},cl(nb*.75f));
   float mu=std::max(0.f,-dot(n,d)),m0=dot(n,L);float li=ss(-.10f,1.02f,m0)*1.15f*std::pow(std::max(mu,.02f),.30f);
   float tl=-dot(n,P)/dot(L,P);if(tl>0){V h=n+L*tl;li*=1-.55f*anillo(std::sqrt(dot(h,h)));}
   float fr=std::pow(1-mu,3.2f);V p=k1*li*1.25f+V{.35f,.85f,1.05f}*(fr*.42f*ss(-.25f,.6f,m0))+k1*.006f;float e=cl((1-cer)*foco*.9f/std::max(1.f,-B)+.5f);col=col*(1-e)+p*e;}
  if(ar>0){float t=-dot(O,P)/dot(d,P);if(t>0&&t<tp){V h=O+d*t;float r=std::sqrt(dot(h,h));if(r>1.6f&&r<2.05f){float al=anillo(r)*ar;float bl=dot(h,L);float so=bl<0?ss(.96f,1.02f,std::sqrt(std::max(0.f,dot(h,h)-bl*bl))):1.f;float gr=.75f+.5f*ns(h*30+V{40,40,40});V rc=V{.80f,.86f,.92f}*(.85f*so*gr+.01f);al=cl(al);col=col*(1-al)+rc*al;}}}
  s=s+col*gan;}
  float iv=1.f/(AA*AA);float dz=((h3(x,y,7)&255)/255.f-.5f)/255;uint8_t*o=out+(y*W+x)*3;o[0]=cl(tone(s.x*iv)+dz)*255+.5f;o[1]=cl(tone(s.y*iv)+dz)*255+.5f;o[2]=cl(tone(s.z*iv)+dz)*255+.5f;}}
// ---- nubes de sulfuro de hidrogeno vistas al caer
static inline float techo(float x,float z){return 2.3f*(fbm({x*.11f+5,3.3f,z*.11f+9},3)-.5f)+.9f*(fbm({x*.33f+15,8.3f,z*.33f+2},2)-.5f);}
static inline float dens(V p,float H,int o){float b=(H-p.y)*.95f;if(b<-1.1f)return 0;if(b>2.2f)return .25f+.75f*ss(.40f,.62f,fbm(p*.9f+V{20,20,20},o));return ss(.0f,.55f,b+(fbm(p*1.15f+V{20,20,20},o)-.5f)*2.3f);}
extern "C" void nubes(uint8_t*out,int W,int H,const float*c,const float*sun,float foco,float luz,float gan,int fr0){ ini();
 V O{c[0],c[1],c[2]},F{c[3],c[4],c[5]},R{c[6],c[7],c[8]},U{c[9],c[10],c[11]},L=nor({sun[0],sun[1],sun[2]});
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){V d=nor(F+R*((x+.5f-W*.5f)/foco)+U*((H*.5f-y-.5f)/foco));float sl=std::max(0.f,dot(d,L));
  V sky=mix({.20f,.52f,.60f},{.008f,.07f,.15f},std::pow(cl(d.y*1.25f+.05f),.55f));sky=sky+V{1,.95f,.80f}*(std::pow(sl,26000.f)*14+std::pow(sl,900.f)*.55f+std::pow(sl,40.f)*.16f+std::pow(sl,6.f)*.10f);
  if(d.y>.02f){float t=(9-O.y)/d.y;if(t<90){float q=fbm({(O.x+d.x*t)*.05f+3,1.7f,(O.z+d.z*t)*.32f+8},5);sky=mix(sky,V{.42f,.66f,.70f}+V{.3f,.25f,.1f}*sl,ss(.50f,.78f,q)*.6f*ss(90,20,t));}}
  V neb=mix({.17f,.45f,.52f},{.62f,.70f,.60f},std::pow(sl,5.f)*.6f);
  V acc{0,0,0};float T=1;float j=((h3(x,y,13)&1023)/1023.f);float t=0;if(O.y>1.9f){if(d.y<-.002f)t=(1.9f-O.y)/d.y;else t=1e9;}t+=j*.12f;
  for(int i=0;i<120&&t<46&&T>.02f;i++){float st=.09f+t*.022f;V p=O+d*t;float h=techo(p.x,p.z);float ro=dens(p,h,t<9?5:3);
   if(ro>.01f){float so=0;for(int k=1;k<=3;k++){V q=p+L*(.22f*k*k*.6f);so+=dens(q,h,3)*.5f*k;}float li=std::exp(-so*1.7f)*.97f+.03f;float am=ss(-2.6f,1.2f,p.y);
     V k=V{.98f,.95f,.74f}*(li*luz)+mix({.012f,.07f,.09f},{.07f,.21f,.25f},am)*luz;float hz=1-std::exp(-t*.055f);k=mix(k,neb*luz,hz);float al=1-std::exp(-ro*st*4.6f);acc=acc+k*(T*al);T*=1-al;}
   t+=ro>.01f?st:st*1.35f;if(p.y>2.0f&&d.y>0)break;}
  float hz=cl(1-d.y*9)*.8f;V bg=mix(sky,neb,d.y<.11f?hz:0)*luz;V s=(acc+bg*T)*gan;float dz=((h3(x,y,fr0)&255)/255.f-.5f)/200;uint8_t*o=out+(y*W+x)*3;o[0]=cl(tone(s.x)+dz)*255+.5f;o[1]=cl(tone(s.y)+dz)*255+.5f;o[2]=cl(tone(s.z)+dz)*255+.5f;}}
