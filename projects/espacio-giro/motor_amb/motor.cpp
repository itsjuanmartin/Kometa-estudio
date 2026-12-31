// Galaxia volumétrica + estrellas + Sol + planetas + estelas.  g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <algorithm>
#include <cstdint>
using namespace std; typedef float F;
struct V{F x,y,z; V(F a=0,F b=0,F c=0):x(a),y(b),z(c){} V operator+(V o)const{return V(x+o.x,y+o.y,z+o.z);} V operator-(V o)const{return V(x-o.x,y-o.y,z-o.z);} V operator*(F k)const{return V(x*k,y*k,z*k);} V operator*(V o)const{return V(x*o.x,y*o.y,z*o.z);}};
static inline F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V nrm(V a){return a*(1/sqrtf(dot(a,a)+1e-20f));} static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline F cl(F x,F a=0,F b=1){return x<a?a:x>b?b:x;} static inline F ss(F a,F b,F x){x=cl((x-a)/(b-a));return x*x*(3-2*x);} static inline F mx(F a,F b,F t){return a+(b-a)*t;}
static inline uint32_t hs(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u*3u; h=(h^(h>>13))*1274126177u; h^=h>>16; h*=2246822519u; return h^(h>>13);}
static inline F gr(uint32_t h,F x,F y,F z){h&=15; F u=h<8?x:y, v=h<4?y:(h==12||h==14?x:z); return ((h&1)?-u:u)+((h&2)?-v:v);}
static F ns(F x,F y,F z){int X=floorf(x),Y=floorf(y),Z=floorf(z); x-=X;y-=Y;z-=Z; F u=x*x*x*(x*(x*6-15)+10),v=y*y*y*(y*(y*6-15)+10),w=z*z*z*(z*(z*6-15)+10);
 #define G(i,j,k) gr(hs(X+i,Y+j,Z+k),x-i,y-j,z-k)
 return mx(mx(mx(G(0,0,0),G(1,0,0),u),mx(G(0,1,0),G(1,1,0),u),v),mx(mx(G(0,0,1),G(1,0,1),u),mx(G(0,1,1),G(1,1,1),u),v),w);}
static F fbm(V p,int o){F s=0,a=.5; for(int i=0;i<o;i++){s+=a*ns(p.x,p.y,p.z); p=V(p.x*2.03f+17.1f,p.y*2.03f-9.2f,p.z*2.03f+4.7f); a*=.5f;} return s;}
static F fbr(V p,int o){F s=0,a=.5; for(int i=0;i<o;i++){s+=a*ns(p.x,p.y,p.z); p=V(p.x*2.03f+7.1f,p.y*2.03f-3.2f,p.z*2.03f+1.7f); a*=.68f;} return s;}
static F rid(V p,int o){F s=0,a=.5,w=1; for(int i=0;i<o;i++){F n=1-fabsf(ns(p.x,p.y,p.z))*1.6f; n=n*n*w; w=cl(n*1.4f); s+=a*n; p=V(p.x*2.07f+11.f,p.y*2.07f+3.f,p.z*2.07f-7.f); a*=.52f;} return s;}
struct Rn{uint64_t s; Rn(uint64_t a):s(a*0x9E3779B97F4A7C15ull+77){} F operator()(){s^=s<<13;s^=s>>7;s^=s<<17; return (s>>40)*(1.f/16777216);} F g(){F a=(*this)()+1e-7f,b=(*this)(); return sqrtf(-2*logf(a))*cosf(6.2831853f*b);}};
const int M=4096; const F EXT=19; // mapa [-EXT,EXT]
static vector<F> MP; // rgb + polvo
struct St{F x,y,z,r,g,b;}; static vector<St> S;
static V tempc(F k){ // 0 rojizo .. 1 azul
 if(k<.5f) return V(1.25f,mx(.62f,.98f,k*2),mx(.32f,.86f,k*2)); return V(mx(1.2f,.55f,k*2-1),mx(.98f,.78f,k*2-1),mx(.86f,1.5f,k*2-1)); }
#include <cstdio>
extern "C" void mapa(int nst){
 FILE*fi=fopen("build/mapa.bin","rb"); if(fi){ MP.resize((size_t)M*M*4); S.resize(nst); size_t a=fread(MP.data(),4,MP.size(),fi), b=fread(S.data(),sizeof(St),nst,fi); fclose(fi); if(a==MP.size()&&b==(size_t)nst) return; }
 MP.assign((size_t)M*M*4,0); const F tp=tanf(12.8f*M_PI/180);
 #pragma omp parallel for schedule(dynamic,16)
 for(int j=0;j<M;j++) for(int i=0;i<M;i++){ F x=(i+.5f)/M*2*EXT-EXT,y=(j+.5f)/M*2*EXT-EXT; F r=sqrtf(x*x+y*y)+1e-4f; if(r>18.8f) continue;
  F wx=(fbm(V(x*.20f,y*.20f,3),2)*.9f+fbm(V(x*.9f,y*.9f,3),4)*.42f), wy=(fbm(V(x*.20f,y*.20f,9),2)*.9f+fbm(V(x*.9f,y*.9f,9),4)*.42f); F X=x+wx*ss(1.5,6,r),Y=y+wy*ss(1.5,6,r); F R=sqrtf(X*X+Y*Y)+1e-4f, ph=atan2f(Y,X);
  F u=logf(R/3.6f)/tp; // fase espiral
  F lx=cosf(-u*.96f)*X-sinf(-u*.96f)*Y, ly=sinf(-u*.96f)*X+cosf(-u*.96f)*Y; // coordenadas desenrolladas: el ruido sale estirado siguiendo el brazo
  F ps=ph-u; V sp(cosf(ps)*2.6f,sinf(ps)*2.6f,u*1.15f+7); F n1=fbm(sp,6), n2=rid(sp*1.5f+V(3.f,1.f,9.f),6);  F n3=fbr(V(X*1.5f,Y*1.5f,8.f),8)*.85f, n4=rid(sp*2.3f+V(X*.5f,Y*.5f,2.f),6);
  F a=0,d=0,hii=0; for(int k=0;k<4;k++){ F q=ph-u-k*M_PI/2-.6f; q=remainderf(q,2*M_PI); F w=(k%2?.40f:.52f)*(1+.7f*n1+.5f*n3), st=(k%2?.60f:1.f)*(1+.9f*n1); F e=q/w; a+=st*expf(-e*e*(e>0?1.f:1.9f)); F e2=(q+.30f*(k%2?.8f:1.f))/(.13f+.06f*n1); d+=st*expf(-e2*e2); F e3=(q+.02f)/.11f; hii+=st*expf(-e3*e3);}
  F spur=ss(.42f,.95f,n2)*.5f; F in=ss(2.6f,4.6f,R), out=expf(-powf(R/12.8f,3.2f)); F gru=ss(-.28f,.55f,n3+.6f*n1+.35f*fbm(V(X*6.f,Y*6.f,3.f),4)); a=a*(.30f+1.45f*gru*gru)+spur*.45f*gru; if(a<0)a=0;
  F disk=expf(-R/2.9f)*1.9f*(.75f+.8f*gru); F B=in*out*(a*1.25f*expf(-(R-4)/8.5f)+.07f*(.4f+gru));
  // barra
  F ba=.48f, bx=x*cosf(ba)+y*sinf(ba), by=-x*sinf(ba)+y*cosf(ba); F bar=expf(-powf(fabsf(bx)/3.4f,3))*expf(-powf(fabsf(by)/.72f,1.6f));
  F bdl=expf(-powf((by-(bx>0?.30f:-.30f))/.13f,2))*ss(3.9f,2.8f,fabsf(bx))*ss(.35f,1.f,fabsf(bx));
  F core=expf(-r/.75f)*1.5f;
  V c=V(1.f,.80f,.55f)*(disk*.62f+bar*.95f+core)+V(.40f,.55f,1.12f)*(B*1.25f);
  F kn=ss(.60f,.95f,ns(X*3.1f,Y*3.1f,4.4f)*.5f+.5f+n3*.35f); c=c+V(1.35f,.30f,.52f)*(hii*in*out*kn*1.5f*expf(-(R-4)/9))+V(.5f,.8f,1.5f)*(a*in*out*ss(.55f,.9f,ns(X*4.7f,Y*4.7f,1.4f)*.5f+.5f)*.40f*expf(-(R-4)/9));
  F fil=ss(.38f,.92f,n4)*.8f+ss(.45f,1.f,n2)*.7f; F D=in*out*(d*(.45f+1.1f*fil)+.30f*fil*(a>.2f?1.f:.6f))*expf(-(R-4)/11) + bdl*fil*.22f + ss(3.2f,4.f,R)*ss(5.6f,4.4f,R)*fil*.7f;
  size_t o=((size_t)j*M+i)*4; F fi=fbr(V(x*5.f,y*5.f,1.f),6); c=c*(ss(18.3f,12.5f,r)*max(.12f,.92f+1.25f*fi*ss(.8f,3.f,r))/(1+D*1.25f));  MP[o]=c.x;MP[o+1]=c.y;MP[o+2]=c.z;MP[o+3]=D; }
 // estrellas: muestreo por rechazo sobre el mapa
 S.clear(); S.resize(nst);
 #pragma omp parallel for schedule(static,1)
 for(int b=0;b<64;b++){ Rn R(b+1); for(int i=b;i<nst;i+=64){ F x,y,l; V c; int tr=0; for(;;){ F rr=EXT*.98f*powf(R(),.62f),an=6.2831853f*R(); x=rr*cosf(an);y=rr*sinf(an); int I=(x+EXT)/(2*EXT)*M,J=(y+EXT)/(2*EXT)*M; F*m=&MP[((size_t)J*M+I)*4]; c=V(m[0],m[1],m[2]); l=(c.x+c.y+c.z)/3; F p=(l+.012f*ss(17,9,rr))*rr*.42f; if(R()<p||++tr>200) break; }
   F rr=sqrtf(x*x+y*y); F h=.10f+.05f*ss(6,14,rr)+.38f*expf(-rr/1.3f); F z; if(R()<.06f) z=R.g()*.8f; else {z=-h*logf(1-R()*.999f); if(R()<.5f)z=-z;}
   F blue=c.z/(c.x+c.z+1e-4f); V t=tempc(cl(blue*.9f+R.g()*.22f)); F L=.5f*powf(R()+.0025f,-.62f); if(L>18)L=18; S[i]={x,y,z,t.x*L,t.y*L,t.z*L}; } }
 fi=fopen("build/mapa.tmp","wb"); fwrite(MP.data(),4,MP.size(),fi); fwrite(S.data(),sizeof(St),nst,fi); fclose(fi); rename("build/mapa.tmp","build/mapa.bin");
}
extern "C" void dump(F*o,int n){int k=M/n; for(int j=0;j<n;j++)for(int i=0;i<n;i++)for(int c=0;c<4;c++)o[(j*n+i)*4+c]=MP[((size_t)j*k*M+i*k)*4+c];}
struct Cam{V p,r,u,f; F fx,cx,cy; int W,H;};
static Cam mkcam(const F*c,int W,int H,F k){Cam q; q.p=V(c[0],c[1],c[2]);q.r=V(c[3],c[4],c[5]);q.u=V(c[6],c[7],c[8]);q.f=V(c[9],c[10],c[11]);q.fx=c[12]*k;q.cx=c[13]*k;q.cy=c[14]*k;q.W=W;q.H=H;return q;}
static inline V ray(const Cam&c,F x,F y){return nrm(c.f+c.r*((x-c.cx)/c.fx)-c.u*((y-c.cy)/c.fx));}
static inline bool proj(const Cam&c,V p,F&x,F&y,F&z){V d=p-c.p; z=dot(d,c.f); if(z<1e-4f) return false; x=c.cx+c.fx*dot(d,c.r)/z; y=c.cy-c.fx*dot(d,c.u)/z; return true;}
extern "C" void volumen(F*o,int W,int H,F k,const F*cam,F gan,F gdust,int N){ Cam c=mkcam(cam,W,H,k); const F Zt=1.7f;
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<H;j++) for(int i=0;i<W;i++){ V d=ray(c,i+.5f,j+.5f); F t0=0,t1=80; F dz=fabsf(d.z)<1e-5f?1e-5f:d.z; F a=(-Zt-c.p.z)/dz,b=(Zt-c.p.z)/dz; if(a>b)swap(a,b); t0=max(t0,a);t1=min(t1,b); F bb=dot(V(c.p.x,c.p.y,0),V(d.x,d.y,0)),aa=d.x*d.x+d.y*d.y+1e-9f,cc=c.p.x*c.p.x+c.p.y*c.p.y-18.5f*18.5f; F q=bb*bb-aa*cc; V C; F T=1; if(q>0&&t1>t0){ q=sqrtf(q); t0=max(t0,(-bb-q)/aa); t1=min(t1,(-bb+q)/aa); if(t1>t0){
   F s0=t0+.22f, ra=logf((t1+.22f)/s0)/N; F jt=fmodf(52.9829189f*fmodf(.06711056f*i+.00583715f*j,1.f),1.f); F tt=s0*expf(ra*(jt-.0f)); F g=expf(ra);
   for(int n=0;n<N;n++){ F t=tt-.22f,dt=tt*ra; tt*=g; F x=c.p.x+d.x*t,y=c.p.y+d.y*t,z=c.p.z+d.z*t; F az=fabsf(z),r2=x*x+y*y; 
     F bu=expf(-sqrtf(r2+z*z*2.9f)/.50f)*2.5f+expf(-sqrtf(r2+z*z*4)/1.25f)*.17f; F e1=az<1?expf(-az*17.f)*6.6f+expf(-az*4.2f)*.10f:0; F m0=0,m1=0,m2=0,dd=0; if(e1>.002f){ F X=(x+EXT)/(2*EXT)*M-.5f,Y=(y+EXT)/(2*EXT)*M-.5f; int I=X,J=Y; if(I>0&&J>0&&I<M-2&&J<M-2){ F fx=X-I,fy=Y-J; const F*p=&MP[((size_t)J*M+I)*4],*s=p+4*M; 
       #define BL(k) ((p[k]*(1-fx)+p[k+4]*fx)*(1-fy)+(s[k]*(1-fx)+s[k+4]*fx)*fy)
       m0=BL(0)*e1;m1=BL(1)*e1;m2=BL(2)*e1; dd=BL(3)*expf(-az*17)*7.5f; } }
     F fd=.25f+.75f*ss(.1f,3.5f,t); F e=T*dt*gan; C.x+=e*(m0*fd+bu*1.0f); C.y+=e*(m1*fd+bu*.77f); C.z+=e*(m2*fd+bu*.47f); F ab=dd*gdust*dt*fd; C.x-=0; T*=expf(-ab); if(T<.01f)break; }}}
  o[(j*W+i)*3]=C.x;o[(j*W+i)*3+1]=C.y;o[(j*W+i)*3+2]=C.z; } }
static inline void spl(F*o,int W,int H,F x,F y,V c,F s){ int R=s<.8f?2:(int)(s*3+1); int X=floorf(x),Y=floorf(y); if(X<-R||Y<-R||X>=W+R||Y>=H+R) return; F k=1/(2*s*s),n=1/(6.2831853f*s*s); for(int j=max(0,Y-R);j<=min(H-1,Y+R);j++){F dy=j+.5f-y; for(int i=max(0,X-R);i<=min(W-1,X+R);i++){F dx=i+.5f-x; F w=n*expf(-(dx*dx+dy*dy)*k); F*p=o+(j*W+i)*3; p[0]+=c.x*w;p[1]+=c.y*w;p[2]+=c.z*w;}}}
extern "C" void estrellas(F*o,int W,int H,const F*cam,F gan,F mxl,F near){ Cam c=mkcam(cam,W,H,1); 
 #pragma omp parallel
 { vector<F> b(W*H*3,0.f); 
  #pragma omp for schedule(static)
  for(size_t i=0;i<S.size();i++){ F x,y,z; if(!proj(c,V(S[i].x,S[i].y,S[i].z),x,y,z)) continue; if(x<-3||y<-3||x>W+3||y>H+3) continue; F g=gan/(z*z+.02f)*ss(near*.5f,near*1.6f,z); V q(S[i].r*g,S[i].g*g,S[i].b*g); F l=max(q.x,max(q.y,q.z)); if(l<1e-6f) continue; F sg=.52f; if(l>mxl){F k=mxl*powf(l/mxl,.42f)/l; sg=min(1.5f,.52f*powf(l/mxl,.13f)); q=q*k;} spl(b.data(),W,H,x,y,q,sg); }
  #pragma omp critical
  for(int i=0;i<W*H*3;i++) o[i]+=b[i]; } }
struct Tx{const F*d;int w,h;}; static inline V tex(Tx t,F u,F v){u-=floorf(u); F X=u*t.w-.5f,Y=cl(v)*(t.h-1); int I=floorf(X),J=min((int)Y,t.h-2); F a=X-I,b=Y-J; int I0=(I+t.w)%t.w,I1=(I+1)%t.w; const F*p=t.d+(J*t.w+I0)*3,*q=t.d+(J*t.w+I1)*3,*r=p+t.w*3,*s=q+t.w*3; V o; F*O=&o.x; for(int k=0;k<3;k++)O[k]=(p[k]*(1-a)+q[k]*a)*(1-b)+(r[k]*(1-a)+s[k]*a)*b; return o;}
static V solc(V n,F T){ V p=n*2.6f; V w(fbm(p+V(0,0,T*.10f),4),fbm(p+V(5.2f,1.3f,T*.10f),4),fbm(p+V(2.1f,9.2f,-T*.09f),4)); F a=fbm(p*1.25f+w*2.3f+V(0,T*.05f,0),6); F f=rid(n*6.2f+w*1.9f+V(T*.05f,0,0),6); F g=fbm(n*34+w*3+V(0,0,T*.5f),3); F sp=ss(.20f,.42f,ns(n.x*2.4f+3,n.y*2.4f+T*.02f,n.z*2.4f)+w.x*.35f);
  F h=cl(.46f+a*1.05f+(f-.45f)*.62f+g*.34f-sp*.55f,0,1.35f); F hot=ss(.72f,1.2f,h); V c=V(mx(.42f,3.5f,powf(h,1.25f)),mx(.035f,1.30f,powf(h,1.9f)),mx(.002f,.20f,powf(h,3.0f))); return c+V(1.8f,1.25f,.55f)*(hot*1.6f); }
extern "C" void sol(F*o,int W,int H,const F*cam,F X,F Y,F Z,F R,F T,F corona){ Cam c=mkcam(cam,W,H,1); V s(X,Y,Z); F x0,y0,z0; if(!proj(c,s,x0,y0,z0)) return; F D=sqrtf(dot(s-c.p,s-c.p)); F rp=c.fx*R/z0; F ext=min(rp*9+30,4000.f); int a=max(0.f,x0-ext),b=min((F)W,x0+ext),e=max(0.f,y0-ext),f=min((F)H,y0+ext); V ax=nrm(s-c.p); 
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=e;j<f;j++) for(int i=a;i<b;i++){ V d=ray(c,i+.5f,j+.5f); V L=c.p-s; F B=dot(L,d); V q=L-d*B; F im=sqrtf(dot(q,q))/R; F*p=o+(j*W+i)*3; F px=1/rp; F co=cl((1-im)/px+.5f);
   if(co<1&&corona>0){ V n=nrm(q); F st=.55f+.75f*(fbm(n*2.2f+V(0,0,T*.10f),4)*1.5f+.35f)+.25f*fbm(n*9+V(im*.6f,T*.15f,0),3); F h=im-1; if(h<0)h=0; F gl=.62f*expf(-h*5.5f)+.20f*expf(-h*1.6f)*st+.075f/(1+h*h*2.2f)*st; gl*=ss(8.6f,3.f,im); 
      F pr=0; if(h<.55f){ F r=rid(V(n.x*3.4f,n.y*3.4f,n.z*3.4f)+V(0,0,T*.07f)+q*(.9f/R),5); F ar=ss(.02f,.30f,fbm(n*3.1f+V(4,0,T*.04f),3)); pr=ss(.35f,.95f,r)*ar*expf(-h*9)*3.2f; }
      p[0]+=(1-co)*corona*(gl*3.0f+pr*2.6f); p[1]+=(1-co)*corona*(gl*1.15f+pr*.62f); p[2]+=(1-co)*corona*(gl*.30f+pr*.10f); }
   if(co>0){ F t=-B-sqrtf(max(0.f,R*R-im*im*R*R)); V n=nrm(c.p+d*t-s); F mu=cl(-dot(n,d)); V k; F sm=ss(3,16,rp); F ro=T*.035f; V nr(n.x*cosf(ro)-n.y*sinf(ro),n.x*sinf(ro)+n.y*cosf(ro),n.z); k=sm>0?solc(nr,T)*sm+V(2.6f,1.1f,.25f)*(1-sm):V(2.6f,1.1f,.25f); F lb=.50f+.62f*mu; k=k*lb+V(1.9f,.55f,.07f)*powf(1-mu,2.6f); for(int q=0;q<3;q++){F v=(&k.x)[q]; p[q]=p[q]*(1-co)+v*co;} } } }
// planeta: P centro, R radio, eje, giro; anillo opcional
static F AMB=1.f; extern "C" void set_amb(F a){AMB=a;}
extern "C" void planeta(F*o,int W,int H,const F*cam,const F*P,F R,const F*ax,F gir,const F*td,int tw,int th,const F*SP,const F*ring,int rn,F r0,F r1,const F*atm,F alfa){ Cam c=mkcam(cam,W,H,1); V s(P[0],P[1],P[2]),A=nrm(V(ax[0],ax[1],ax[2])),su(SP[0],SP[1],SP[2]); F x0,y0,z0; if(!proj(c,s,x0,y0,z0)) return; F rp=c.fx*R/z0; F E=(ring?r1:1.12f)*rp*1.15f+3; if(x0<-E||y0<-E||x0>W+E||y0>H+E) return; int a=max(0.f,x0-E),b=min((F)W,x0+E),e=max(0.f,y0-E),f=min((F)H,y0+E); V U=nrm(cross(A,fabsf(A.z)<.9f?V(0,0,1):V(1,0,0))),Q=cross(A,U); V L=nrm(su-s); Tx t{td,tw,th};
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=e;j<f;j++) for(int i=a;i<b;i++){ V d=ray(c,i+.5f,j+.5f); V l=c.p-s; F B=dot(l,d); V q=l-d*B; F im=sqrtf(dot(q,q))/R; F co=cl((1-im)*rp+.5f)*alfa; F ts=-B-sqrtf(max(0.f,R*R*(1-im*im))); V k; if(co>0){ V n=nrm(c.p+d*ts-s); F la=dot(n,A); F u=atan2f(dot(n,Q),dot(n,U))/6.2831853f+gir; V al=tex(t,u,.5f-asinf(cl(la,-1,1))/M_PI); F nl=dot(n,L); F li=ss(-.12f,1.f,nl)*1.45f; if(ring){ F tt=dot(A,L); if(fabsf(tt)>1e-3f){F m=-la/tt; if(m>0){V h=n+L*m; F hr=sqrtf(dot(h,h)); if(hr>r0&&hr<r1){int I=cl((hr-r0)/(r1-r0))*(rn-1); li*=1-.75f*ring[I*4+3];}}} } F mu=cl(-dot(n,d)); k=al*(V(1.25f,1.12f,.92f)*li+V(.30f,.29f,.33f)*(.35f+.65f*mu)*AMB); F rim=powf(1-mu,3.2f); k=k+V(atm[0],atm[1],atm[2])*(rim*(ss(-.25f,.7f,nl)*1.3f+.05f)); }
   F*p=o+(j*W+i)*3; F ra=0,rt=0; V rc; if(ring){ F dn=dot(d,A); if(fabsf(dn)>1e-4f){ F tt=-dot(l,A)/dn; V h=(l+d*tt)*(1/R); F hr=sqrtf(dot(h,h)); if(tt>0&&hr>r0&&hr<r1){ F fi=(hr-r0)/(r1-r0)*(rn-1); int I=min((int)fi,rn-2); F w=fi-I; const F*g=ring+I*4; ra=(g[3]*(1-w)+g[7]*w)*alfa*ss(r0,r0+.05f,hr)*ss(r1,r1-.04f,hr); rc=V(g[0],g[1],g[2]); F sh=1; F m=-dot(h,L); if(m>0){V z=h+L*m; sh=.12f+.88f*ss(.95f,1.05f,sqrtf(dot(z,z)));} rc=rc*V(1.f,.90f,.74f)*(sh*.75f); rt=tt; }}}
   auto ov=[&](V c,F w){for(int q=0;q<3;q++)p[q]=p[q]*(1-w)+(&c.x)[q]*w;}; if(ra>0&&rt>ts) ov(rc,ra); if(co>0) ov(k,co); if(ra>0&&(rt<=ts||co<=0)&&!(rt>ts)) ov(rc,ra); } }
// estela: n puntos (x,y,z,alfa,ancho mundo) ; esf: nsp esferas que tapan
extern "C" void estela(F*o,int W,int H,const F*cam,const F*pt,int n,const F*col,const F*esf,int ne,F wmin,F luz){ Cam c=mkcam(cam,W,H,1); static vector<F> b; b.assign(W*H,0.f); struct P2{F x,y,w,a;bool ok;}; vector<P2> q(n); int x0=W,x1=0,y0=H,y1=0;
 for(int i=0;i<n;i++){ const F*p=pt+i*5; F z; V P(p[0],p[1],p[2]); q[i].ok=proj(c,P,q[i].x,q[i].y,z)&&z>.004f; if(!q[i].ok) continue; F w=c.fx*p[4]/z*.5f; q[i].a=p[3]; F wm=wmin*.5f; if(w<wm){q[i].a*=powf(w/wm,.35f); w=wm;} w=min(w,60.f); q[i].w=w; q[i].a*=ss(.012f,.07f,z); V d=P-c.p; F D=sqrtf(dot(d,d)); d=d*(1/D); for(int e=0;e<ne;e++){V l=c.p-V(esf[e*4],esf[e*4+1],esf[e*4+2]); F B=dot(l,d); F Re=esf[e*4+3]; if(B>0) continue; V h=l-d*B; F im=sqrtf(dot(h,h))/Re; if(-B-Re*sqrtf(max(0.f,1-im*im))>D) continue; if(im<1.02f) q[i].a*=ss(.985f,1.02f,im);} }
 #pragma omp parallel for schedule(dynamic,1)
 for(int bd=0;bd<16;bd++){ int Y0=H*bd/16,Y1=H*(bd+1)/16; for(int i=0;i+1<n;i++){ P2&u=q[i],&v=q[i+1]; if(!u.ok||!v.ok||(u.a<=.001f&&v.a<=.001f)) continue; F R=max(u.w,v.w)+1.5f; F ax=min(u.x,v.x)-R,bx=max(u.x,v.x)+R,ay=min(u.y,v.y)-R,by=max(u.y,v.y)+R; if(bx<0||ax>=W||by<Y0||ay>=Y1||bx-ax>6000||by-ay>6000) continue; F dx=v.x-u.x,dy=v.y-u.y,L2=dx*dx+dy*dy+1e-6f; for(int y=max((F)Y0,ay);y<min((F)Y1,by+1);y++) for(int x=max(0.f,ax);x<min((F)W,bx+1);x++){ F px=x+.5f-u.x,py=y+.5f-u.y; F t=cl((px*dx+py*dy)/L2); F ex=px-t*dx,ey=py-t*dy; F r=sqrtf(ex*ex+ey*ey); F w=mx(u.w,v.w,t); F cv=cl(w-r+.5f); if(w<1) cv=cl(1.15f-r)*.87f; if(cv<=0) continue; F k=r/(w+.5f); F sh=w>1.5f?.42f+.75f*sqrtf(max(0.f,1-k*k)):1.f; F A=cv*sh*mx(u.a,v.a,t); F&B=b[y*W+x]; if(A>B)B=A; } } }
 #pragma omp parallel for
 for(int i=0;i<W*H;i++) if(b[i]>0){ F A=b[i]; F op=cl(A)*.55f; for(int k=0;k<3;k++) o[i*3+k]=o[i*3+k]*(1-op)+col[k]*A*luz; } }
