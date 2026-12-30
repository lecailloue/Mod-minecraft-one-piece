#include <math.h>
#include <stdlib.h>
// une facette est-elle vue du dehors ? n points (3 par facette), sa normale ; T : m triangles (9 float)
static int touche(const float*o,const float*d,const float*T,long m){
 for(long i=0;i<m;i++){const float*t=T+9*i;float e1x=t[3]-t[0],e1y=t[4]-t[1],e1z=t[5]-t[2],e2x=t[6]-t[0],e2y=t[7]-t[1],e2z=t[8]-t[2];
  float hx=d[1]*e2z-d[2]*e2y,hy=d[2]*e2x-d[0]*e2z,hz=d[0]*e2y-d[1]*e2x,a=e1x*hx+e1y*hy+e1z*hz;if(a>-1e-7f&&a<1e-7f)continue;float f=1/a,sx=o[0]-t[0],sy=o[1]-t[1],sz=o[2]-t[2],u=f*(sx*hx+sy*hy+sz*hz);if(u<0||u>1)continue;
  float qx=sy*e1z-sz*e1y,qy=sz*e1x-sx*e1z,qz=sx*e1y-sy*e1x,v=f*(d[0]*qx+d[1]*qy+d[2]*qz);if(v<0||u+v>1)continue;float l=f*(e2x*qx+e2y*qy+e2z*qz);if(l>1e-3f)return 1;}
 return 0;}
void voir(const float*P,const float*N,long nf,int np,const float*T,long m,int rays,int*out){
 #pragma omp parallel for schedule(dynamic,16)
 for(long f=0;f<nf;f++){const float*n=N+3*f;float ux,uy,uz;if(fabsf(n[1])<.9f){ux=n[2];uy=0;uz=-n[0];}else{ux=0;uy=-n[2];uz=n[1];}float l=sqrtf(ux*ux+uy*uy+uz*uz);ux/=l;uy/=l;uz/=l;float vx=n[1]*uz-n[2]*uy,vy=n[2]*ux-n[0]*uz,vz=n[0]*uy-n[1]*ux;int ok=0;
  for(int r=0;r<rays&&!ok;r++)for(int p=0;p<np&&!ok;p++){double z=1-(r+.5)/rays*.97,s=sqrt(1-z*z),a=r*2.399963+p*1.3+f*.7;float cx=s*cos(a),cy=s*sin(a);float d[3]={ux*cx+vx*cy+n[0]*(float)z,uy*cx+vy*cy+n[1]*(float)z,uz*cx+vz*cy+n[2]*(float)z},o[3];for(int k=0;k<3;k++)o[k]=P[3*(np*f+p)+k]+n[k]*.02f;if(!touche(o,d,T,m))ok=1;}
  out[f]=ok;}
}
