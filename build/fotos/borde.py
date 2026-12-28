# completa lo que ninguna foto alcanza (orillas) y arma el cielo de alrededor
import sys,time; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from lib import *; from lama import repara
def llena(a,k):   # relleno suave por piramide
    a=a.astype(np.float32)*k[...,None]; k=k.astype(np.float32); P=[(a,k)]
    while min(P[-1][1].shape)>2: x,y=P[-1]; P.append((cv2.resize(x,((x.shape[1]+1)//2,(x.shape[0]+1)//2),interpolation=cv2.INTER_AREA),cv2.resize(y,((y.shape[1]+1)//2,(y.shape[0]+1)//2),interpolation=cv2.INTER_AREA)))
    r=P[-1][0]/np.maximum(P[-1][1],1e-6)[...,None]
    for x,y in P[-2::-1]: r=cv2.resize(r,(x.shape[1],x.shape[0]),interpolation=cv2.INTER_LINEAR); w=np.clip(y*1.0,0,1)[...,None]; r=x/np.maximum(y,1e-6)[...,None]*w+r*(1-w)
    return r
def orilla(n,esc,sal):
    im=cv2.imread(S+f'fp/{n}.png'); t=time.time(); neg=cv2.morphologyEx((im.max(-1)<4).astype(np.uint8),cv2.MORPH_OPEN,np.ones((21,21))); k,lab,st,_=cv2.connectedComponentsWithStats(neg); H,W=neg.shape; m=np.zeros_like(neg)
    for i in range(1,k):
        x,y,w,h,a=st[i]
        if a>1500 and (x==0 or y==0 or x+w==W or y+h==H): m|=(lab==i).astype(np.uint8)
    m=cv2.dilate(m,np.ones((25,25))); base=llena(im,m==0); z=np.where(m[...,None]>0,base,im).clip(0,255).astype(np.uint8); s=esc; q,g=cv2.resize(z,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),(cv2.resize(m*255,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)>10).astype(np.uint8)
    r,c=repara(q,g,1.,300,1); r=cv2.resize(r,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32); d=cv2.distanceTransform(m,cv2.DIST_L2,5); lejos=np.clip((d-420)/900,0,1)[...,None]; r=r*(1-lejos*.8)+base*lejos*.8; f=cv2.GaussianBlur(m.astype(np.float32),(0,0),7)[...,None]; f=np.where(cv2.erode(m,np.ones((27,27)))[...,None]>0,1,np.clip(f*2-1+.0,0,1)); out=np.where(im.max(-1,keepdims=True)<4,r,im*(1-f)+r*f)
    cv2.imwrite(S+f'fp/{sal}.png',out.clip(0,255).astype(np.uint8)); print('orilla',n,c,round(time.time()-t),'s',flush=True)
def cielo():
    a,b=[cv2.resize(cv2.imread(S+f'fp/{n}.png'),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA) for n in ('fr7','oe7')]; W,H=2048,1024; lo=(np.arange(W)+.5)/W*360-180; la=90-(np.arange(H)+.5)/H*180; L,A=np.meshgrid(lo,la); L=L.astype(np.float32); A=A.astype(np.float32); s=lambda im,V,p,l:cv2.remap(im,((l-V['lon'][0])*p).astype(np.float32),((V['lat'][1]-A)*p).astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    l1=np.where(L<-64,-128-L,L); wa=np.clip((100-L)/14,0,1)*(L>-150)*(A<=52)*(A>=-78); wb=np.clip((L-90)/10,0,1)*(L<=170)*(A<=56)*(A>=-66); wa=np.where(L>150,0,wa); A0=A; ia=s(a,FR,7.5,l1); ib=s(b,OE,6.5,L); w=wa+wb; k=np.clip(w,0,1); r=(ia*wa[...,None]+ib*wb[...,None])/np.maximum(w,1e-6)[...,None]; z=np.hstack([r]*3); kk=np.hstack([k]*3); f=llena(z,(kk>.5).astype(np.float32))[:,W:2*W]; f=cv2.GaussianBlur(f,(0,0),3); u=cv2.GaussianBlur((k>.5).astype(np.float32),(0,0),4)[...,None]; u=np.where(k[...,None]>.5,np.clip(u*2-1,0,1),0); r=r*u+f*(1-u); cv2.imwrite(S+'fp/cielo.png',r.clip(0,255).astype(np.uint8)); cv2.imwrite(S+'pr/cielo.jpg',cv2.resize(r,(1400,700)).clip(0,255).astype(np.uint8))
if __name__=='__main__':
    for q in sys.argv[1:]: orilla('fr6',.2,'fr7') if q=='fr' else orilla('oe5',.24,'oe7') if q=='oe' else cielo()
