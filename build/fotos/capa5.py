# repaso del fondo: restos de la reja que baja, baranda, estegosaurio, columpio y juegos: fp/fr6.png
import sys,time,pickle; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from lib import *; from lama import repara
im=cv2.imread(S+'fp/fr5.png'); H,W=im.shape[:2]; m=np.zeros((H,W),np.uint8); e=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)); f=lambda *q:[(1400+x/.62,1500+y/.62) for x,y in q]
P=lambda l:cv2.fillPoly(m,[np.round(np.array(l,float)).astype(np.int32)],1); R=lambda *z:cv2.rectangle(m,z[:2],z[2:],1,-1)
b=(np.load(S+'fp/b_der.npy')>40).astype(np.uint8); b[:,3560:]=0; b[:,:2560]=0; m|=cv2.dilate(b,e(15)); r=(np.load(S+'fp/a_bar.npy')>60).astype(np.uint8); m|=cv2.dilate(r,e(13))
P(f((200,478),(232,478),(262,535),(325,680),(330,735),(410,810),(420,900),(560,1050),(625,1050),(708,1088),(712,1152),(648,1162),(560,1072),(440,1046),(290,815),(238,700),(203,610)))
for q in (((2291,2362),(2296,2388),(2282,2406),(2262,2396),(2265,2374)),((2327,2379),(2331,2400),(2318,2414),(2297,2404),(2302,2388)),((2352,2396),(2356,2414),(2345,2425),(2327,2418),(2331,2403)),((2377,2409),(2381,2426),(2372,2437),(2352,2430),(2357,2415)),((2334,2484),(2352,2481),(2370,2493),(2370,2512),(2350,2514),(2336,2509)),((2120,2360),(2255,2360),(2255,2400),(2120,2400))): P(q)
R(3055,2140,3245,2305); P(((3095,2048),(3148,2052),(3150,2100),(3170,2140),(3095,2142))); R(3575,1765,3800,1952)
cv2.imwrite(S+'fp/m5.png',m*255)
if __name__=='__main__': t=time.time(); g=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((25,25))); g=cv2.dilate(g,np.ones((7,7)))&m; o,n=repara(im,m,.6,320); print('LISTO 5',n,round(time.time()-t),'s'); cv2.imwrite(S+'fp/fr6.png',o); cv2.imwrite(S+'pr/f6.jpg',cv2.resize(o[1500:3500,1400:4700],None,fx=.58,fy=.58,interpolation=cv2.INTER_AREA),[1,88])
