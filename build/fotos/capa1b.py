# lo que tapaba el poste se rellena con lo que si se ve en otras fotos, y se borran los restos de cables: fp/fr2.png
import sys,time; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from lib import *; from lama import repara
t0=time.time(); im=cv2.imread(S+'fp/fr1.png').astype(np.float32); H,W=im.shape[:2]; m1=cv2.imread(S+'fp/m1.png',0)>0; m1[:1400]&=False
def cap(n): a=np.load(S+f'fp/fr_{n}.npz'); f=np.zeros((H,W,3),np.uint8); y,x=a['o'][:2]; h,w=a['a'].shape[:2]; f[y:y+h,x:x+w]=a['a']; return f.astype(np.float32)
def pol(*L): m=np.zeros((H,W),np.uint8); [cv2.fillPoly(m,[np.array(l,np.int32)],1) for l in L]; return m>0
def pone(im,src,zona,mal,s=22):
    y,x=np.where(zona); y0,y1,x0,x1=y.min()-90,y.max()+90,x.min()-90,x.max()+90; q=np.s_[y0:y1,x0:x1]; a,b=im[q],src[q]; ok=((b.sum(-1)>9)&~mal[q]); z=zona[q]&ok; bien=(ok&~m1[q]).astype(np.float32); g=lambda v:cv2.GaussianBlur(v,(0,0),s); d=g(bien)[...,None]+1e-3; k=np.clip((g(a*bien[...,None])/d+4)/(g(b*bien[...,None])/d+4),.4,2.5)
    f=cv2.GaussianBlur(cv2.erode(z.astype(np.float32),np.ones((5,5))),(0,0),2.2)[...,None]; im[q]=a*(1-f)+np.clip(b*k,0,255)*f; print('puesto',z.sum())
s7=cap(7107); mal=pol([(3158,1300),(3252,1300),(3252,2400),(3150,2400)],[(3120,1448),(3400,1448),(3400,1496),(3120,1496)],[(3270,1460),(3335,1460),(3170,1775),(3128,1762)])
w=np.zeros((H,W),np.uint8); cv2.polylines(w,[np.array([(2930,1462),(3130,1418),(3330,1366)],np.int32)],False,1,13); mal|=w>0
caja=lambda x0,y0,x1,y1:pol([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
pone(im,s7,m1&(caja(3020,1400,3160,1768)|caja(3020,1828,3160,1985)),mal,30)
s9=cap(7099); mal9=pol([(3118,1700),(3400,1700),(3400,2600),(3112,2600)]); pone(im,s9,m1&caja(3020,1960,3116,2340),mal9)
m=np.zeros((H,W),np.uint8)
for L,g in (([(2100,1640),(2200,1617),(2310,1592),(2400,1570),(2500,1543),(2600,1518),(2660,1510)],17),([(3000,1433),(3110,1405),(3200,1385),(3310,1358),(3400,1352),(3480,1352)],15),([(975,1842),(1080,1822),(1200,1806),(1265,1794)],19),([(155,1634),(222,1598)],11)): cv2.polylines(m,[np.array(L,np.int32)],False,1,g)
m|=(caja(1435,800,1492,985)|caja(1628,880,1652,1080)).astype(np.uint8)
r,n=repara(im.astype(np.uint8),m,1.,360); cv2.imwrite(S+'fp/fr2.png',r); print(n,round(time.time()-t0),'s'); cv2.imwrite(S+'pr/f2.jpg',np.vstack([cv2.resize(r[1300:1950,900:2700],None,fx=.9,fy=.9),cv2.resize(r[1300:2300,2700:4000],(1620,1246))]),[1,88])
