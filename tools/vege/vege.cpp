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
static const int RONDEUR[14]={3,4,4,5,6,7,8,9,10,11,12,13,14,16};
static int idd(int x,int y,int z){if(x<0||z<0||x>=M.N||z>=M.N||y<M.Y0||y>=M.Y0+M.NY)return 0;return M.V[(size_t)(x*M.N+z)*M.NY+y-M.Y0];}
static bool branche(int x,int y,int z,int&e,int&p,int&r){int i=idd(x,y,z);if(i<2||!M.ess[i])return false;e=M.ess[i];p=M.par[i];r=M.ray[i];return true;}
static bool plein(int x,int y,int z){int i=idd(x,y,z);if(i>1)return !M.ess[i]&&M.ray[i]==255;if(i==1)return false;return y<=M.H[x*M.N+z];}
static int DX(int k){return k%3-1;} static int DY(int k){return k/9-1;} static int DZ(int k){return k/3%3-1;}
static unsigned hash3(int x,int y,int z){unsigned h=(unsigned)(x*374761393+y*668265263+z*1274126177);h=(h^(h>>16))*0x85ebca6bu;h=(h^(h>>13))*0xc2b2ae35u;return h^(h>>16);}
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
// ------------------------------------------------------------------ des cubes : le bois est taille dans une grille de demi-blocs (gros troncs) ou de quarts de bloc (rameaux)
struct Seg{V3 p[5];F r[5];int n;F pas;V3 b0,b1;int e;bool ok;};
static F gros(int ray){return ray>=5?.5f:.25f;}
static Seg segment(int x,int y,int z){Seg g;g.ok=true;Noeud s=Calc::noeud(x,y,z);g.e=s.e;g.pas=gros(s.ray);g.n=0;V3 c0,a0;F r0;int e,q,r;bool pa=s.par!=13&&branche(x+DX(s.par),y+DY(s.par),z+DZ(s.par),e,q,r);
  if(pa){Noeud p=Calc::noeud(x+DX(s.par),y+DY(s.par),z+DZ(s.par));c0=p.p;if(p.ex==x&&p.ey==y&&p.ez==z&&p.enfant){a0=p.axe;r0=p.r;}else{a0=unit(s.p-p.p);r0=min(p.r,s.r*1.3f);}}else{c0=s.p-V3{0,1.f,0};a0=V3{0,1,0};r0=s.r*1.15f;}
  F L=len(s.p-c0);for(int i=0;i<3;i++){F t=i*.5f,t2=t*t,t3=t2*t;g.p[g.n]=c0*(2*t3-3*t2+1)+a0*(L*(t3-2*t2+t))+s.p*(3*t2-2*t3)+s.axe*(L*(t3-t2));g.r[g.n++]=r0+(s.r-r0)*t;}
  if(!s.enfant){V3 d=unit(s.p-c0);bool sol=plein(x,y-1,z);g.p[g.n]=sol?s.p+V3{d.x*.6f,-.5f,d.z*.6f}:s.p+d*.5f;g.r[g.n++]=s.r*.6f;}
  F m=0;g.b0=g.b1=g.p[0];for(int i=0;i<g.n;i++){m=max(m,g.r[i]);g.b0={min(g.b0.x,g.p[i].x),min(g.b0.y,g.p[i].y),min(g.b0.z,g.p[i].z)};g.b1={max(g.b1.x,g.p[i].x),max(g.b1.y,g.p[i].y),max(g.b1.z,g.p[i].z)};}m=max(m*1.12f,g.pas*.72f);g.b0=g.b0-V3{m,m,m};g.b1=g.b1+V3{m,m,m};return g;}
static F alea4(int a,int b,int c,int k){return ((hash3(a+k*31,b-k*17,c+k*7)>>8)&1023)/1023.f;}
static bool dedans(const Seg&g,V3 v){if(!g.ok)return false;F q=g.pas;int a=(int)floorf(v.x/q+1e-3f),b=(int)floorf(v.y/q+1e-3f),c=(int)floorf(v.z/q+1e-3f);V3 o={(a+.5f)*q,(b+.5f)*q,(c+.5f)*q};if(o.x<g.b0.x||o.y<g.b0.y||o.z<g.b0.z||o.x>g.b1.x||o.y>g.b1.y||o.z>g.b1.z)return false;F bruit=1+.20f*(alea4(a,b,c,9)-.5f);
  for(int i=0;i+1<g.n;i++){V3 d=g.p[i+1]-g.p[i],w=o-g.p[i];F l=dot(d,d),t=l<1e-9f?0:min(1.f,max(0.f,dot(w,d)/l));V3 e=w-d*t;F r=max((g.r[i]+(g.r[i+1]-g.r[i])*t)*bruit,q*.62f);if(dot(e,e)<=r*r)return true;}return false;}
// Les faces d'un meme plan, reunies en rectangles qui restent dans leur bloc. (a, b, c) : le petit cube, d : le cote, q : sa taille.
static const F SH[6]={.6f,.6f,.5f,1.f,.8f,.8f};
static void rect(vector<Quad>&o,int d,F plan,F u0,F u1,F v0,F v1,int tex,const F tone[3],bool tourne){Quad q;q.tex=tex;q.fl=0;int ax=d>>1;static const F A[4]={0,1,1,0},B[4]={0,0,1,1};bool inv=(d==1||d==4);   // u : z pour x, x sinon ; v : z pour y, y sinon
  F fu=floorf(u0+1e-4f),fv=floorf(v0+1e-4f);for(int k=0;k<4;k++){int K=(inv!=(d==2))?3-k:k;if(d==3||d==2)K=d==3?3-k:k;F u=u0+(u1-u0)*A[K],v=v0+(v1-v0)*B[K];V3 p=ax==0?V3{plan,v,u}:ax==1?V3{u,plan,v}:V3{u,v,plan};q.p[k][0]=p.x;q.p[k][1]=p.y;q.p[k][2]=p.z;F tu=u-fu,tv=v-fv;if(tourne){tu=1-tu;}q.uv[k][0]=tu;q.uv[k][1]=1-tv;for(int a=0;a<3;a++)q.c[k][a]=min(1.f,tone[a]*SH[d]);}
  o.push_back(q);}
static const int ND[6][3]={{-1,0,0},{1,0,0},{0,-1,0},{0,1,0},{0,0,-1},{0,0,1}};
static int floordiv(int a,int b){return a>=0?a/b:-((-a+b-1)/b);}
static void canne(vector<Quad>&o,int x,int y,int z){Noeud s=Calc::noeud(x,y,z);F w=s.r>.2f?.375f:s.r>.12f?.25f:.1875f;V3 c={x+floorf((.5f+.44f*(alea4(x,0,z,5)-.5f))*16)/16,y+.5f,z+floorf((.5f+.44f*(alea4(x,0,z,6)-.5f))*16)/16};F t=.92f+.14f*alea(x,y,z,6);F tone[3]={t,t,t};
  for(int d=0;d<6;d++){if(d==2)continue;if(d==3&&s.enfant)continue;V3 n={(F)ND[d][0],(F)ND[d][1],(F)ND[d][2]};V3 u=d==0?V3{0,0,1}:d==1?V3{0,0,-1}:d==4?V3{-1,0,0}:V3{1,0,0},v=d==3?V3{0,0,-1}:V3{0,1,0};Quad q;q.tex=s.e;q.fl=0;static const int A[4]={-1,1,1,-1},B[4]={-1,-1,1,1};
    for(int k=0;k<4;k++){V3 p=c+n*(d==3?.5f:w*.5f)+u*(w*.5f*A[k])+v*((d==3?w*.5f:.5f)*B[k]);q.p[k][0]=p.x;q.p[k][1]=p.y;q.p[k][2]=p.z;q.uv[k][0]=.5f+A[k]*w*.5f;q.uv[k][1]=d==3?.5f+B[k]*w*.5f:(B[k]>0?0:1);for(int a=0;a<3;a++)q.c[k][a]=min(1.f,t*SH[d]);}o.push_back(q);}
  F W=w+.0625f;Quad q;for(int d=0;d<6;d++){V3 n={(F)ND[d][0],(F)ND[d][1],(F)ND[d][2]};V3 u=d==0?V3{0,0,1}:d==1?V3{0,0,-1}:d==4?V3{-1,0,0}:V3{1,0,0},v=d==3?V3{0,0,-1}:d==2?V3{0,0,1}:V3{0,1,0};V3 m=c+V3{0,.44f,0};static const int A[4]={-1,1,1,-1},B[4]={-1,-1,1,1};q.tex=s.e;q.fl=0;F hy=.047f;
    for(int k=0;k<4;k++){V3 p=m+n*(d==2||d==3?hy:W*.5f)+u*(W*.5f*A[k])+v*((d==2||d==3?W*.5f:hy)*B[k]);q.p[k][0]=p.x;q.p[k][1]=p.y;q.p[k][2]=p.z;q.uv[k][0]=.5f+A[k]*.2f;q.uv[k][1]=B[k]>0?.0f:.0625f;for(int a=0;a<3;a++)q.c[k][a]=min(1.f,SH[d]);}o.push_back(q);}}
static void dessine(vector<Quad>&o,int x,int y,int z){int e0,p0,r0;branche(x,y,z,e0,p0,r0);if(e0==7){canne(o,x,y,z);return;}Seg g=segment(x,y,z),pa;pa.ok=false;int e,p,r;if(p0!=13&&branche(x+DX(p0),y+DY(p0),z+DZ(p0),e,p,r))pa=segment(x+DX(p0),y+DY(p0),z+DZ(p0));
  vector<Seg> fils;for(int k=0;k<27;k++)if(k!=13&&branche(x+DX(k),y+DY(k),z+DZ(k),e,p,r)&&p==26-k&&gros(r)>=g.pas)fils.push_back(segment(x+DX(k),y+DY(k),z+DZ(k)));
  F q=g.pas;int m=q>.3f?2:4,a0=(int)floorf(g.b0.x/q),b0=(int)floorf(g.b0.y/q),c0=(int)floorf(g.b0.z/q),na=(int)floorf(g.b1.x/q)-a0+1,nb=(int)floorf(g.b1.y/q)-b0+1,nc=(int)floorf(g.b1.z/q)-c0+1;
  vector<u8> S((na+2)*(nb+2)*(nc+2),0),V6(na*nb*nc,0);auto at=[&](int a,int b,int c)->u8&{return S[((a+1)*(nb+2)+b+1)*(nc+2)+c+1];};
  for(int a=-1;a<=na;a++)for(int b=-1;b<=nb;b++)for(int c=-1;c<=nc;c++){V3 v={(a+a0+.5f)*q,(b+b0+.5f)*q,(c+c0+.5f)*q};u8 e=dedans(g,v)&&!dedans(pa,v)?1:dedans(pa,v)?2:0;if(!e)for(auto&f:fils)if(dedans(f,v)){e=3;break;}if(e==1&&plein((int)floorf(v.x),(int)floorf(v.y),(int)floorf(v.z)))e=4;at(a,b,c)=e;}
  for(int d=0;d<6;d++){int ax=d>>1;fill(V6.begin(),V6.end(),0);auto vu=[&](int a,int b,int c)->u8&{return V6[(a*nb+b)*nc+c];};
    for(int a=0;a<na;a++)for(int b=0;b<nb;b++)for(int c=0;c<nc;c++)vu(a,b,c)=at(a,b,c)==1&&at(a+ND[d][0],b+ND[d][1],c+ND[d][2])==0;
    int ua=ax==0?0:1,uc=ax==0?1:0,vb=ax==1?0:1,vc=ax==1?1:0;   // le pas en u et en v
    for(int a=0;a<na;a++)for(int b=0;b<nb;b++)for(int c=0;c<nc;c++){if(!vu(a,b,c))continue;int u=ax==0?c+c0:a+a0,v=ax==1?c+c0:b+b0,L=1,H=1;auto ok=[&](int i,int k){int A=a+ua*i,B=b+vb*k,C=c+uc*i+vc*k;return A<na&&B<nb&&C<nc&&vu(A,B,C);};
      while(floordiv(u+L,m)==floordiv(u,m)&&ok(L,0))L++;while(floordiv(v+H,m)==floordiv(v,m)){bool t=true;for(int i=0;i<L&&t;i++)t=ok(i,H);if(!t)break;H++;}
      for(int i=0;i<L;i++)for(int k=0;k<H;k++)vu(a+ua*i,b+vb*k,c+uc*i+vc*k)=0;
      F t=.84f+.24f*alea4(a+a0,b+b0,c+c0,11);F tone[3]={t,t,t};if(d==3&&q>.3f&&g.e<=3&&alea4(a+a0,b+b0,c+c0,13)<.45f){tone[0]*=.74f;tone[1]*=1.08f;tone[2]*=.56f;}
      int pl=(ax==0?a+a0:ax==1?b+b0:c+c0)+(d&1);rect(o,d,pl*q,u*q,(u+L)*q,v*q,(v+H)*q,g.e,tone,false);}}}
// ------------------------------------------------------------------ les feuillages : des cubes d'un demi-bloc, serres ou aeres selon l'essence ; ceux du bord depassent
static const u8*FE;static const F*FP;static int GX,GZ;  // FE : la sorte de chaque bloc ; FP : par sorte, 16 nombres : plein, depasse, grain, nb de teintes, 4 x rvb
static int sorte(int x,int y,int z){int i=idd(x,y,z);return i>1?FE[i]:0;}
static F reseau(int i,int k,int g){unsigned v=(unsigned)i*374761393u+(unsigned)k*668265263u+(unsigned)g*1274126177u;v=(v^(v>>13))*1103515245u;return((v^(v>>16))&1023)/1023.f;}
static F bruit2(F x,F z,int g){int i=(int)floorf(x),k=(int)floorf(z);F a=x-i,b=z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);return(reseau(i,k,g)*(1-a)+reseau(i+1,k,g)*a)*(1-b)+(reseau(i,k+1,g)*(1-a)+reseau(i+1,k+1,g)*a)*b;}
static bool cube(int a,int b,int c){int x=a>>1,y=b>>1,z=c>>1;int t=sorte(x,y,z);return t&&alea4(a,b,c,21)<FP[t*16];}
static void feuillage(vector<Quad>&o,int x,int y,int z){int t=sorte(x,y,z);const F*P=FP+t*16;F X=x+GX,Y=y,Z=z+GZ,g=P[2];F n=bruit2(X/g+Y/(g*2),Z/g-Y/(g*2),1);n=min(.999f,max(0.f,(n-.5f)*1.6f+.5f));int nt=(int)P[3];int couv=0;for(int k=1;k<4;k++)couv+=sorte(x,y+k,z)>0;
  auto ton=[&](int a,int b,int c,F*tone){F f=min(.999f,max(0.f,n+.34f*(alea4(a,b,c,22)-.5f)))*(nt-1);int i=(int)f;f-=i;F k=(.90f+.14f*alea4(a,b,c,23))*(1-.07f*couv);for(int q=0;q<3;q++)tone[q]=(P[4+i*3+q]*(1-f)+P[4+min(nt-1,i+1)*3+q]*f)*k;};
  auto une=[&](int a,int b,int c,int d){int A=a+ND[d][0],B=b+ND[d][1],C=c+ND[d][2];return !cube(A,B,C)&&!plein(A>>1,B>>1,C>>1);};
  bool la[8];for(int i=0;i<8;i++)la[i]=cube(x*2+(i&1),y*2+(i>>1&1),z*2+(i>>2));
  // un rectangle de 1, 2 ou 4 cubes ; l'image se lit en place, retournee une fois sur deux
  auto pan=[&](int a,int b,int c,int d,int L,int H){int ax=d>>1;F q[3],tone[3]={0,0,0};for(int i=0;i<L;i++)for(int k=0;k<H;k++){ton(a+(ax==0?0:i),b+(ax==1?0:k),c+(ax==0?i:ax==1?k:0),q);for(int e=0;e<3;e++)tone[e]+=q[e]/(L*H);}
    int u=ax==0?c:a,v=ax==1?c:b,p=(ax==0?a:ax==1?b:c)+(d&1);rect(o,d,p*.5f,u*.5f,(u+L)*.5f,v*.5f,(v+H)*.5f,7+t,tone,alea4(a*3+d,b,c,24)<.5f);};
  for(int d=0;d<6;d++){int ax=d>>1;
    for(int e=0;e<2;e++){bool m[2][2];auto pos=[&](int i,int k,int&a,int&b,int&c){a=x*2+(ax==0?e:i);b=y*2+(ax==1?e:k);c=z*2+(ax==0?i:ax==1?k:e);};
      for(int i=0;i<2;i++)for(int k=0;k<2;k++){int a,b,c;pos(i,k,a,b,c);m[i][k]=la[(a&1)|(b&1)<<1|(c&1)<<2]&&une(a,b,c,d);}
      for(int k=0;k<2;k++)for(int i=0;i<2;i++){if(!m[i][k])continue;int L=i==0&&m[1][k]?2:1,H=1;if(k==0&&m[i][1]&&(L==1||m[1][1]))H=2;for(int f=0;f<L;f++)for(int h=0;h<H;h++)m[i+f][k+h]=false;int a,b,c;pos(i,k,a,b,c);pan(a,b,c,d,L,H);}}}
  for(int i=0;i<8;i++){if(!la[i])continue;int a=x*2+(i&1),b=y*2+(i>>1&1),c=z*2+(i>>2);   // les cubes qui depassent du bord
    for(int d=0;d<6;d++){int A=a+ND[d][0],B=b+ND[d][1],C=c+ND[d][2];if((A>>1)==x&&(B>>1)==y&&(C>>1)==z)continue;if(idd(A>>1,B>>1,C>>1)>1||plein(A>>1,B>>1,C>>1))continue;if(alea4(A,B,C,25)<P[1])for(int e=0;e<6;e++)if(e!=(d^1)&&une(A,B,C,e))pan(A,B,C,e,1,1);}}}
static vector<Quad> SORTIE;
extern "C" long bois(const uint16_t*V,const int16_t*H,int N,int NY,int Y0,const u8*ess,const u8*par,const u8*ray,const u8*fe,const F*fp,int gx,int gz,const int*cases,long n){M={V,H,N,NY,Y0,ess,par,ray};FE=fe;FP=fp;GX=gx;GZ=gz;SORTIE.clear();
  #pragma omp parallel
  {vector<Quad> o;
   #pragma omp for schedule(dynamic,256)
   for(long i=0;i<n;i++){int x=cases[i*3],y=cases[i*3+1],z=cases[i*3+2];if(sorte(x,y,z))feuillage(o,x,y,z);else dessine(o,x,y,z);}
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
