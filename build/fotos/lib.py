import json,numpy as np,cv2
S=__import__('os').environ['TRABAJO']+'/'; CF={int(k):{a:(np.array(b) if isinstance(b,list) else b) for a,b in v.items()} for k,v in json.load(open(S+'camfot.json')).items()}
P0=np.array([10.07,7.39,6.65]); P1=np.array([-.31,2.87,6.62])
FR=dict(P=P0,lon=(-64,96),lat=(-78,52)); OE=dict(P=P1,lon=(10,170),lat=(-66,56))
def malla(V,ppd):
    W=int((V['lon'][1]-V['lon'][0])*ppd); H=int((V['lat'][1]-V['lat'][0])*ppd); lo=np.radians(V['lon'][0]+(np.arange(W)+.5)/ppd); la=np.radians(V['lat'][1]-(np.arange(H)+.5)/ppd); lo,la=np.meshgrid(lo,la); return np.stack([-np.sin(lo)*np.cos(la),np.cos(lo)*np.cos(la),np.sin(la)],-1).astype(np.float32)
def foto(n): return cv2.imread(S+f'sf/im/{n}.jpg')
def pix(n,X):
    """punto del plano -> pixel de la foto (y si queda delante)"""
    c=CF[n]; q=X-c['c'].astype(np.float32); z=q@c['f'].astype(np.float32); x=q@c['r'].astype(np.float32); y=q@c['u'].astype(np.float32); ok=z>1e-3; z=np.where(ok,z,1); return (c['w']/2+c['fp']*x/z).astype(np.float32),(c['h']/2-c['fp']*y/z).astype(np.float32),ok
def lonlat(d): return np.degrees(np.arctan2(-d[...,0],d[...,1])),np.degrees(np.arcsin(np.clip(d[...,2]/np.linalg.norm(d,axis=-1),-1,1)))
def lin(b): b=b.astype(np.float32)/255; return np.where(b<=.04045,b/12.92,((b+.055)/1.055)**2.4)
def srgb(l): l=np.clip(l,0,1); return (np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055)*255+.5).astype(np.uint8)
_g=[np.load(S+f'fp/suelo_{k}.npz') for k in ('cerca','lejos')]; _g=[(float(g['xs'][0]),float(g['ys'][0]),float(g['xs'][1]-g['xs'][0]),g['Z'].astype(np.float32)) for g in _g]
def lee(Z,u,v):
    s=u.shape; n=u.size; w=1024; h=-(-n//w); U,V_=np.zeros((h*w,),np.float32),np.zeros((h*w,),np.float32); U[:n]=u.ravel(); V_[:n]=v.ravel(); return cv2.remap(Z,U.reshape(h,w),V_.reshape(h,w),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).ravel()[:n].reshape(s)
def piso(x,y):
    o=None
    for x0,y0,h,Z in _g[::-1]:
        u,v=((x-x0)/h).astype(np.float32),((y-y0)/h).astype(np.float32); z=lee(Z,u,v); d=(u>=0)&(v>=0)&(u<Z.shape[1]-1)&(v<Z.shape[0]-1); o=z if o is None else np.where(d,z,o)
    return o
def rayo(P,D,tmax=420,r=1.03):
    """distancia hasta el piso siguiendo cada rayo; tmax si no lo toca"""
    P=np.asarray(P,np.float32); sh=D.shape[:2]; d=D.reshape(-1,3); T=np.full(len(d),tmax,np.float32); H=np.zeros(len(d),bool); k=np.where(d[:,2]<.35)[0]; t=np.full(len(k),1.5,np.float32); f=lambda q:q[:,2]<=piso(q[:,0],q[:,1])
    while len(k) and t[0]<tmax:
        q=P+d[k]*t[:,None]; b=f(q)
        if b.any():
            i=k[b]; hi=t[b]; lo=hi/r
            for _ in range(9): m=(lo+hi)/2; c=f(P+d[i]*m[:,None]); hi=np.where(c,m,hi); lo=np.where(c,lo,m)
            T[i]=hi; H[i]=True; k=k[~b]; t=t[~b]
        t=t*r
    return T.reshape(sh),H.reshape(sh)
