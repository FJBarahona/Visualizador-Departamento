# la escena de las fotos: piso, planos de rejas y muros (todo visto desde donde se tomaron)
from lib import *
import lib
SL=.1979; L_=np.hypot(1,SL); DV=np.array((1/L_,SL/L_)); NV=np.array((SL/L_,-1/L_)); O_=np.array((.159,4.446+SL*(.159-.208)))
PERF=[(-62,7.6),(-40,5.2),(-28,3.5),(-20,2.2),(-14,1.28),(-9,.55),(-5,-.05),(-1,-.62),(3,-1.16),(7,-1.76),(11,-2.42),(16,-3.25),(24,-4.6),(32,-5.7),(62,-7.5)]
CALZ=lambda u:np.interp(u,*zip(*PERF)).astype(np.float32)
def FU(x,y): dx,dy=x-O_[0],y-O_[1]; return dx*DV[0]+dy*DV[1],dx*NV[0]+dy*NV[1]
def FP(u,v): return O_[0]+DV[0]*u+NV[0]*v,O_[1]+DV[1]*u+NV[1]*v
ESQ=(8.42,12.05)      # esquina de las dos rejas
BAR=[ESQ,(8.80,13.40),(10.24,13.88),(13.4,14.66),(18.1,15.75),(25.8,17.75),(35.5,20.0),(60,26)]   # borde de la vereda con baranda
# borde de la calle (vista de adentro): por delante es calle y vereda, por detras el parque o el estacionamiento
def linea_calle(x):
    x=np.asarray(x); W=6.02; u=(x-O_[0]+NV[0]*W)/DV[0]; y=FP(u,-W)[1]; return np.where(x<ESQ[0],y,np.interp(x,[p[0] for p in BAR],[p[1] for p in BAR])).astype(np.float32)
_p0=lib.piso
def piso(x,y):
    u,v=FU(x,y); w=-v; c=CALZ(u); k=np.clip((w-1.18)/(4.35-1.18),0,1); s=c+(k-.32)*3.17*np.interp(u,(-6,8),(.10,.065)); b=4.81+np.clip((u-9.42)/1.8,0,1); s=s+.2*np.clip(np.maximum((1.33-w)/.3,(w-b+.15)/.3),0,1)
    a=_p0(x,y); est=(x>8.6)&(y>linea_calle(x))&(.379*x+.925*y<24.5); a=np.where(est,np.minimum(a,-4.85-.03*(y-15)),a); q=np.clip((w-6.0)/.7,0,1)*(x<ESQ[0]+.3)+(x>=ESQ[0]+.3); lc=linea_calle(x); atras=(y>=lc)&(x>-36)&(x<ESQ[0]+.3); a=np.where(atras,s*(1-q)+a*q,a); return np.where((w>-.1)&(y<lc)&(x>-36),s,a).astype(np.float32)
lib.piso=piso
def R_seg(P,A,B,lon):
    """distancia horizontal desde P hasta la recta A-B en cada rumbo"""
    lo=np.radians(lon); d=np.stack([-np.sin(lo),np.cos(lo)],-1); A,B=np.array(A[:2],float),np.array(B[:2],float); n=np.array((B[1]-A[1],A[0]-B[0])); q=d@n; q=np.where(abs(q)<1e-6,1e-6,q); return ((A-np.array(P[:2]))@n)/q
def cortina(P,L,lon):
    """linea quebrada en planta -> distancia horizontal segun el rumbo (nan fuera)"""
    r=np.full(np.shape(lon),np.nan)
    for a,b in zip(L,L[1:]):
        la=np.degrees(np.arctan2(-(a[0]-P[0]),a[1]-P[1])); lb=np.degrees(np.arctan2(-(b[0]-P[0]),b[1]-P[1])); lo,hi=min(la,lb),max(la,lb); m=(lon>=lo-.01)&(lon<=hi+.01); q=R_seg(P,a,b,lon); r=np.where(m&(np.isnan(r)|(q<r)),q,r)
    return r

IZQ=[ESQ,(8.76,13.85),(9.3,16.35),(9.95,19.6),(10.75,23.2),(11.6,28.1)]      # reja que baja a la avenida
DER=[ESQ]+[tuple(float(k) for k in FP(u,-5.95)) for u in (5,0,-5,-10,-20,-30,-46)]
AVE=[(.925*-s+.379*30.3,.379*s+.925*30.3) for s in (-.3,20,40,60)]
POSTE=(7.32,10.53)
RP=float(np.hypot(POSTE[0]-P0[0],POSTE[1]-P0[1]))
def prof_fr(D,poste=None):
    """distancia a lo primero que se ve desde P0: piso, rejas, baranda y poste"""
    t,_=rayo(P0,D); c=np.maximum(np.hypot(D[...,0],D[...,1]),1e-4); lon=np.degrees(np.arctan2(-D[...,0],D[...,1])); lat=np.arctan2(D[...,2],c)
    for L,zb,zt in ((AVE,lambda x,y:-5.3+0*x,lambda x,y:-5.0+1.9+0*x),(IZQ,lambda x,y:np.interp(y,(12,16,20,28),(-2.0,-4.7,-5,-5.2)),lambda x,y:np.interp(y,(12.1,13.8,16.3,19.6,23.2,28.1),(.75,.4,-.65,-1.6,-2.3,-2.9))),(BAR,lambda x,y:CALZ(FU(x,y)[0])+.1,lambda x,y:CALZ(FU(x,y)[0])+1.3),(DER,lambda x,y:CALZ(FU(x,y)[0])+.15,lambda x,y:CALZ(FU(x,y)[0])+2.85)):
        r=cortina(P0,L,lon); x=P0[0]-np.sin(np.radians(lon))*r; y=P0[1]+np.cos(np.radians(lon))*r; z=P0[2]+r*np.tan(lat); m=~np.isnan(r)&(z>zb(x,y))&(z<zt(x,y)); q=r/c; t=np.where(m&(q<t),q,t)
    if poste is not None: t=np.where(poste,RP/c,t)
    return t.astype(np.float32)

# ciudad y cerros: un telon parado sobre su linea de base (rumbo, altura de la base, altura hasta donde llegan las casas)
CIU_FR=[(-64,-17.6,2),(-51.5,-17.6,2),(-44,-15.5,2),(-38,-13.6,2),(-30.7,-12.6,3),(-24,-10.4,3),(-11,-9.3,4),(2.7,-7.6,4),(6,-7.4,4),(16,-6.6,4),(21.8,-5.0,4),(24.4,-4.9,3),(38,-6.4,3),(48,-6.2,3),(54,-7.6,2),(57,-9.6,1),(72.5,-9.4,1),(76,-3.8,2),(80,-2.2,5),(88,-1.2,9),(96,-.8,10)]
CIU_OE=[(10,-8.5,3),(24,-6.9,3),(40,-7.2,3),(46.7,-8.2,1),(65.8,-8.6,1),(70,-5.7,2),(79,-1.9,3),(90,-1.6,4),(96,-1.4,6),(101,-1.2,8)]
def telon(P,L,D,t,tope=(140,330)):
    """t: distancia al piso; a partir de la base, telon vertical que hacia arriba se va alejando"""
    c=np.maximum(np.hypot(D[...,0],D[...,1]),1e-4); lon=np.degrees(np.arctan2(-D[...,0],D[...,1])); lat=np.degrees(np.arctan2(D[...,2],c)); lo=np.array([p[0] for p in L]); lb=np.array([p[1] for p in L]); lt=np.array([p[2] for p in L])
    fino=np.linspace(lo[0],lo[-1],700); b=np.radians(np.interp(fino,lo,lb)); d=np.stack([-np.sin(np.radians(fino))*np.cos(b),np.cos(np.radians(fino))*np.cos(b),np.sin(b)],-1).astype(np.float32); r,_=rayo(P,d[None],r=1.006); r=np.minimum(r[0]*np.cos(b),tope[0]); k=np.exp(-.5*(np.arange(-60,61)/22)**2); r=np.convolve(np.pad(r,60,mode='edge'),k/k.sum(),'valid')
    Rb=np.interp(lon,fino,r); base=np.interp(lon,lo,lb); alto=np.interp(lon,lo,lt); s=np.clip((lat-alto)/12,0,1); s=s*s*(3-2*s); q=np.minimum(t*c,Rb); q=np.where(lat>=base,Rb+(np.maximum(tope[1],Rb)-Rb)*s,q); return (q/c).astype(np.float32)
