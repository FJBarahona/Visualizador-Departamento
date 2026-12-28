# quita cables y poste del fondo: fp/fr1.png
import sys,time; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from lib import *; import pickle
im=cv2.imread(S+'fp/fr.png'); H,W=im.shape[:2]; G=lambda L:[(100+x/.42,300+y/.42) for x,y in L]
CAB=[G([(20,565),(110,515),(210,463),(295,420),(378,375),(462,330),(546,295),(630,263),(714,234),(797,209),(881,189),(966,173),(1030,164)]),G([(1033,191),(1135,179),(1220,173),(1290,171),(1385,174),(1425,177)]),G([(1455,183),(1554,218),(1637,254)]),G([(1688,261),(1740,290),(1810,330),(1890,373)]),
 G([(210,575),(300,533),(385,500),(462,472),(546,448),(630,425),(714,402),(797,379),(846,365)]),G([(848,359),(966,329),(1052,312),(1135,299),(1220,288),(1312,281)]),G([(1318,283),(1365,280)]),G([(1410,281),(1435,288)]),G([(1435,289),(1554,317),(1640,340),(1740,370),(1835,397)]),
 [(162,1900),(750,1856),(1100,1835),(1375,1787),(2100,1652)],[(2117,1636),(2333,1597),(2667,1527),(3040,1432)],G([(1280,454),(1310,447),(1370,442)]),G([(1405,442),(1520,445),(1640,447),(1700,449)]),
 [(162,2144),(812,2437),(1200,2531),(1531,2589)],[(1544,2566),(1700,2575),(1890,2585),(2250,2571)],[(2256,2647),(2825,2525),(3000,2469)],[(390,1712),(570,1650),(750,1590)]]
g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32); osc=np.minimum(0,cv2.GaussianBlur(g,(0,0),1.6)-cv2.medianBlur(g.astype(np.uint8),21))
def sigue(P,R=16):   # busca la linea oscura mas continua cerca de la marcada
    P=np.array(P); xs=np.arange(int(P[0,0]),int(P[-1,0])); y0=np.interp(xs,P[:,0],P[:,1]); d=np.arange(-R,R+1); c=np.stack([osc[np.clip((y0+k).round().astype(int),0,H-1),np.clip(xs,0,W-1)] for k in d],1); c=np.maximum(c,-40)+np.abs(d)*.12; C=c.copy(); B=np.zeros(c.shape,int)
    for i in range(1,len(xs)):
        o=np.stack([np.roll(C[i-1],s)+abs(s)*3+(1e6*((np.arange(2*R+1)-s<0)|(np.arange(2*R+1)-s>2*R))) for s in (-1,0,1)]); k=o.argmin(0); C[i]+=o.min(0); B[i]=np.array((-1,0,1))[k]
    j=int(C[-1].argmin()); y=np.empty(len(xs))
    for i in range(len(xs)-1,-1,-1): y[i]=y0[i]+d[j]; j=min(2*R,max(0,j-B[i][j]))
    return np.column_stack([xs,np.convolve(np.pad(y,4,mode='edge'),np.ones(9)/9,'valid')])
def curva(P,R=24):   # parabola que pasa por lo mas oscuro, para cables sobre fondo recargado
    P=np.array(P); x0,x1=P[0,0],P[-1,0]; xs=np.linspace(x0,x1,int((x1-x0)/3)); t=(xs-x0)/(x1-x0); N=np.stack([(1-t)*(1-2*t),4*t*(1-t),t*(2*t-1)]); b=np.interp([x0,(x0+x1)/2,x1],P[:,0],P[:,1]); o=np.maximum(osc,-14); best=b
    for r,st in ((R,4),(5,1),(1.5,.5)):
        d=np.arange(-r,r+.01,st); A=np.stack(np.meshgrid(d,d,d,indexing='ij'),-1).reshape(-1,3)+best; y=(A@N).round().astype(int).clip(0,H-1); v=o[y,xs.round().astype(int).clip(0,W-1)].mean(1); best=A[v.argmin()]
    print('curva',v.min().round(1),(best-b).round(1)); X=np.arange(x0,x1); t=(X-x0)/(x1-x0); return np.column_stack([X,(1-t)*(1-2*t)*best[0]+4*t*(1-t)*best[1]+t*(2*t-1)*best[2]])
def parte(P,n): P=np.array(P); c=np.linspace(P[0,0],P[-1,0],n+1); return [np.column_stack([np.linspace(a,b,6),np.interp(np.linspace(a,b,6),P[:,0],P[:,1])]) for a,b in zip(c,c[1:])]
T=[sigue(p) for i,p in enumerate(CAB) if i not in (9,10,13,16)]+[curva(p) for i,n in ((9,3),(10,1),(13,2),(16,1)) for p in parte(CAB[i],n)]; pickle.dump(T,open(S+'fp/cables.pkl','wb')); m=np.zeros((H,W),np.uint8)
for t in T: cv2.polylines(m,[t.round().astype(np.int32)],False,1,11)
pol=lambda L:cv2.fillPoly(m,[np.array(L,np.int32)],1)
via=lambda L,g:cv2.polylines(m,[np.array(L,np.int32)],False,1,g)
pol([(3052,855),(3162,855),(3162,2100),(3166,3040),(3240,2990),(3240,3490),(3074,3490),(3076,3040),(3040,3040),(3042,2100)]); pol([(3012,840),(3310,840),(3310,890),(3190,910),(3060,960),(3012,930)]); pol([(3218,850),(3284,850),(3280,1490),(3215,1490)]); pol([(3026,1180),(3395,1066),(3450,1066),(3450,1140),(3050,1240)])
for c,a in (((3410,1000),(62,52)),((3530,755),(56,50)),((3396,1378),(62,42))): cv2.ellipse(m,c,a,0,0,360,1,-1)
pol([(3510,780),(3560,780),(3568,870),(3350,900),(3340,875)]); pol([(3395,1030),(3425,1030),(3425,1080),(3395,1080)]); pol([(3010,1472),(3432,1472),(3432,1526),(3010,1526)]); pol([(3378,1400),(3412,1400),(3412,1480),(3378,1480)]); pol([(3170,1475),(3255,1480),(3090,1815),(3012,1815)]); pol([(3024,1765),(3172,1765),(3172,1822),(3024,1822)])
via([(3167,2490),(3167,2312),(3183,2252),(3227,2213),(3445,2207)],38); pol([(3425,2150),(3480,2140),(3580,2135),(3618,2225),(3600,2272),(3425,2268)]); pol([(3024,2375),(3210,2370),(3210,2500),(3024,2500)]); pol([(2880,2450),(3060,2450),(3060,2612),(2880,2612)])
pol([(270,1985),(505,1985),(505,2068),(270,2068)])      # telefono pintado en un muro
cv2.imwrite(S+'fp/m1.png',m*255)
if 'ver' in sys.argv: v=im.copy(); v[m>0]=(255,0,255); cv2.imwrite(S+'pr/m1.jpg',cv2.resize(v[1400:2700,:3100],None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA),[1,88]); sys.exit()
from lama import repara; t=time.time(); gr=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((15,15))); fi=m&(1-gr); r,n=repara(im,cv2.dilate(gr,np.ones((5,5))),.5,300); print('grueso',n,round(time.time()-t),'s',flush=True); r,n=repara(r,fi,1.,360); print('cables',n,round(time.time()-t),'s'); cv2.imwrite(S+'fp/fr1.png',r)
