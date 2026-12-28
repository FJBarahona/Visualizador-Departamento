import sys; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from geo import *
def plano_der(u,h,W=5.95): x,y=FP(u,-W); return np.stack([x,y,CALZ(u)+h],-1)
def a_px(P,V=FR,ppd=30): lo,la=lonlat(P-V['P']); return ((lo-V['lon'][0])*ppd-.5).astype(np.float32),((V['lat'][1]-la)*ppd-.5).astype(np.float32)
if __name__=='__main__':
    im=cv2.imread(S+'fp/fr.png'); k=90; us=np.arange(9.7,-26,-1/k); hs=np.arange(3.0,-.1,-1/k); U,H=np.meshgrid(us,hs); x,y=a_px(plano_der(U,H)); r=cv2.remap(im,x,y,cv2.INTER_CUBIC); n=r.shape[1]//3; cv2.imwrite(S+'pr/rf.jpg',np.vstack([r[:,i*n:(i+1)*n] for i in range(3)]),[1,90]); print(r.shape)
def largo(L): L=np.array(L,float); return np.concatenate([[0],np.cumsum(np.hypot(*np.diff(L,axis=0).T))]),L
def plano_l(L,s,z):
    c,L=largo(L); return np.stack([np.interp(s,c,L[:,0]),np.interp(s,c,L[:,1]),z],-1)
