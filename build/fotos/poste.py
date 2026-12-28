# el poste, armado con tres fotos, con su recorte: fp/c_poste.png (rgba, en la vista de 30 px por grado) 
import sys; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from lib import *
A,B,C=[cv2.imread(S+f'fp/p_{n}.png') for n in (7101,7099,7109)]; H,W=A.shape[:2]
def pol(L,m,v=1): cv2.fillPoly(m,[np.round(np.array(L)*16).astype(np.int32)],v,cv2.LINE_8,4)
def via(L,m,g): cv2.polylines(m,[np.round(np.array(L)*16).astype(np.int32)],False,1,g,cv2.LINE_8,4)
a=np.zeros((H,W),np.uint8)
pol([(3052,850),(3128,850),(3131,1300),(3131,2100),(3133,2500),(3138,2940),(3031,2940),(3036,2500),(3040,2100),(3045,1700),(3050,1200)],a); pol([(3215,850),(3251,850),(3243,1470),(3205,1470)],a)
pol([(3004,1172),(3110,1140),(3385,1058),(3416,1058),(3419,1100),(3390,1110),(3240,1140),(3020,1200)],a); cv2.ellipse(a,(3387,976),(46,27),0,0,360,1,-1); cv2.ellipse(a,(3391,945),(25,20),0,0,360,1,-1); pol([(3380,990),(3395,990),(3398,1062),(3376,1062)],a)
pol([(3022,1459),(3402,1459),(3402,1497),(3022,1493)],a); cv2.ellipse(a,(3378,1366),(46,24),0,0,360,1,-1); cv2.ellipse(a,(3380,1336),(30,11),0,0,360,1,-1); pol([(3368,1380),(3388,1380),(3390,1460),(3366,1460)],a); pol([(3182,1464),(3222,1467),(3046,1792),(3010,1780)],a); pol([(3036,1762),(3138,1752),(3138,1780),(3036,1790)],a)
via([(3161,2478),(3161,2330),(3172,2272),(3203,2222),(3255,2196),(3432,2193)],a,24); pol([(3420,2186),(3462,2186),(3468,2168),(3500,2168),(3500,2186),(3524,2186),(3526,2150),(3558,2148),(3560,2188),(3572,2196),(3592,2230),(3545,2243),(3450,2240),(3448,2216),(3424,2208)],a); pol([(3024,2360),(3178,2353),(3178,2378),(3024,2388)],a); pol([(3016,2412),(3180,2396),(3180,2418),(3036,2440)],a)
c=np.zeros((H,W),np.uint8); pol([(3160,955),(3205,945),(3480,840),(3520,815),(3560,812),(3568,850),(3530,858),(3410,895),(3270,948),(3180,985)],c); pol([(3203,902),(3262,902),(3266,1000),(3203,1000)],c); cv2.ellipse(c,(3540,755),(42,24),0,0,360,1,-1); cv2.ellipse(c,(3540,728),(20,14),0,0,360,1,-1); pol([(3532,770),(3547,770),(3550,815),(3530,815)],c); pol([(3363,915),(3400,900),(3397,1010),(3360,1010)],c)
b=np.zeros((H,W),np.uint8); pol([(3146,2200),(3238,2200),(3231,2700),(3224,3000),(3217,3300),(3216,3440),(3200,3462),(3150,3470),(3100,3458),(3083,3436),(3090,3300),(3108,3000),(3126,2700)],b)
def afina(im,m,g=5):   # ajusta el borde al contraste de la foto, sin salirse mas de g px
    y,x=np.where(m>0); y0,y1,x0,x1=max(0,y.min()-30),y.max()+30,max(0,x.min()-30),x.max()+30; i,k=im[y0:y1,x0:x1],m[y0:y1,x0:x1]; e=np.ones((2*g+1,)*2,np.uint8); q=np.full(k.shape,cv2.GC_BGD,np.uint8); q[cv2.dilate(k,e)>0]=cv2.GC_PR_BGD; q[k>0]=cv2.GC_PR_FGD; q[cv2.erode(k,np.ones((9,9)))>0]=cv2.GC_FGD
    cv2.grabCut(i,q,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); o=np.zeros_like(m); r=((q==1)|(q==3)).astype(np.uint8); r=cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((3,3))); r=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((3,3))); o[y0:y1,x0:x1]=r; return o
z=np.zeros_like(a); via([(3161,2478),(3161,2330),(3172,2272),(3203,2222),(3255,2196),(3432,2193)],z,20); a=np.where(np.arange(H)[:,None]>845,afina(A,a)|z,0).astype(np.uint8); c=afina(C,c,4); b=afina(B,b,4)
# al mismo marco: el pie manda (foto 7099), el resto se corre hasta calzar con el
Y,X=np.mgrid[0:H,0:W].astype(np.float32); yf=np.array([0,860,1500,2120,2285,2790,3900],np.float32); yo=np.array([0,860,1540,2215,2395,2905,4015],np.float32)
ya=np.interp(Y[:,0],yf,yo).astype(np.float32)[:,None]*np.ones((1,W),np.float32); q=lambda I,x,y,f=cv2.INTER_CUBIC:cv2.remap(I,x.astype(np.float32),y.astype(np.float32),f)
A2,a2=q(A,X-63,ya),q(a*255,X-63,ya,cv2.INTER_LINEAR); xb=X-(Y-3400)*.039*np.where(Y<3400,1,0); B2,b2=q(B,xb,Y),q(b*255,xb,Y,cv2.INTER_LINEAR); C2,c2=q(C,X-3093+3165,(Y-905)/1.15+975),q(c*255,X-3093+3165,(Y-905)/1.15+975,cv2.INTER_LINEAR)
k=np.clip((Y-2600)/120,0,1)[...,None]; I=A2*(1-k)+B2*k; m=a2*(1-k[...,0])+b2*k[...,0]; k=np.clip((880-Y)/14,0,1)[...,None]; I=I*(1-k)+C2*k; m=m*(1-k[...,0])+c2*k[...,0]
x0,y0,x1,y1=3040,560,3700,3520; o=np.dstack([I,cv2.GaussianBlur(m.astype(np.float32),(0,0),.7)])[y0:y1,x0:x1]; cv2.imwrite(S+'fp/c_poste.png',o.clip(0,255).astype(np.uint8)); al=o[...,3:]/255; v=o[...,:3]*al+np.array((255,0,255))*(1-al); cv2.imwrite(S+'pr/post.jpg',cv2.resize(v.astype(np.uint8),None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA))
np.savez(S+'fp/m_poste.npz',a=a,b=b,c=c)
