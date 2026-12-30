#include <cstdlib>
// Petit lanceur de rayons pour voir l'ile sans ouvrir le jeu. g++ -O3 -march=native -ffast-math -shared -fPIC -fopenmp
#include <cmath>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <vector>
using namespace std; typedef uint8_t u8;
static const u8*OMB=nullptr; static float*PROF=nullptr;   // les plantes en relief : quels blocs font de l'ombre ; ou ecrire la distance de chaque pixel
extern "C" void reglages(const u8*o,float*p){OMB=o;PROF=p;}
struct W { const uint16_t*V; const int16_t*H; const uint16_t*T; const uint16_t*U; int N,NY,Y0; const u8*box; const u8*nb; const u8*tex; const uint16_t*tb; vector<short> top; };
// box : [id][5][6] en seiziemes, tex : [id][16][16][4]
static thread_local float VT=1,VC[3];   // le verre deja traverse : ce qu'il laisse passer, sa couleur
static bool hitcell(const W&w,int id,double*o,double*d,int*c,double&t,int&f,float*col,bool ombre=false){
  double vt=1e30;float vc[4]={0,0,0,0};
  double best=1e30;int bf=0;float bc[3];bool ok=false;
  for(int b=0;b<w.nb[id];b++){const u8*q=w.box+id*384+b*6;double t0=-1e30,t1=1e30;int ff=0;
    for(int a=0;a<3;a++){double lo=c[a]+q[a]/16.,hi=c[a]+q[a+3]/16.;if(fabs(d[a])<1e-12){if(o[a]<lo||o[a]>hi){t0=1e30;break;}continue;}double u=(lo-o[a])/d[a],v=(hi-o[a])/d[a];int s=0;if(u>v){swap(u,v);s=1;}if(u>t0){t0=u;ff=a*2+s;}t1=min(t1,v);}
    if(t0>t1||t0<1e-6||t0>=best)continue;
    double p[3];for(int a=0;a<3;a++)p[a]=o[a]+d[a]*t0-c[a];int ax=ff/2;double U,Vv;if(ax==0){U=p[2];Vv=1-p[1];}else if(ax==1){U=p[0];Vv=p[2];}else{U=p[0];Vv=1-p[1];}
    int i=min(15,max(0,(int)(U*16))),j=min(15,max(0,(int)(Vv*16)));const u8*x=w.tex+w.tb[id*64+b]*1024+(j*16+i)*4;if(x[3]<128||(x[3]<250&&w.nb[id]>1)){if(!ombre&&x[3]>20&&t0<vt){vt=t0;for(int a=0;a<4;a++)vc[a]=x[a];}continue;}best=t0;bf=ff;bc[0]=x[0];bc[1]=x[1];bc[2]=x[2];ok=true;}
  if(vt<best){float a=vc[3]/255.f;for(int q=0;q<3;q++)VC[q]+=VT*a*vc[q]*.95f;VT*=1-a;}
  if(ok){t=best;f=bf;memcpy(col,bc,12);}return ok;}
static const bool SEC=getenv("VUE_SEC")!=nullptr;   // sans l'eau, pour regarder le fond de la mer
static int cell(const W&w,int x,int y,int z,int&water){water=0;int k=x*w.N+z;int g=w.H[k];int v=0;if(y>=w.Y0&&y<w.Y0+w.NY)v=w.V[(size_t)k*w.NY+y-w.Y0];if(v>1)return v==2&&SEC?0:v;if(v==1)return 0;if(y<=g)return y==g?w.T[k]:(w.U[k]?w.U[k]:3);if(y<=62&&!SEC)return 2;return 0;}
static bool march(const W&w,double*o,double*d,double far,double&t,int&f,float*col,bool shadow){
  int c[3],st[3];double tm[3],td[3];double t0=0;
  if(o[1]>w.Y0+w.NY){if(d[1]>=0)return false;t0=(w.Y0+w.NY-o[1])/d[1];}
  double p[3];for(int a=0;a<3;a++){p[a]=o[a]+d[a]*(t0+1e-7);c[a]=(int)floor(p[a]);st[a]=d[a]>0?1:-1;td[a]=fabs(d[a])<1e-12?1e30:fabs(1/d[a]);tm[a]=fabs(d[a])<1e-12?1e30:t0+((d[a]>0?c[a]+1-p[a]:p[a]-c[a])*td[a]);}
  bool wat=false;double tw=0;
  while(true){double now=min(tm[0],min(tm[1],tm[2]));
    if(c[0]>=0&&c[2]>=0&&c[0]<w.N&&c[2]<w.N){int m=w.top[(c[0]>>4)*((w.N>>4)+1)+(c[2]>>4)];if(c[1]<=m){int wa;int id=cell(w,c[0],c[1],c[2],wa);if(id==2){if(!shadow&&!wat){wat=true;tw=now;}}else if(shadow&&OMB&&OMB[id]){double q=now+.3;int a=(int)floor((o[0]+d[0]*q)*3),b=(int)floor((o[1]+d[1]*q)*3),e=(int)floor((o[2]+d[2]*q)*3);unsigned g=(unsigned)(a*73856093^b*19349663^e*83492791);g^=g>>13;g*=1274126177u;g^=g>>16;if((g&255)<OMB[id]){t=now;f=0;return true;}}else if(id&&hitcell(w,id,o,d,c,t,f,col,shadow)){if(wat){float k=exp(-(t-tw)*.13);float s[3]={38,104,158};for(int a=0;a<3;a++)col[a]=col[a]*k*.75+s[a]*(1-k*.75);}return true;}}else if(d[1]>=0&&shadow&&c[1]>w.Y0+w.NY)return false;}
    else if((c[0]<0&&d[0]<0)||(c[2]<0&&d[2]<0)||(c[0]>=w.N&&d[0]>0)||(c[2]>=w.N&&d[2]>0))return false;
    if(c[1]<w.Y0-30)return false;if(d[1]>0&&c[1]>w.Y0+w.NY)return false;
    int a=tm[0]<tm[1]?(tm[0]<tm[2]?0:2):(tm[1]<tm[2]?1:2);if(tm[a]>far)return false;c[a]+=st[a];tm[a]+=td[a];}}
extern "C" void rendu(const uint16_t*V,const int16_t*H,const uint16_t*T,const uint16_t*U,int N,int NY,int Y0,const u8*box,const u8*nb,const u8*tex,const uint16_t*tb,const double*cam,int w_,int h_,double fov,double far,u8*out){
  W w{V,H,T,U,N,NY,Y0,box,nb,tex,tb};int M=(N>>4)+1;w.top.assign(M*M,62);
  #pragma omp parallel for schedule(dynamic,16)
  for(int x=0;x<N;x++)for(int z=0;z<N;z++){int k=x*N+z;int m=H[k];const uint16_t*c=V+(size_t)k*NY;for(int y=NY-1;y+Y0>m;y--)if(c[y]>1){m=y+Y0;break;}short&q=w.top[(x>>4)*M+(z>>4)];
    #pragma omp critical
    {if(m>q)q=m;}}
  double f[3]={cam[3]-cam[0],cam[4]-cam[1],cam[5]-cam[2]},l=sqrt(f[0]*f[0]+f[1]*f[1]+f[2]*f[2]);for(double&v:f)v/=l;double r[3]={-f[2],0,f[0]};l=sqrt(r[0]*r[0]+r[2]*r[2]);r[0]/=l;r[2]/=l;double u[3]={-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]};double S[3]={-.5,.72,.48};l=sqrt(.25+.72*.72+.48*.48);for(double&v:S)v/=l;double k=tan(fov*M_PI/360);
  #pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<h_;j++)for(int i=0;i<w_;i++){double a=(2*(i+.5)/w_-1)*k,b=(1-2*(j+.5)/h_)*k*h_/w_;double d[3];for(int q=0;q<3;q++)d[q]=f[q]+r[q]*a+u[q]*b;double n=sqrt(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);for(double&v:d)v/=n;double o[3]={cam[0],cam[1],cam[2]};
    double t;int fc;float c[3];float sky[3]={(float)(150-60*max(0.,d[1])),(float)(196-40*max(0.,d[1])),240};
    if(PROF)PROF[j*w_+i]=1e9;VT=1;VC[0]=VC[1]=VC[2]=0;
    if(march(w,o,d,far,t,fc,c,false)){if(PROF)PROF[j*w_+i]=t*(d[0]*f[0]+d[1]*f[1]+d[2]*f[2]);float sh[6]={.80,.72,1.,.5,.70,.86};float s=sh[fc];double p[3]={o[0]+d[0]*t,o[1]+d[1]*t,o[2]+d[2]*t};double nn[3]={0,0,0};nn[fc/2]=(fc&1)?1:-1;s=nn[1]>0?1.:nn[1]<0?.5:(fc/2==0?.72:.84);double dot=nn[0]*S[0]+nn[1]*S[1]+nn[2]*S[2];bool lit=dot>0;if(lit){double q[3]={p[0]+nn[0]*.01,p[1]+nn[1]*.01,p[2]+nn[2]*.01};double tt;int ff;float cc[3];lit=!march(w,q,S,140,tt,ff,cc,true);}s*=lit?1.12:.62;float fog=1-exp(-pow(t/far*1.1,3));for(int q=0;q<3;q++)c[q]=min(255.f,c[q]*s)*(1-fog)+sky[q]*fog;}
    else if(d[1]<-.002){c[0]=38;c[1]=104;c[2]=158;float fog=min(1.,.4+.0*t);for(int q=0;q<3;q++)c[q]=c[q]*(1-fog)+sky[q]*fog;}
    else memcpy(c,sky,12);
    for(int q=0;q<3;q++)c[q]=c[q]*VT+VC[q];
    for(int q=0;q<3;q++)out[(j*w_+i)*3+q]=(u8)min(255.f,max(0.f,c[q]));}
}
// L'ombre portee sur ce que les plantes en relief viennent de dessiner (avant : la profondeur d'avant elles) : la meme lumiere que les murs.
extern "C" void ombrer(const uint16_t*V,const int16_t*H,const uint16_t*T,const uint16_t*U,int N,int NY,int Y0,const u8*box,const u8*nb,const u8*tex,const uint16_t*tb,const double*cam,int w_,int h_,double fov,const float*avant,const float*prof,u8*out){
  W w{V,H,T,U,N,NY,Y0,box,nb,tex,tb};int M=(N>>4)+1;w.top.assign(M*M,(short)(Y0+NY));
  double f[3]={cam[3]-cam[0],cam[4]-cam[1],cam[5]-cam[2]},l=sqrt(f[0]*f[0]+f[1]*f[1]+f[2]*f[2]);for(double&v:f)v/=l;double r[3]={-f[2],0,f[0]};l=sqrt(r[0]*r[0]+r[2]*r[2]);r[0]/=l;r[2]/=l;double u[3]={-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]};double S[3]={-.5,.72,.48};l=sqrt(.25+.72*.72+.48*.48);for(double&v:S)v/=l;double k=tan(fov*M_PI/360);
  #pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<h_;j++)for(int i=0;i<w_;i++){float z=prof[j*w_+i];if(z>avant[j*w_+i]-1e-4||z>400)continue;double a=(2*(i+.5)/w_-1)*k,b=(1-2*(j+.5)/h_)*k*h_/w_;double p[3];for(int q=0;q<3;q++)p[q]=cam[q]+(f[q]+r[q]*a+u[q]*b)*z+S[q]*1.1;
    double tt;int ff;float cc[3];if(march(w,p,S,140,tt,ff,cc,true))for(int q=0;q<3;q++)out[(j*w_+i)*3+q]=(u8)(out[(j*w_+i)*3+q]*(q==2?.62:.56));}
}
// Un joueur a pied : d'ou peut-on aller en montant au plus « pas » blocs a la fois ? haut = [id][2] : hauteur d'entree et de sortie en seiziemes, 0 = on passe a travers.
extern "C" long marche(const uint16_t*V,const int16_t*H,int N,int NY,int Y0,const u8*haut,const int*dep,double pas,double chute,const int*bb,u8*bits){
  auto id=[&](int x,int y,int z)->int{int k=x*N+z;int v=(y>=Y0&&y<Y0+NY)?V[(size_t)k*NY+y-Y0]:0;if(v>1)return v;if(v==1)return 0;if(y<=H[k])return 3;return y<=62?2:0;};
  auto in=[&](int i)->int{return i==0?0:haut[i*2];};auto out=[&](int i)->int{return i==0?0:haut[i*2+1];};
  vector<int> q;long n=0;auto put=[&](int x,int y,int z){size_t b=((size_t)(x*N+z))*NY+y-Y0;if(bits[b>>3]>>(b&7)&1)return;bits[b>>3]|=1<<(b&7);n++;q.push_back(x);q.push_back(y);q.push_back(z);};
  put(dep[0],dep[1],dep[2]);static const int dx[4]={1,-1,0,0},dz[4]={0,0,1,-1};
  for(size_t p=0;p<q.size();p+=3){int x=q[p],y=q[p+1],z=q[p+2];double h=y+out(id(x,y,z))/16.,bas=y+in(id(x,y,z))/16.;
    for(int d=0;d<4;d++){int a=x+dx[d],c=z+dz[d];if(a<bb[0]||c<bb[1]||a>bb[2]||c>bb[3])continue;
      for(int yy=y+2;yy>=y-3&&yy>Y0;yy--){int i=id(a,yy,c);if(i==2)break;int t=in(i);if(!t)continue;double g=yy+t/16.;if(t>16)break;if(g-h>pas||bas-(yy+out(i)/16.)>chute)break;if(in(id(a,yy+1,c))||in(id(a,yy+2,c)))break;if(yy>y&&g-h>.19&&(in(id(x,y+3,z))))break;put(a,yy,c);break;}}}
  return n;}
