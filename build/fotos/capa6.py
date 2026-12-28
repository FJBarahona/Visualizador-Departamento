import sys,time; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from lib import *; from lama import repara
im=cv2.imread(S+'fp/oe4.png'); r=(np.load(S+'fp/ao_bar.npy')>40).astype(np.uint8); m=cv2.dilate(r,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))); o,n=repara(im,m,.8,360); cv2.imwrite(S+'fp/oe5.png',o); print('baranda',n)
