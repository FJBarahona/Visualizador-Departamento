# lado oeste: lote verde, muro con baranda, calle de arriba y sus casas
from geo import *
import lib, geo
zu=lambda x:np.interp(x,(-70,-57,-40,-32,-26,-18,-10,2),(8.6,7.4,5.5,4.75,4.35,4.25,4.3,4.45)).astype(np.float32)
MU=[(-12.7,.05,1.35),(-13.8,.05,1.75),(-15.2,.10,2.45),(-16.6,.20,3.05),(-18.0,.7,3.6),(-18.7,1.6,3.9),(-18.5,2.8,4.1),(-16.96,3.86,4.24),(-14.23,5.0,4.26),(-11.29,6.24,4.28),(-9.26,7.06,4.31),(-7.46,7.62,4.33),(-5.89,8.2,4.36),(-3.6,8.65,4.39),(1.5,9.0,4.45)]
MUX=[(*[float(k) for k in FP(u,v)],z) for u,v,z in MU]
_vm=lambda u:np.interp(u,[m[0] for m in MU[6:]],[m[1] for m in MU[6:]])
def dentro(u,v): return (v>0)&(v<np.where(u<-16.96,np.interp(u,(-18.7,-18.0,-16.96),(1.6,2.9,3.86)),_vm(u)))&(v>np.interp(u,(-18.7,-18,-16.6,-12.7),(1.6,.7,.2,.0)))&(u>-18.7)
_calle=geo.piso
def piso(x,y):
    u,v=FU(x,y); q=np.clip(v/np.maximum(_vm(u),1),0,1); lote=(CALZ(u)+.12)*(1-q)+(2.5+np.interp(u,(-18,-15,-13,-9,-3),(1.3,.45,.15,.02,-.1)))*q+.25*np.sin(np.clip(q*3.14,0,3.14))
    f=np.clip((v+2.2)/4.8,0,1); f=f*f*(3-2*f); arr=CALZ(u)*(1-f)+zu(x)*f; z=_calle(x,y); r=np.where((v<=0)&(u>-20),z,np.where(dentro(u,v),lote,np.where(v>-4.6,arr,z))); return r.astype(np.float32)
CAS=[(-1,-11.5),(-7.8,-11.3),(-12.43,-10.75),(-14.84,-10.55),(-17.31,-9.75),(-20.16,-8.5),(-28.49,-4.95),(-32.51,-1.6),(-45,3.2),(-62,6)]
def prof_oe(D):
    geo.lib.piso=piso; t,_=rayo(P1,D); geo.lib.piso=_calle; c=np.maximum(np.hypot(D[...,0],D[...,1]),1e-4); lon=np.degrees(np.arctan2(-D[...,0],D[...,1])); lat=np.arctan2(D[...,2],c)
    r=cortina(P1,CAS,lon); r=np.where(np.isnan(r)&(lon>150),8.4+0*lon+6.5,r); m=~np.isnan(r)&(lon>97); t=np.where(m&(r/c<t),r/c,t); s=np.clip((np.degrees(lat)-14)/14,0,1); t=np.where(m&(lat>-.02),r/c*(1+3*s*s*(3-2*s)),t)
    t2=telon(P1,CIU_OE,D,t,(60 if False else 120,330)); k=np.clip((lon-94)/8,0,1); t=np.where(lon<102,t2*(1-k)+t*k,t)
    for L,zb,zt in ((DER,lambda x,y:CALZ(FU(x,y)[0])+.15,lambda x,y:CALZ(FU(x,y)[0])+2.85),):
        r=cortina(P1,L,lon); x=P1[0]-np.sin(np.radians(lon))*r; y=P1[1]+np.cos(np.radians(lon))*r; z=P1[2]+r*np.tan(lat); m=~np.isnan(r)&(z>zb(x,y))&(z<zt(x,y))&(lon<88); q=r/c; t=np.where(m&(q<t),q,t)
    return t.astype(np.float32)
