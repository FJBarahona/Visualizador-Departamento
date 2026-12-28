import sys; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from lib import *; from lama import repara
im=cv2.imread(S+'fp/fr7.png'); m=np.zeros(im.shape[:2],np.uint8); f=lambda *q:np.array([(1400+x/.58,1500+y/.58) for x,y in q],np.int32); cv2.fillPoly(m,[f((1190,735),(1330,660),(1462,575),(1500,620),(1512,705),(1385,800),(1215,868))],1); cv2.fillPoly(m,[f((495,505),(550,505),(550,545),(495,545))],1)
o,n=repara(im,m,.45,300); cv2.imwrite(S+'fp/fr7.png',o); print('repaso',n); cv2.imwrite(S+'pr/f7.jpg',cv2.resize(o,None,fx=.38,fy=.38,interpolation=cv2.INTER_AREA),[1,85])
