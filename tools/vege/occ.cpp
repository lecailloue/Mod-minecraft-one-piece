#include <cmath>
#include <vector>
typedef float F;
extern "C" void occ(const F*q,long n,const F*pts,const F*nor,long m,int nr,F R,F*out){ // q: n*12 coins ; ombre douce par rayons
  std::vector<F> d; for(int i=0;i<nr;i++){double z=(i+.5)/nr,r=sqrt(1-z*z),a=2.39996323*i;d.push_back(r*cos(a));d.push_back(r*sin(a));d.push_back(z);}
  std::vector<F> cen(n*4); for(long i=0;i<n;i++){F c[3]={0,0,0};for(int k=0;k<12;k++)c[k%3]+=q[i*12+k]/4;F r=0;for(int k=0;k<4;k++){F s=0;for(int j=0;j<3;j++){F e=q[i*12+k*3+j]-c[j];s+=e*e;}r=fmaxf(r,s);}cen[i*4]=c[0];cen[i*4+1]=c[1];cen[i*4+2]=c[2];cen[i*4+3]=sqrtf(r);}
  #pragma omp parallel for schedule(dynamic,16)
  for(long p=0;p<m;p++){const F*o=pts+p*3,*N=nor+p*3;F T[3],B[3];F a[3]={0,1,0};if(fabsf(N[1])>.9){a[0]=1;a[1]=0;}
    T[0]=a[1]*N[2]-a[2]*N[1];T[1]=a[2]*N[0]-a[0]*N[2];T[2]=a[0]*N[1]-a[1]*N[0];F l=sqrtf(T[0]*T[0]+T[1]*T[1]+T[2]*T[2]);for(F&v:T)v/=l;B[0]=N[1]*T[2]-N[2]*T[1];B[1]=N[2]*T[0]-N[0]*T[2];B[2]=N[0]*T[1]-N[1]*T[0];
    std::vector<long> pr;for(long i=0;i<n;i++){F s=0;for(int j=0;j<3;j++){F e=cen[i*4+j]-o[j];s+=e*e;}F L=R+cen[i*4+3];if(s<L*L)pr.push_back(i);}
    F som=0,tot=0;for(int k=0;k<nr;k++){F D[3];for(int j=0;j<3;j++)D[j]=T[j]*d[k*3]+B[j]*d[k*3+1]+N[j]*d[k*3+2];F w=d[k*3+2]*.6f+.4f;tot+=w;F best=R;
      for(long i:pr){const F*c=q+i*12;for(int t=0;t<2;t++){const F*A=c,*P1=c+3*(t+1),*P2=c+3*(t+2);F e1[3],e2[3],h[3],s_[3],qq[3];for(int j=0;j<3;j++){e1[j]=P1[j]-A[j];e2[j]=P2[j]-A[j];s_[j]=o[j]+N[j]*.03f-A[j];}
        h[0]=D[1]*e2[2]-D[2]*e2[1];h[1]=D[2]*e2[0]-D[0]*e2[2];h[2]=D[0]*e2[1]-D[1]*e2[0];F dt=e1[0]*h[0]+e1[1]*h[1]+e1[2]*h[2];if(fabsf(dt)<1e-7f)continue;F f=1/dt,u=f*(s_[0]*h[0]+s_[1]*h[1]+s_[2]*h[2]);if(u<0||u>1)continue;
        qq[0]=s_[1]*e1[2]-s_[2]*e1[1];qq[1]=s_[2]*e1[0]-s_[0]*e1[2];qq[2]=s_[0]*e1[1]-s_[1]*e1[0];F v=f*(D[0]*qq[0]+D[1]*qq[1]+D[2]*qq[2]);if(v<0||u+v>1)continue;F tt=f*(e2[0]*qq[0]+e2[1]*qq[1]+e2[2]*qq[2]);if(tt>.02f&&tt<best)best=tt;}}
      som+=w*(best/R);}
    out[p]=som/tot;}
}
