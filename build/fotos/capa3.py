# fondo limpio: sin rejas, sin cosas paradas y sin vehiculos: fp/fr4.png
import sys,time,pickle; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from lib import *; from lama import repara
im=cv2.imread(S+'fp/fr2.png'); H,W=im.shape[:2]; m=np.zeros((H,W),np.uint8); e=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
b=np.load(S+'fp/b_der.npy')>40; b[:,3700:]=False; izq=np.load(S+'fp/a_izq.npy')>40; bar=np.load(S+'fp/a_bar.npy')>60; m|=cv2.dilate((b|bar).astype(np.uint8),e(5)); m|=cv2.dilate(izq.astype(np.uint8),e(7))
for c in pickle.load(open(S+'fp/c3.pkl','rb')): h,w=c['a'].shape; k=np.pad((c['a']>40).astype(np.uint8),6); y,x=c['y']-6,c['x']-6; k=cv2.dilate(k,e(9 if c['n'] in('estego','tri','espino','cuello') else 7)); m[y:y+h+12,x:x+w+12]|=k
R=lambda x0,y0,x1,y1:cv2.rectangle(m,(x0,y0),(x1,y1),1,-1); P=lambda *l:cv2.fillPoly(m,[np.array(l,np.int32)],1)
for q in ((1484,2018,1742,2150),(2338,1958,2474,2036),(2486,1868,2622,1996),(2652,1856,2775,1934),(2463,1746,2514,1786),(3412,1738,3482,1788),(3340,1690,3402,1732),(3222,1716,3242,1748),(3268,1688,3312,1722),(2608,1675,2622,1695),(2810,2505,2900,2545),(3090,2315,3120,2345),(3090,2262,3120,2290)): R(*q)
P((3143,1842),(3240,1838),(3240,1888),(3205,1908),(3143,1936)); P((2790,1990),(2925,1985),(2925,2062),(2905,2094),(2795,2098))
cv2.imwrite(S+'fp/m4.png',m*255); print('marcado',round(m.mean()*100,2),'%',flush=True); t=time.time(); r,n=repara(im,m,1.,340); cv2.imwrite(S+'fp/fr4.png',r); print('LISTO',n,round(time.time()-t),'s')
