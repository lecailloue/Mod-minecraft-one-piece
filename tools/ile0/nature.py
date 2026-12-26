"""Le relief naturel de l ile 0, la copie exacte de world/Terrain.java (relief collines, rayon 800)."""
import numpy as np
def hsh(x,z,seed):
    with np.errstate(over='ignore'):
        h=(x.astype(np.int64)*374761393+z.astype(np.int64)*668265263+seed*1274126177)&0xffffffff
        h=((h^(h>>13))*1103515245)&0xffffffff
        # >>> on int32 is logical : fine on the unsigned value
    return ((h^(h>>16))&0x7fffffff)/float(0x7fffffff)
fade=lambda k:k*k*(3-2*k)
def noise(x,z,seed):
    x0=np.floor(x);z0=np.floor(z);fx=fade(x-x0);fz=fade(z-z0);x0=x0.astype(np.int64);z0=z0.astype(np.int64)
    a,b,c,d=hsh(x0,z0,seed),hsh(x0+1,z0,seed),hsh(x0,z0+1,seed),hsh(x0+1,z0+1,seed)
    t=a+(b-a)*fx;u=c+(d-c)*fx;return (t+(u-t)*fz)*2-1
def fbm(x,z,s,seed):return noise(x/s,z/s,seed)*.62+noise(x/s*2.1,z/s*2.1,seed+7)*.27+noise(x/s*4.3,z/s*4.3,seed+13)*.11
smooth=lambda v:fade(np.clip(v,0,1))
mix=lambda a,b,k:a+(b-a)*k
def distance(x,z,r=800.):
    w=np.hypot(x,z);wx=x+r*.1*noise(x/170,z/170,1)+14*noise(x/47,z/47,2);wz=z+r*.1*noise(x/170,z/170,3)+14*noise(x/47,z/47,4);e=smooth((w/r-.35)/.4)*r*.2
    wx=wx+e*noise(x/(r*.5),z/(r*.5),6);wz=wz+e*noise(x/(r*.5),z/(r*.5),8);return np.sqrt(wx*wx+wz*wz)/r*(1+.11*noise(x/260,z/260,5))
def seabed(x,z):
    trench=np.maximum(0,1-4*np.abs(noise(x/520,z/520,9003)))**2;base=-4+16*fbm(x,z,190,9001)+4*noise(x/37,z/37,9002)-18*trench;v=fbm(x,z,900,9101);k=smooth((-.08-v)/.15);re=smooth((v-.02)/.2);top=40+4*noise(x/29,z/29,9104)+3*fbm(x,z,70,9105);return mix(base+18*k,top,re)
def natural(x,z,r=800.):
    d=distance(x,z,r);t=1-d;base=63.4+4.6*smooth(t/.12);inn=smooth(t/.3);h=np.maximum(np.minimum(base,65),base+inn*(11+17*fbm(x,z,115,50)+4*fbm(x,z,34,51)))
    return np.where(d>=1,mix(63.4,seabed(x,z),np.clip((d-1)/.45,0,1)**1.15),h),d
if __name__=='__main__':
    from PIL import Image
    a=np.arange(-960,960,2.);x,z=np.meshgrid(a,a);h,d=natural(x,z);im=np.zeros(h.shape+(3,));im[...]=(40,90,170);im[h<40]=(25,60,130);k=h>=63;im[k]=np.stack([60+(h[k]-63)*4,130+(h[k]-63)*3,50+(h[k]-63)*2],1);im[(h>=63)&(h<65)]=(235,215,160)
    for v in range(-800,801,200): im[(v+960)//2,:]*=.8;im[:,(v+960)//2]*=.8
    Image.fromarray(im.clip(0,255).astype(np.uint8)).save('/tmp/ile/nat.png');print(h.max())
