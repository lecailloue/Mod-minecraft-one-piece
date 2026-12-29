// Le maillage des arbres sculptes : des voxels d'un quart de bloc, reunis en rectangles de meme ton qui restent dans leur bloc.
#include <cstdint>
#include <vector>
#include <cstring>
using namespace std; typedef uint8_t u8;
struct Face{int32_t x,y,z;u8 d,plan,u0,u1,v0,v1,tex,ton;};
static vector<Face> S;
// m : matiere de chaque voxel (0 vide) ; t : le ton de l'air autour (0..255) ; b : le ton propre du voxel ; dimensions multiples de 4
extern "C" long maille(const u8*m,const u8*t,const u8*b,int nx,int ny,int nz,int niveaux){S.clear();auto id=[&](int x,int y,int z){return((size_t)x*ny+y)*nz+z;};static const int D[6][3]={{-1,0,0},{1,0,0},{0,-1,0},{0,1,0},{0,0,-1},{0,0,1}};
  for(int X=0;X<nx;X+=4)for(int Y=0;Y<ny;Y+=4)for(int Z=0;Z<nz;Z+=4)for(int d=0;d<6;d++){int ax=d>>1;for(int p=0;p<4;p++){int k[4][4];bool any=false;   // k[v][u] : matiere et ton
      for(int v=0;v<4;v++)for(int u=0;u<4;u++){int x=X+(ax==0?p:u),y=Y+(ax==1?p:v),z=Z+(ax==0?u:ax==1?v:p);k[v][u]=0;u8 a=m[id(x,y,z)];if(!a)continue;int xx=x+D[d][0],yy=y+D[d][1],zz=z+D[d][2];bool dans=xx>=0&&yy>=0&&zz>=0&&xx<nx&&yy<ny&&zz<nz;if(dans&&m[id(xx,yy,zz)])continue;int q=dans?t[id(xx,yy,zz)]:255;q=q*b[id(x,y,z)]/255;q=(q*niveaux+127)/255;k[v][u]=a<<8|(q<1?1:q);any=true;}
      if(!any)continue;for(int v=0;v<4;v++)for(int u=0;u<4;u++){int e=k[v][u];if(!e)continue;int l=1,h=1;while(u+l<4&&k[v][u+l]==e)l++;for(;v+h<4;h++){bool ok=true;for(int i=0;i<l;i++)ok&=k[v+h][u+i]==e;if(!ok)break;}for(int i=0;i<l;i++)for(int j=0;j<h;j++)k[v+j][u+i]=0;S.push_back({X>>2,Y>>2,Z>>2,(u8)d,(u8)(p+(d&1)),(u8)u,(u8)(u+l),(u8)v,(u8)(v+h),(u8)((e>>8)-1),(u8)(e&255)});}}}
  return S.size();}
// le coeur des feuillages : des feuilles sombres, un demi-bloc derriere les autres, que l'on devine par les trous
extern "C" long coeur(const u8*m,const u8*c,int nx,int ny,int nz,int ton){auto id=[&](int x,int y,int z){return((size_t)x*ny+y)*nz+z;};static const int D[6][3]={{-1,0,0},{1,0,0},{0,-1,0},{0,1,0},{0,0,-1},{0,0,1}};
  for(int X=0;X<nx;X+=4)for(int Y=0;Y<ny;Y+=4)for(int Z=0;Z<nz;Z+=4)for(int d=0;d<6;d++){int ax=d>>1;for(int p=0;p<4;p++){bool k[4][4];bool any=false;
      for(int v=0;v<4;v++)for(int u=0;u<4;u++){int x=X+(ax==0?p:u),y=Y+(ax==1?p:v),z=Z+(ax==0?u:ax==1?v:p);k[v][u]=false;if(!c[id(x,y,z)])continue;int xx=x+D[d][0],yy=y+D[d][1],zz=z+D[d][2];if(xx<0||yy<0||zz<0||xx>=nx||yy>=ny||zz>=nz||c[id(xx,yy,zz)]||m[id(xx,yy,zz)]==1)continue;k[v][u]=true;any=true;}
      if(!any)continue;for(int v=0;v<4;v++)for(int u=0;u<4;u++){if(!k[v][u])continue;int l=1,h=1;while(u+l<4&&k[v][u+l])l++;for(;v+h<4;h++){bool ok=true;for(int i=0;i<l;i++)ok&=k[v+h][u+i];if(!ok)break;}for(int i=0;i<l;i++)for(int j=0;j<h;j++)k[v+j][u+i]=false;S.push_back({X>>2,Y>>2,Z>>2,(u8)d,(u8)(p+(d&1)),(u8)u,(u8)(u+l),(u8)v,(u8)(v+h),1,(u8)(ton+(d==3)-(d==2))});}}}
  return S.size();}
extern "C" void copie(Face*o){memcpy(o,S.data(),S.size()*sizeof(Face));}
