# recortes de la reja de la calle, la baranda y la reja que baja, cada una estirada sobre su plano
import sys; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from recta import *
K=90
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def toma(im,P,V=FR,ppd=30): x,y=a_px(P,V,ppd); return cv2.remap(im,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def der(im,V=FR,ppd=30,u0=9.62,u1=-46,W=5.95):
    us=np.arange(u0,u1,-1/K); hs=np.arange(3.05,.05,-1/K); U,H=np.meshgrid(us,hs); P=plano_der(U,H,W); r=toma(im,P,V,ppd); f=cv2.GaussianBlur(r,(0,0),.8).astype(np.float32); B,G,R=f[...,0],f[...,1],f[...,2]; mx,mn=f.max(-1),f.min(-1)
    am=ss(46,72,R-B)*ss(92,118,R)*ss(1.02,1.09,R/np.maximum(G,1)); gr=ss(88,112,mn)*(1-ss(38,55,mx-mn)); az=ss(14,30,B-R)*ss(70,95,B)
    return us,hs,P,r,am,gr,az
if __name__=='__main__':
    im=cv2.imread(S+'fp/fr.png'); us,hs,P,r,am,gr,az=der(im); n=1100; v=np.dstack([az,gr,am])*255; cv2.imwrite(S+'pr/mat.jpg',np.vstack([r[:,:n],v[:,:n],r[:,n:2*n],v[:,n:2*n]]).astype(np.uint8),[1,88])
def poli(sh,L,e=1):
    m=np.zeros(sh,np.uint8); cv2.fillPoly(m,[np.round(np.array(L,float)*16).astype(np.int32)],255,cv2.LINE_AA,4); return m.astype(np.float32)/255
PAN=[(20,21,280,71),(324,35,594,75),(591,30,868,69),(862,20,1152,63),(1199,19,1502,70),(1493,18,1822,73),(1806,18,2142,80),(2198,28,2557,94),(2530,29,2932,100),(2903,37,3200,92)]
PIL=[[(272,43),(292,38),(330,51),(330,268),(276,268)],[(1122,32),(1170,34),(1237,68),(1237,264),(1184,264),(1122,240)],[(2084,40),(2140,46),(2262,82),(2256,264),(2190,262),(2084,214)]]
COP=[(-5,190),(20,186),(127,207),(180,163),(330,192),(420,207),(476,162),(592,192),(700,209),(748,164),(866,192),(985,202),(1040,164),(1130,178),(1235,196),(1322,210),(1384,172),(1512,198),(1640,214),(1704,174),(1830,202),(1960,222),(2024,176),(2160,205),(2260,226),(2340,232),(2395,200),(2540,226),(2700,238),(2760,212),(2920,236),(3080,246),(3140,215),(3200,226)]
BARR=(36,49,63,76,89,102,115,128,140,152,166,178,190,202,215,227,240,251,262)
def primer(r):
    """primer pano: lo que tapaba el poste se rehace con sus propias barras"""
    r=r.copy(); o=r.copy(); y=np.arange(130,206)
    for x in range(168,226):   # barras inclinadas y diagonal, siguiendo su direccion
        d=207-(x-127)*.87; k=(y>d-6)&(y<np.interp(x,*zip(*COP))+2); yy=y[k]; r[yy,x]=o[np.clip(yy-39,0,None),x+45]
    for b in (166,178,190,202,215):
        for x in range(b-3,b+4):
            q=int(round((x-152)*.195)); y0=int(21+(x-20)*.192)-2; y1=int(207-(x-127)*.87)
            for yy in range(y0,max(y0,y1)):
                if abs(x-b)<=2 or yy<y0+9: r[yy,x]=o[min(yy-q,160),152+x-b]
    return r
def alfa_der(r,am,gr,az,muro=True):
    h,w=am.shape; f=r.astype(np.float32); y=np.arange(h)[:,None]; x=np.arange(w); R,G,B=f[...,2],f[...,1],f[...,0]
    # barras finas del primer pano: mas claras y amarillas que lo que tienen al lado
    med=cv2.medianBlur(r[...,2],31).astype(np.float32); t=np.zeros((h,w),np.uint8); cv2.line(t,(22,24),(22,190),255,6,cv2.LINE_AA)
    for b in BARR: cv2.line(t,(b*16,int((21+(b-20)*.192)*16)),(b*16,int(min(196,212-(b-127)*.87)*16)),255,3,cv2.LINE_AA,4)
    cv2.line(t,(126,207),(272,80),255,6,cv2.LINE_AA); cv2.line(t,(20,192),(127,209),255,7,cv2.LINE_AA); am=np.where(x<316,t/255.,am); gr=np.where((x<300)&(y<(207-(x-127)*.87)),0,gr); az=np.where((x<268)&(y<185),0,az); am=np.maximum(am,ss(.45,.8,cv2.blur(am,(1,21))))
    o=np.zeros((h,w),np.float32); cop=np.interp(x,*zip(*COP)); den=np.maximum(np.maximum(am,gr),az)
    dn=np.maximum(den,cv2.morphologyEx(den,cv2.MORPH_CLOSE,np.ones((5,17)))*ss(.5,.9,cv2.blur(am,(25,25)))); den=np.where(x>1100,dn,den)
    for x0,y0,x1,y1 in PAN: k=poli((h,w),[(x0,y0),(x1,y1),(x1,h),(x0,h)]); o=np.maximum(o,k*den); q=np.zeros((h,w),np.uint8); cv2.line(q,(x0,y0+4),(x1,y1+3),255,5,cv2.LINE_AA); o=np.maximum(o,q/255.)
    if muro:
        for L in PIL: o=np.maximum(o,poli((h,w),L))
        o=np.maximum(o,np.clip(y-cop+1.5,0,1))
    o[:,3200:]=0; return o*np.clip(264-y,0,1)
KI=100
def izq(im,V=FR,ppd=30):
    s=np.arange(0,16.4,1/KI); z=np.arange(.9,-6.1,-1/KI); U,Z=np.meshgrid(s,z); P=plano_l(IZQ,U,Z); r=toma(im,P,V,ppd); f=cv2.GaussianBlur(r,(0,0),.8).astype(np.float32); B,G,R=f[...,0],f[...,1],f[...,2]; h,w=R.shape
    y=ss(24,46,R-B)*ss(1.05,1.13,R/np.maximum(G,1)*1.02)*ss(62,86,R); med=cv2.blur(R,(41,1)); y=np.maximum(y,ss(5,22,R-med)*ss(12,28,R-B)); y=np.maximum(y,ss(.35,.65,cv2.blur(y,(1,31))))*ss(.12,.3,cv2.blur(y,(1,41)))
    T=[[(0,90),(262,116),(268,326),(175,326),(130,240),(0,115)],[(268,214),(576,243),(584,458),(480,455),(268,232)],[(580,336),(952,372),(957,602),(842,600),(590,362)]]; D=[[(0,110),(130,240),(172,300),(0,262)],[(268,230),(482,452),(410,360),(290,345)],[(590,358),(845,596),(740,500),(612,480)]]
    a=np.zeros((h,w),np.float32)
    for L in T: a=np.maximum(a,poli((h,w),L)*y)
    for L in D: a=np.maximum(a,poli((h,w),L))
    for (x0,y0,x1,y1,g) in ((0,96,150,103,9),(150,103,258,117,11),(270,220,440,224,11),(440,224,572,241,11),(583,340,760,360,11),(760,360,948,376,11),(258,118,268,325,11),(570,245,580,455,13),(945,378,955,600,14),(175,322,275,322,9),(485,448,585,455,9),(842,592,950,602,9),(0,113,175,300,9),(272,235,485,450,9),(592,362,848,592,9)):
        q=np.zeros((h,w),np.uint8); cv2.line(q,(x0,y0),(x1,y1),255,g,cv2.LINE_AA); a=np.maximum(a,q/255.)
    a=np.maximum(a,poli((h,w),[(0,222),(125,232),(172,300),(178,324),(278,322),(290,342),(405,352),(485,448),(590,458),(615,478),(735,490),(842,598),(950,602),(953,395),(872,322),(908,322),(1036,406),(1040,374),(1200,392),(1570,500),(1575,700),(0,700)]))
    a[:,1572:]=0; a*=1-poli((h,w),[(-5,306),(160,331),(182,345),(560,660),(620,705),(-5,705)]); return s,z,P,r,a
KB=80
def bar(im,V=FR,ppd=30):
    s=np.arange(0,28.5,1/KB); z=np.arange(1.5,-.1,-1/KB); U,Z=np.meshgrid(s,z); P=plano_l(BAR,U,Z); P[...,2]+=CALZ(FU(P[...,0],P[...,1])[0]); r=toma(im,P,V,ppd); h,w=r.shape[:2]; a=np.zeros((h,w),np.uint8)
    # barandas: arriba, medio y abajo de cada tramo, y sus parantes
    N=[(108,232,(28,33),(56,57),(80,78)),(232,357,(25,26),(52,52),(78,78)),(374,497,(24,30),(50,52),(76,78)),(488,606,(24,18),(49,47),(76,75)),(618,748,(18,15),(46,42),(74,71)),(742,866,(14,10),(43,38),(71,66)),(885,1025,(11,12),(40,38),(66,66)),(1012,1156,(12,13),(39,39),(66,68)),(1173,1330,(10,10),(38,39),(66,67)),(1318,1474,(10,14),(41,45),(67,72)),(1500,1640,(17,13),(47,43),(75,71)),(1632,1778,(12,12),(43,42),(72,69)),(1800,1940,(12,12),(43,40),(71,71)),(1934,2090,(12,26),(43,56),(73,86)),(2105,2270,(26,34),(56,68),(86,99))]
    ln=lambda x0,y0,x1,y1,g:cv2.line(a,(int(x0*16),int(y0*16)),(int(x1*16),int(y1*16)),255,g,cv2.LINE_AA,4)
    for x0,x1,t,m,b in N:
        e=6 if x0<1000 else 7
        for q in (t,m,b): ln(x0,q[0],x1,q[1],e)
        o=5 if x0<700 else 8 if x0<1000 else 14 if x0<1700 else 18
        for x,y in ((x0+o*.4,t[0]),(x1-o*.4,t[1])): ln(x,y,x+3+(y<20)*2,102+(x>1930)*8,o)
    return s,z,P,r,a.astype(np.float32)/255

def a_pano(a,P,sh,V=FR,ppd=30,paso=8):   # lleva un recorte del plano a la vista: malla fina de cuadritos
    x,y=a_px(P,V,ppd); H,W=sh[:2]; h,w=a.shape; o=np.zeros((H,W),np.float32); xs=list(range(0,w-1,paso))+[w-1]; ys=list(range(0,h-1,paso))+[h-1]
    for i,i1 in zip(ys,ys[1:]):
        for j,j1 in zip(xs,xs[1:]):
            q=a[i:i1+1,j:j1+1]
            if q.max()<=0: continue
            px=np.array([x[i,j],x[i,j1],x[i1,j1],x[i1,j]]); py=np.array([y[i,j],y[i,j1],y[i1,j1],y[i1,j]])
            if not np.isfinite(px+py).all(): continue
            X0,Y0=int(np.floor(px.min())),int(np.floor(py.min())); X1,Y1=int(np.ceil(px.max()))+1,int(np.ceil(py.max()))+1
            if X0<0 or Y0<0 or X1>=W or Y1>=H or X1-X0>400: continue
            M=cv2.getPerspectiveTransform(np.array([(0,0),(j1-j,0),(j1-j,i1-i),(0,i1-i)],np.float32),np.column_stack([px-X0,py-Y0]).astype(np.float32)); i0_,j0_=max(0,i-2),max(0,j-2); T=np.array([[1,0,j0_-j],[0,1,i0_-i],[0,0,1]],np.float64)
            t=cv2.warpPerspective(a[i0_:i1+3,j0_:j1+3],M@T,(X1-X0,Y1-Y0),flags=cv2.INTER_LINEAR|(cv2.INTER_AREA if 0 else 0)); m=np.zeros((Y1-Y0,X1-X0),np.uint8); cv2.fillConvexPoly(m,np.round(np.column_stack([px-X0,py-Y0])).astype(np.int32),1); o[Y0:Y1,X0:X1]=np.maximum(o[Y0:Y1,X0:X1],t*m)
    return o
# la misma reja vista desde la ventana del costado: ahi los panos de arriba se ven de frente
PANO=[(860,16,1142,62),(1192,19,1461,62),(1465,16,1748,60),(1747,14,2042,62),(2105,14,2393,57),(2391,10,2711,60),(2709,11,3034,62)]
PILO=[[(1140,46),(1164,44),(1191,55),(1191,262),(1148,262)],[(2024,34),(2050,28),(2108,48),(2108,240),(2050,240),(2040,200)]]
COPO=[(1000,196),(1035,178),(1140,196),(1192,188),(1292,203),(1338,168),(1466,196),(1576,204),(1626,166),(1748,196),(1864,204),(1912,170),(2050,198),(2108,192),(2200,204),(2262,172),(2390,192),(2400,196),(2525,206),(2576,168),(2712,184),(2725,196),(2840,206),(2902,168),(3034,196)]
def alfa_oe(r,gr,muro=True):
    h,w=r.shape[:2]; f=r.astype(np.float32); R=cv2.blur(f[...,2]*.6+f[...,1]*.4,(1,5)); y=np.arange(h)[:,None]; x=np.arange(w); n=np.ones((1,19)); lo,hi=cv2.erode(R,n),cv2.dilate(R,n); lo,hi=cv2.blur(lo,(19,9)),cv2.blur(hi,(19,9)); b=ss(.42,.66,(R-lo)/np.maximum(hi-lo,14)); b=ss(.3,.62,cv2.blur(b,(1,15)))*.6+b*.4
    o=np.zeros((h,w),np.float32); cop=np.interp(x,*zip(*COPO))
    for x0,y0,x1,y1 in PANO:
        c0=int(x0+(x1-x0)*.35); k=poli((h,w),[(x0,y0),(x1,y1),(c0,206),(x0,200)]); t=poli((h,w),[(x1,y1),(x1,200),(c0,206)]); o=np.maximum(o,np.maximum(k*b,t*np.maximum(gr,ss(.4,.7,(cv2.blur(f.min(-1),(3,1))-lo)/np.maximum(hi-lo,14))*.9))); q=np.zeros((h,w),np.uint8); cv2.line(q,(x0,y0+2),(x1,y1+2),255,6,cv2.LINE_AA); cv2.line(q,(x0+3,y0),(x0+3,196),255,5,cv2.LINE_AA); cv2.line(q,(x1-2,y1),(x1-2,196),255,4,cv2.LINE_AA); cv2.line(q,(c0,204),(x1-2,y1+4),255,7,cv2.LINE_AA); o=np.maximum(o,q/255.)
    if muro:
        for L in PILO: o=np.maximum(o,poli((h,w),L))
        o=np.maximum(o,np.clip(y-cop+1.5,0,1))
    k=PANO[-1]; o=np.maximum(o,.92*poli((h,w),[(k[0],k[1]),(k[2],k[3]),(k[2]-60,206),(k[0],200)]))
    o[:,3034:]=0; o[:,:1143]=0; return o*np.clip(np.interp(x,(1143,1168,1290,1420,1455,1690,1730,1965,1995,2055,2110,2300,2310,2700,3034),(262,240,231,218,220,211,214,210,216,221,214,222,205,232,233))-y,0,1)
