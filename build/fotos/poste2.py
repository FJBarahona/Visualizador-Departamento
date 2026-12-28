# repasa el recorte del poste: bordes rectos y el brazo de la luz siguiendo su curva
import cv2,numpy as np
S=__import__('os').environ['TRABAJO']+'/'
p=cv2.imread(S+'fp/c_poste0.png',-1); a=p[...,3].copy(); H,W=a.shape; xx=np.arange(W)
Y=np.arange(1000,H); on=a[1000:]>127; c0=108
iz=np.array([c0-np.argmin(r[c0::-1]) for r in on]).astype(float); de=np.array([c0+np.argmin(r[c0:]) for r in on]).astype(float)
def ajusta(v,ok):
    y,q=Y[ok],v[ok]
    for _ in range(12): k=np.polyfit(y,q,3); r=np.abs(q-np.polyval(k,y)); m=r<max(1.2,np.median(r)*2.5); y,q=y[m],q[m]
    return np.polyval(k,np.arange(H))
L=ajusta(iz,(Y>1180)&(Y<H-60)); R=ajusta(de,Y>1180); print('bordes',L[[1200,2000,2900]].round(1),R[[1200,2000,2900]].round(1))
S4=4; m=np.zeros((400*S4,520*S4),np.uint8); f=lambda q:(np.array(q,float)/2*S4).round().astype(np.int32)
c=np.array([(70,700),(70,600),(70,500),(70,430),(73,370),(79,320),(88,280),(101,245),(120,217),(145,197),(172,186),(205,180),(250,177.5),(330,177),(400,180),(500,184),(615,188)],float)
from scipy.interpolate import splprep,splev
t,_=splprep(c.T,s=0); q=np.array(splev(np.linspace(0,1,400),t)).T; cv2.polylines(m,[f(q)],False,255,int(14.2*S4),cv2.LINE_AA); m[int(702/2*S4):]=0
for y in (500,581): cv2.fillPoly(m,[f([(25,y-10),(120,y-14),(120,y+4),(88,y+8),(88,y+16),(25,y+20)])],255,cv2.LINE_AA)
m=cv2.resize(m,(520,400),interpolation=cv2.INTER_AREA)
y=np.arange(H)[:,None]; izq=np.clip(xx[None]-L[:,None]+.5,0,1)*255; der=np.clip(R[:,None]-xx[None]+.5,0,1)*255
tubo=np.minimum(izq,der); n=a.astype(float)
z=np.broadcast_to(y>1185,a.shape)&(xx[None]<np.where(y<1850,166,220)); n=np.where(z,tubo,n)                       # el tubo, recto
z=np.broadcast_to((y>1000)&(y<=1185),a.shape)&(xx[None]>R[:,None]-1)&~np.broadcast_to((y>1130)&(y<1172),a.shape)&(xx[None]<175)&(y>1045); n=np.where(z,np.minimum(n,der),n)
for y0,y1 in ((1696,1732),(1752,1786)): n[y0:y1,44:75]=np.maximum(n[y0:y1,44:75],a[y0:y1,44:75])   # abrazaderas
b=n[1450:1850,140:660]; k=np.arange(520)[None]<305; b[:]=np.where(k,np.maximum(m,np.where(np.arange(520)[None]<24,b,0)),b); n[1850:,220:]=0
q=p.copy(); q[...,3]=n.clip(0,255).astype(np.uint8); cv2.imwrite(S+'fp/c_poste.png',q)
w=q[...,3:]/255.; v=(q[...,:3]*w+np.array([200,120,200])*(1-w)).astype(np.uint8); cv2.imwrite(S+'pr/pos3.jpg',np.hstack([v[1050:1900],v[1900:2750]]))
