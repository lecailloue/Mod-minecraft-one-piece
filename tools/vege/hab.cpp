// Les habitants : l'ombre des creux (ao) et l'apercu (rendu), par lancer de rayons sur un arbre de boites.
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstdint>
typedef float F; struct V{F x,y,z;}; static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};} static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};} static inline V operator*(V a,F k){return{a.x*k,a.y*k,a.z*k};}
static inline F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V cr(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} static inline V un(V a){return a*(1/std::sqrt(std::max(1e-20f,dot(a,a))));}
struct T{V a,e1,e2;int q,k;}; struct N{V lo,hi;int g,d,n;};
struct Arbre{ std::vector<T> t; std::vector<N> b;
  Arbre(const F*q,long n){ for(long i=0;i<n;i++){V p[4];for(int k=0;k<4;k++)p[k]={q[i*12+k*3],q[i*12+k*3+1],q[i*12+k*3+2]};t.push_back({p[0],p[1]-p[0],p[2]-p[0],(int)i,0});t.push_back({p[0],p[2]-p[0],p[3]-p[0],(int)i,1});} fait(0,t.size()); }
  static F co(V v,int a){return a==0?v.x:a==1?v.y:v.z;}
  int fait(int i,int j){ N n;n.lo={1e9,1e9,1e9};n.hi={-1e9,-1e9,-1e9};for(int k=i;k<j;k++)for(V p:{t[k].a,t[k].a+t[k].e1,t[k].a+t[k].e2}){n.lo={std::min(n.lo.x,p.x),std::min(n.lo.y,p.y),std::min(n.lo.z,p.z)};n.hi={std::max(n.hi.x,p.x),std::max(n.hi.y,p.y),std::max(n.hi.z,p.z)};}
    int me=b.size();n.g=i;n.d=-1;n.n=j-i;b.push_back(n);if(j-i>4){V s=n.hi-n.lo;int a=s.x>s.y&&s.x>s.z?0:s.y>s.z?1:2,m=(i+j)/2;std::nth_element(t.begin()+i,t.begin()+m,t.begin()+j,[&](const T&u,const T&v){return co(u.a*3+u.e1+u.e2,a)<co(v.a*3+v.e1+v.e2,a);});int g=fait(i,m),d=fait(m,j);b[me].g=g;b[me].d=d;b[me].n=0;}return me;}
  bool touche(V o,V d,F mx,F&tt,int&q,int&k,F&u,F&v,bool vite=false)const{ int p[64],s=0;p[s++]=0;V i={1/(std::fabs(d.x)<1e-9f?1e-9f:d.x),1/(std::fabs(d.y)<1e-9f?1e-9f:d.y),1/(std::fabs(d.z)<1e-9f?1e-9f:d.z)};tt=mx;bool ok=false;
    while(s){const N&n=b[p[--s]];F x0=(n.lo.x-o.x)*i.x,x1=(n.hi.x-o.x)*i.x,y0=(n.lo.y-o.y)*i.y,y1=(n.hi.y-o.y)*i.y,z0=(n.lo.z-o.z)*i.z,z1=(n.hi.z-o.z)*i.z;F a=std::max(std::max(std::min(x0,x1),std::min(y0,y1)),std::max(std::min(z0,z1),0.f)),c=std::min(std::min(std::max(x0,x1),std::max(y0,y1)),std::min(std::max(z0,z1),tt));if(a>c)continue;
      if(n.d<0){for(int e=n.g;e<n.g+n.n;e++){const T&r=t[e];V h=cr(d,r.e2);F D=dot(r.e1,h);if(std::fabs(D)<1e-9f)continue;F f=1/D;V w=o-r.a;F uu=f*dot(w,h);if(uu<0||uu>1)continue;V qq=cr(w,r.e1);F vv=f*dot(d,qq);if(vv<0||uu+vv>1)continue;F l=f*dot(r.e2,qq);if(l>1e-3f&&l<tt){tt=l;q=r.q;k=r.k;u=uu;v=vv;ok=true;if(vite)return true;}}}
      else{p[s++]=n.g;p[s++]=n.d;}}
    return ok;} };
extern "C" void ao(const F*q,long n,const F*pts,const F*nor,long m,int nr,F R,F*out){ Arbre A(q,n); std::vector<V> d;for(int i=0;i<nr;i++){F z=std::sqrt((i+.5f)/nr),r=std::sqrt(1-z*z),a=2.39996323f*i;d.push_back({r*std::cos(a),r*std::sin(a),z});}
  #pragma omp parallel for schedule(dynamic,64)
  for(long p=0;p<m;p++){V o={pts[p*3],pts[p*3+1],pts[p*3+2]},w={nor[p*3],nor[p*3+1],nor[p*3+2]},h=std::fabs(w.y)>.9f?V{1,0,0}:V{0,1,0},t=un(cr(h,w)),b=cr(w,t);o=o+w*.30f;F s=0;for(V e:d){V D=t*e.x+b*e.y+w*e.z;F l;int a,k;F u,v;s+=A.touche(o,D,R,l,a,k,u,v)?std::pow(l/R,.7f):1;}out[p]=s/nr;} }
extern "C" void voit(const F*q,long n,const F*pts,const F*nor,long m,int nr,F R,uint8_t*out){ Arbre A(q,n); std::vector<V> d;for(int i=0;i<nr;i++){F z=std::sqrt((i+.5f)/nr),r=std::sqrt(1-z*z),a=2.39996323f*i;d.push_back({r*std::cos(a),r*std::sin(a),z});}
  #pragma omp parallel for schedule(dynamic,64)
  for(long p=0;p<m;p++){if(out[p])continue;V o={pts[p*3],pts[p*3+1],pts[p*3+2]},w={nor[p*3],nor[p*3+1],nor[p*3+2]},h=std::fabs(w.y)>.9f?V{1,0,0}:V{0,1,0},t=un(cr(h,w)),b=cr(w,t);o=o+w*.04f;for(V e:d){V D=t*e.x+b*e.y+w*e.z;F l;int a,k;F u,v;if(!A.touche(o,D,R,l,a,k,u,v)){out[p]=1;break;}}} }
extern "C" void rendu(const F*q,const F*uv,const F*nor,long n,const uint8_t*tx,int tw,int th,const F*cam,int W,int H,F fov,int ss,F sol,uint8_t*out){ Arbre A(q,n);V o={cam[0],cam[1],cam[2]},c={cam[3],cam[4],cam[5]},f=un(c-o),r=un(cr(f,{0,1,0})),h=cr(r,f);F k=std::tan(fov*.5f*3.14159265f/180);V L0=un({.2f,1,-.7f}),L1=un({-.2f,1,.7f}),S=un({-.55f,1,.42f});
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){F C[3]={0,0,0};for(int i=0;i<ss*ss;i++){F sx=(x+(i%ss+.5f)/ss-W*.5f)/(H*.5f)*k,sy=-(y+(i/ss+.5f)/ss-H*.5f)/(H*.5f)*k;V d=un(f+r*sx+h*sy);V O=o;F g=(F)y/H;F e[3]={214-22*g,214-20*g,222-22*g};F base=0;
      for(int saut=0;saut<4;saut++){F l;int a,b;F u,v;bool ok=A.touche(O,d,1e6,l,a,b,u,v);F s=d.y<-1e-5f?(sol-O.y)/d.y:1e9f;if(s>0&&s<1e8f&&(!ok||s<l)){V p=O+d*s;F l2;int a2,b2;F u2,v2;F dist=std::sqrt(p.x*p.x+p.z*p.z);F om=0;for(int j=0;j<5;j++){V D=un(S+V{.10f*std::cos(j*1.257f),0,.10f*std::sin(j*1.257f)});if(A.touche(p+V{0,.02f,0},D,200,l2,a2,b2,u2,v2,true))om+=.2f;}F m=1-.34f*om;F w=std::min(1.f,dist/90);F B[3]={206,200,196};for(int j=0;j<3;j++)e[j]=(B[j]*(1-w)+e[j]*w)*m;break;}
        if(!ok)break;const F*z=uv+a*8;int i1=b?2:1,i2=b?3:2;F U=z[0]*(1-u-v)+z[i1*2]*u+z[i2*2]*v,Q=z[1]*(1-u-v)+z[i1*2+1]*u+z[i2*2+1]*v;int tx_=std::min(tw-1,std::max(0,(int)U)),ty=std::min(th-1,std::max(0,(int)Q));const uint8_t*t=tx+(ty*tw+tx_)*4;if(t[3]<100){O=O+d*(l+.004f);continue;}
        V w={nor[a*3],nor[a*3+1],nor[a*3+2]};if(dot(w,d)>0)w=w*-1;w=un(w+V{0,.35f,0});F lu=std::min(1.f,.4f+.6f*(std::max(0.f,dot(w,L0))+std::max(0.f,dot(w,L1))));for(int j=0;j<3;j++)e[j]=std::min(255.f,t[j]*lu*1.04f);break;}
      for(int j=0;j<3;j++)C[j]+=e[j];}
    for(int j=0;j<3;j++)out[(y*W+x)*3+j]=(uint8_t)std::min(255.f,C[j]/(ss*ss));} }
