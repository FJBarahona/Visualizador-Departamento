# ultimo repaso: carritos del fondo y dos rayas verticales de la union de fotos
import sys; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from lib import *; from lama import repara
im=cv2.imread(S+'fp/fr7b.png'); m=np.zeros(im.shape[:2],np.uint8); k=4096/4800
for x0,x1,y0,y1 in ((266,286,1100,2060),(395,415,1100,2060)): m[y0:y1,x0:x1]=1
for x0,x1,y0,y1 in ((1575,1610,805,832),(1455,1535,812,834),(1605,1660,800,826),(1700,1790,800,822),(1005,1075,845,898),(925,985,870,892)): m[int((550+y0)/k):int((550+y1)/k),int((2000+x0)/k):int((2000+x1)/k)]=1
r,n=repara(im,m,.8,300); cv2.imwrite(S+'fp/fr7.png',r); print(n)
q=cv2.resize(r,(4096,3328),interpolation=cv2.INTER_AREA); cv2.imwrite(S+'pr/r3.jpg',np.vstack([cv2.resize(q[1150:1750,0:800],(1600,1200))[:900],cv2.resize(q[1300:1600,2850:3850],(1600,480))]),[1,88])
