// L'apercu des plantes en relief : la geometrie des branches (la meme que client/Vegetation.java) et un petit traceur de facettes avec tampon de profondeur.
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
#include <map>
#include <algorithm>
using namespace std; typedef uint8_t u8; typedef float F;
struct V3{F x,y,z;}; static V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};} static V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};} static V3 operator*(V3 a,F k){return{a.x*k,a.y*k,a.z*k};}
static F dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} static F len(V3 a){return sqrtf(dot(a,a));} static V3 unit(V3 a){F l=len(a);return l<1e-6f?V3{0,1,0}:a*(1/l);}
static F ombre(V3 n){F y=n.y*n.y;return y*(n.y>0?1.f:.52f)+n.x*n.x*.64f+n.z*n.z*.8f;}
struct Quad{F p[4][3],uv[4][2],c[4][3];int tex,fl;};
struct Monde{const uint16_t*V;const int16_t*H;int N,NY,Y0;const u8*ess,*par,*ray;} M;
static const F RAD[14]={.055f,.08f,.115f,.16f,.23f,.32f,.44f,.60f,.80f,1.05f,1.35f,1.75f,2.25f,2.9f};
static const int RONDEUR[14]={4,4,5,5,6,7,8,9,10,11,12,13,14,16};
static int idd(int x,int y,int z){if(x<0||z<0||x>=M.N||z>=M.N||y<M.Y0||y>=M.Y0+M.NY)return 0;return M.V[(size_t)(x*M.N+z)*M.NY+y-M.Y0];}
static bool branche(int x,int y,int z,int&e,int&p,int&r){int i=idd(x,y,z);if(i<2||!M.ess[i])return false;e=M.ess[i];p=M.par[i];r=M.ray[i];return true;}
static bool plein(int x,int y,int z){int i=idd(x,y,z);if(i>1)return !M.ess[i]&&M.ray[i]==255;if(i==1)return false;return y<=M.H[x*M.N+z];}
static int DX(int k){return k%3-1;} static int DY(int k){return k/9-1;} static int DZ(int k){return k/3%3-1;}
static unsigned hash3(int x,int y,int z){unsigned h=(unsigned)(x*374761393+y*668265263+z*1274126177);h=(h^(h>>13))*1103515245u;return h^(h>>16);}
static F alea(int x,int y,int z,int k){return ((hash3(x+k*31,y-k*17,z+k*7)>>8)&1023)/1023.f;}
struct Noeud{V3 p;V3 axe;F r;int e,par,ray;int ex,ey,ez;bool enfant;};
struct Calc{
  static V3 brut(int x,int y,int z,int e,int r){F j=e==7?.05f:r<4?.17f:.11f;return{x+.5f+(alea(x,y,z,1)-.5f)*2*j,y+.5f+(alea(x,y,z,2)-.5f)*2*j,z+.5f+(alea(x,y,z,3)-.5f)*2*j};}
  static bool enfant(int x,int y,int z,int&a,int&b,int&c){int best=-1;for(int k=0;k<27;k++)if(k!=13){int e,p,r;if(branche(x+DX(k),y+DY(k),z+DZ(k),e,p,r)&&p!=13&&DX(p)==-DX(k)&&DY(p)==-DY(k)&&DZ(p)==-DZ(k)&&r>best){best=r;a=x+DX(k);b=y+DY(k);c=z+DZ(k);}}return best>=0;}
  static V3 lisse(int x,int y,int z){int e,p,r;branche(x,y,z,e,p,r);V3 P=brut(x,y,z,e,r);int a,b,c,e2,p2,r2;bool pa=p!=13&&branche(x+DX(p),y+DY(p),z+DZ(p),e2,p2,r2),en=enfant(x,y,z,a,b,c);
    if(pa&&en){V3 A=brut(x+DX(p),y+DY(p),z+DZ(p),e2,r2);int e3,p3,r3;branche(a,b,c,e3,p3,r3);V3 B=brut(a,b,c,e3,r3);P=P*.46f+(A+B)*.27f;}
    if(r<9&&plein(x,y-1,z)&&!(p==13))P.y=y+min(.5f,RAD[r]*.55f);return P;}
  static Noeud noeud(int x,int y,int z){Noeud n;branche(x,y,z,n.e,n.par,n.ray);n.p=lisse(x,y,z);n.enfant=enfant(x,y,z,n.ex,n.ey,n.ez);V3 av,ap;int e,p,r;bool pa=n.par!=13&&branche(x+DX(n.par),y+DY(n.par),z+DZ(n.par),e,p,r);
    av=pa?lisse(x+DX(n.par),y+DY(n.par),z+DZ(n.par)):n.p-V3{0,1,0};ap=n.enfant?lisse(n.ex,n.ey,n.ez):n.p+(n.p-av)*.6f;n.axe=unit(ap-av);n.r=RAD[n.ray]*(n.e==7?1:.9f+.2f*alea(x,y,z,4));return n;}
};
// essences : 1 cerisier, 2 olivier, 3 pin, 4 cypres, 5 erable, 6 figuier, 7 bambou
static const F COTES[8]={0,.10f,.24f,.10f,.10f,.05f,.06f,0};
static void anneau(V3 c,V3 ax,F r,int n,int e,F tour,V3*P,V3*N){V3 ref=fabsf(ax.x)<.8f?V3{1,0,0}:V3{0,0,1};V3 u=unit(ref-ax*dot(ax,ref)),w=cross(ax,u);
  for(int i=0;i<n;i++){F t=i*6.2831853f/n,k=1;if(r>.2f&&COTES[e]>0){F q=r>.55f?5:4;k=1+COTES[e]*(sinf(q*t+tour)+.5f*sinf((q+3)*t-tour*1.7f));}V3 d=u*cosf(t)+w*sinf(t);N[i]=d;P[i]=c+d*(r*k);}}
static void bande(vector<Quad>&o,V3*A,V3*NA,V3*B,V3*NB,int n,int e,F L,F h,F teint,bool canne){int s=0;F best=1e9;for(int k=0;k<n;k++){V3 d=NA[0]-NB[k];F q=dot(d,d);if(q<best){best=q;s=k;}}
  F per=0;for(int i=0;i<n;i++)per+=len(A[(i+1)%n]-A[i]);int rep=max(1,(int)(per/.9f+.5f));F w=(F)rep/n;L=min(1.f,L);F v0=canne?0:(1-L)*h,v1=canne?1:v0+L;for(int i=0;i<n;i++){int j=(i+1)%n,a=(i+s)%n,b=(j+s)%n;F u=i*w;u-=floorf(u+1e-4f);if(u+w>1)u=1-w;Quad q;V3 p[4]={A[i],A[j],B[b],B[a]},nn[4]={NA[i],NA[j],NB[b],NB[a]};F U[4]={u,u+w,u+w,u},W[4]={1-v0,1-v0,1-v1,1-v1};
    for(int k=0;k<4;k++){q.p[k][0]=p[k].x;q.p[k][1]=p[k].y;q.p[k][2]=p[k].z;q.uv[k][0]=U[k];q.uv[k][1]=W[k];F sh=ombre(nn[k])*teint;F m=(e==1||e==2||e==3)&&nn[k].y>.55f&&h>.45f?1:0;q.c[k][0]=sh*(1-.22f*m);q.c[k][1]=sh*(1+.06f*m);q.c[k][2]=sh*(1-.34f*m);}
    q.tex=e;q.fl=0;o.push_back(q);}}
static void dessine(vector<Quad>&o,int x,int y,int z){Noeud s=Calc::noeud(x,y,z);int n=RONDEUR[s.ray];V3 A[16],NA[16],B[16],NB[16];F h=alea(x,y,z,5),teint=.93f+.14f*alea(x,y,z,6);bool canne=s.e==7;F torsion=s.e==2?.9f:.35f;
  Noeud p;bool pa=false;{int e,q,r;pa=s.par!=13&&branche(x+DX(s.par),y+DY(s.par),z+DZ(s.par),e,q,r);}
  V3 c0,a0;F r0;int py=y;
  if(pa){int a=x+DX(s.par),b=y+DY(s.par),c=z+DZ(s.par);p=Calc::noeud(a,b,c);py=b;bool tronc=p.ex==x&&p.ey==y&&p.ez==z;c0=p.p;if(tronc){a0=p.axe;r0=p.r;}else{a0=unit(s.p-p.p);r0=min(p.r,s.r*1.3f);}}
  else{c0=s.p-V3{0,1.1f,0};a0=V3{0,1,0};r0=s.r*(canne?1:1.25f);}
  F L=len(s.p-c0);int k=canne?1:s.r>.14f?2:1;anneau(c0,a0,r0,n,s.e,py*torsion,A,NA);
  for(int i=1;i<=k;i++){F t=(F)i/k,t2=t*t,t3=t2*t;V3 c=c0*(2*t3-3*t2+1)+a0*(L*(t3-2*t2+t))+s.p*(3*t2-2*t3)+s.axe*(L*(t3-t2));V3 ax=i==k?s.axe:unit(a0*(1-t)+s.axe*t);anneau(c,ax,r0+(s.r-r0)*t,n,s.e,(py+(y-py)*t)*torsion,B,NB);bande(o,A,NA,B,NB,n,s.e,L/k,k==2?(h*.5f+.5f*(i-1)):h,teint,canne);memcpy(A,B,sizeof A);memcpy(NA,NB,sizeof NA);}
  if(!s.enfant&&!canne){V3 d=unit(s.p-c0);bool sol=plein(x,y-1,z);V3 c=sol?s.p+V3{d.x*.7f,-.55f,d.z*.7f}:s.p+d*.55f;anneau(c,unit(c-s.p),s.r*.35f,n,s.e,0,B,NB);bande(o,A,NA,B,NB,n,s.e,.6f,h,teint,false);}}
static vector<Quad> SORTIE;
extern "C" long branches(const uint16_t*V,const int16_t*H,int N,int NY,int Y0,const u8*ess,const u8*par,const u8*ray,const int*cases,long n){M={V,H,N,NY,Y0,ess,par,ray};SORTIE.clear();
  #pragma omp parallel
  {vector<Quad> o;
   #pragma omp for schedule(dynamic,256)
   for(long i=0;i<n;i++)dessine(o,cases[i*3],cases[i*3+1],cases[i*3+2]);
   #pragma omp critical
   SORTIE.insert(SORTIE.end(),o.begin(),o.end());}
  return SORTIE.size();}
extern "C" void copie(Quad*o){memcpy(o,SORTIE.data(),SORTIE.size()*sizeof(Quad));}
// instances d'un modele : position, quart de tour, couleur
extern "C" void trace(const Quad*q,long nq,const F*inst,long ni,const double*cam,int W,int H,double fov,double far,const u8*tex,float*prof,u8*out){
  double f[3]={cam[3]-cam[0],cam[4]-cam[1],cam[5]-cam[2]},l=sqrt(f[0]*f[0]+f[1]*f[1]+f[2]*f[2]);for(double&v:f)v/=l;double r[3]={-f[2],0,f[0]};l=sqrt(r[0]*r[0]+r[2]*r[2]);r[0]/=l;r[2]/=l;double u[3]={-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]};double k=tan(fov*M_PI/360),ky=k*H/W;
  const int B=24;
  #pragma omp parallel for schedule(dynamic,1)
  for(int b=0;b<B;b++){int y0=H*b/B,y1=H*(b+1)/B;
   bool gros=ni<0;for(long i=0;i<(gros?1:ni);i++){const F*I=inst+i*7;double dx=I[0]+.5-cam[0],dy=I[1]+.5-cam[1],dz=I[2]+.5-cam[2];double zz=dx*f[0]+dy*f[1]+dz*f[2];if(!gros&&(zz<-3||zz>far))continue;double yy=dx*u[0]+dy*u[1]+dz*u[2];if(!gros&&zz>4){double s=(1-yy/(zz*ky))*.5*H,m=3.2/(zz*ky)*.5*H;if(s+m<y0||s-m>y1)continue;double xx=dx*r[0]+dz*r[2];double sx=(xx/(zz*k)+1)*.5*W;if(sx+m<0||sx-m>W)continue;}
    int t=(int)I[3];F fog=1-exp(-pow(max(0.,zz)/far*1.1,3));
    for(long j=0;j<nq;j++){const Quad&Q=q[j];double X[4],Yy[4],Z[4];bool ok=true;for(int a=0;a<4;a++){F px=Q.p[a][0],py=Q.p[a][1],pz=Q.p[a][2];if(ni>1||t){F qx=px-.5f,qz=pz-.5f;for(int g=0;g<t;g++){F v=qx;qx=-qz;qz=v;}px=qx+.5f;pz=qz+.5f;}double ax=I[0]+px-cam[0],ay=I[1]+py-cam[1],az=I[2]+pz-cam[2];Z[a]=ax*f[0]+ay*f[1]+az*f[2];if(Z[a]<.08){ok=false;break;}X[a]=((ax*r[0]+ay*r[1]+az*r[2])/(Z[a]*k)+1)*.5*W;Yy[a]=(1-(ax*u[0]+ay*u[1]+az*u[2])/(Z[a]*ky))*.5*H;}
      if(!ok)continue;double mny=min(min(Yy[0],Yy[1]),min(Yy[2],Yy[3])),mxy=max(max(Yy[0],Yy[1]),max(Yy[2],Yy[3]));if(mxy<y0||mny>=y1)continue;
      for(int T=0;T<2;T++){int a=0,b2=T+1,c=T+2;double ar=(X[b2]-X[a])*(Yy[c]-Yy[a])-(X[c]-X[a])*(Yy[b2]-Yy[a]);if(fabs(ar)<1e-9)continue;if(!(Q.fl&4)&&ar>0)continue;
        int xa=max(0,(int)floor(min(X[a],min(X[b2],X[c])))),xb=min(W-1,(int)ceil(max(X[a],max(X[b2],X[c])))),ya=max(y0,(int)floor(min(Yy[a],min(Yy[b2],Yy[c])))),yb=min(y1-1,(int)ceil(max(Yy[a],max(Yy[b2],Yy[c]))));
        for(int y=ya;y<=yb;y++)for(int x=xa;x<=xb;x++){double px=x+.5,py=y+.5;double w1=((px-X[a])*(Yy[c]-Yy[a])-(X[c]-X[a])*(py-Yy[a]))/ar,w2=((X[b2]-X[a])*(py-Yy[a])-(px-X[a])*(Yy[b2]-Yy[a]))/ar,w0=1-w1-w2;if(w0<0||w1<0||w2<0)continue;double iz=w0/Z[a]+w1/Z[b2]+w2/Z[c],z=1/iz;float&d=prof[y*W+x];if(z>=d)continue;
          double g0=w0/Z[a]*z,g1=w1/Z[b2]*z,g2=w2/Z[c]*z;double U=g0*Q.uv[a][0]+g1*Q.uv[b2][0]+g2*Q.uv[c][0],Vv=g0*Q.uv[a][1]+g1*Q.uv[b2][1]+g2*Q.uv[c][1];int tx=min(31,max(0,(int)(U*32))),ty=min(31,max(0,(int)(Vv*32)));const u8*e=tex+((size_t)Q.tex*1024+ty*32+tx)*4;if(e[3]<128)continue;
          d=z;double s=1.1;bool lu=Q.fl&2;for(int q2=0;q2<3;q2++){double cc=g0*Q.c[a][q2]+g1*Q.c[b2][q2]+g2*Q.c[c][q2];double v=e[q2]*(lu?1:cc*s)*((Q.fl&1)?I[4+q2]:1);double sky=q2==0?150:q2==1?196:240;out[(y*W+x)*3+q2]=(u8)min(255.,v*(1-fog)+sky*fog);}}}}}}}

// des morceaux deja en place (les branches) : une seule instance, ecartee par sa boite
extern "C" void trace2(const Quad*q,long nq,const F*inst,const double*cam,int W,int H,double fov,double far,const u8*tex,float*prof,u8*out){trace(q,nq,inst,-1,cam,W,H,fov,far,tex,prof,out);}
