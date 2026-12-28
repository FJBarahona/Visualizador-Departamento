# 1) junta2.py ajusta fr|oe : desvios y colores entre fotos (12 px por grado)   2) junta2.py pinta fr|oe foto ppd [poste] : esa foto en la vista comun
import sys,time; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from geo import *
q=sys.argv[2]; V=dict(fr=FR,oe=OE)[q]; ORD=dict(fr=(7101,7102,7098,7099,7100,7108,7109,7107,7105),oe=(7105,7104,7103,7106))[q]; VID=(7107,7108,7109,7104,7105,7106); t0=time.time()
def prof(D):
    import os; k=S+f'fp/{q}_prof_{D.shape[0]}_{D.shape[1]}.npy'
    if os.path.exists(k): return np.load(k)
    t=prof_(D); np.save(k,t); return t
def prof_(D):
    if q=='fr': return telon(P0,CIU_FR,D,prof_fr(D))
    from geo_o import prof_oe; return prof_oe(D)
def nucleo(im,s): return cv2.GaussianBlur(im,(0,0),.45*s) if s>1.3 else im
def color(im,K):
    """matriz para lo de abajo y otra para el cielo, que es mucho mas claro"""
    if K is None: return im
    out=np.empty_like(im)
    for i in range(0,im.shape[0],400):
        L=np.clip(lin(im[i:i+400]),0,1); l=np.log(L+.01); z=l@K['g'][:3]+(l[...,1]**2)[...,None]*K['g'][3]+K['g'][4]; zs=(l-K['s'][0])*K['s'][1]+K['s'][2]; y=L@np.array((.07,.72,.21),np.float32); s=np.clip((y-K['c'][0])/(K['c'][1]-K['c'][0]),0,1)[...,None]; s=s*s*(3-2*s); out[i:i+400]=srgb(np.exp(z*(1-s)+zs*s)-.01)
    return out
if sys.argv[1]=='ajusta':
    ppd=12; D=malla(V,ppd); H,W=D.shape[:2]; T=cv2.resize(prof(malla(V,6)),(W,H),interpolation=cv2.INTER_NEAREST); X=V['P'].astype(np.float32)+D*T[...,None]; lat=(V['lat'][1]-(np.arange(H)+.5)/ppd)[:,None]*np.ones((1,W),np.float32); lon=(V['lon'][0]+(np.arange(W)+.5)/ppd)[None]*np.ones((H,1),np.float32); Yp,Xp=np.mgrid[0:H,0:W].astype(np.float32); C=None; R={}
    cerca=((lon>36.8)&(lon<44.5)&(lat>-56)&(lat<27)|(lon>36)&(lon<57)&(lat>-24)&(lat<-19)|(lon>36)&(lon<56)&(lat>-1)&(lat<29)) if q=='fr' else np.zeros((H,W),bool)
    g=lambda im:cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY))
    for n in ORD:
        im=foto(n); c=CF[n]; im=nucleo(im,c['fp']*np.pi/180/ppd); x,y,ok=pix(n,X); b=np.minimum(np.minimum(x,c['w']-1-x)/c['w'],np.minimum(y,c['h']-1-y)/c['h']); m=ok&(b>.004); a=cv2.remap(im,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); a[~m]=0; K=None; fl=np.zeros((H,W,2),np.float32)
        if C is not None:
            ov=m&Cm&(lat<9)&~cerca; ov=cv2.erode(ov.astype(np.uint8),np.ones((9,9)))>0; F=cv2.DISOpticalFlow_create(2); F.setFinestScale(0 if n not in VID else 1); g0,g1=g(C),g(a); u=~(m&Cm&(lat<11)); g0[u]=0; g1[u]=0; f=F.calc(g0,g1,None); bk=F.calc(g1,g0,None); rt=f+cv2.remap(bk,Xp+f[...,0],Yp+f[...,1],cv2.INTER_LINEAR); w=(ov&(np.hypot(*rt.transpose(2,0,1))<1)&(np.hypot(*f.transpose(2,0,1))<16)).astype(np.float32)
            o=np.zeros_like(f); acc=np.zeros((H,W),np.float32); num=f*w[...,None]
            for sg in ((30,60,110) if n in (7098,7099,7100) else (7,14,32,80)):
                A=cv2.GaussianBlur(num,(0,0),sg); B=cv2.GaussianBlur(w,(0,0),sg); p=np.clip(B*8-.4,0,1)*(1-acc); o+=A/np.maximum(B,1e-6)[...,None]*p[...,None]; acc+=p
            o+=(num.sum((0,1))/max(1,w.sum()))*(1-acc)[...,None]; o*=np.exp(-np.maximum(0,cv2.distanceTransform((~ov).astype(np.uint8),cv2.DIST_L2,3)-20)/90)[...,None]; fl=o.astype(np.float32)
            x2,y2=[cv2.remap(k,Xp+fl[...,0],Yp+fl[...,1],cv2.INTER_LINEAR) for k in (x,y)]; b=np.minimum(np.minimum(x2,c['w']-1-x2)/c['w'],np.minimum(y2,c['h']-1-y2)/c['h']); m=ok&(b>.004); a=cv2.remap(im,x2,y2,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); a[~m]=0
            r=lambda i:cv2.resize(cv2.GaussianBlur(i,(0,0),3),(W//4,H//4),interpolation=cv2.INTER_AREA); mm=cv2.resize(cv2.erode((Cm&m&~cerca).astype(np.uint8),np.ones((9,9))),(W//4,H//4),interpolation=cv2.INTER_NEAREST)>0; la=cv2.resize(lat,(W//4,H//4)); A,B=lin(r(a)),lin(r(C)); k=mm&(la<4)&(A.max(-1)<.9)&(B.max(-1)<.9)&(A.min(-1)>.004); a_,b_=np.log(A[k]+.01),np.log(B[k]+.01); Q=np.column_stack([a_,a_[:,1:2]**2,np.ones(len(a_))]); wt=np.ones(len(a_)); rg=np.diag([20,20,20,8,.01])
            for it in range(12): G=np.linalg.solve((Q*wt[:,None]).T@Q+rg,(Q*wt[:,None]).T@b_+rg@np.eye(5,3)); wt=1/(1+(abs(Q@G-b_).max(-1)/.12)**2)
            k=mm&(la>9.5)&(A[...,1]>.12); K=dict(g=G.astype(np.float32))
            if k.sum()>200: ls,lt=np.log(A[k]+.01),np.log(B[k]+.01); K['s']=(ls.mean(0).astype(np.float32),np.clip(lt.std(0)/ls.std(0),.7,1.2).astype(np.float32),lt.mean(0).astype(np.float32)); K['c']=(.22,.42)
            else: K['s']=(np.zeros(3,np.float32),np.ones(3,np.float32),np.zeros(3,np.float32)); K['c']=(9,10)
            print(n,'calza',round(float(w.sum()/max(1,ov.sum())),2),'px',np.round(np.percentile(np.hypot(*f[w>0].T),[50,90]),1),'color',np.round(np.sqrt((wt[:,None]*(Q@G-b_)**2).sum(0)/wt.sum()),3),'cielo',int(k.sum()),round(time.time()-t0),'s',flush=True)
            a=color(a,K); a[~m]=0
        R[n]=dict(fl=fl,K=K)
        if C is None: C,Cm=a.copy(),m.copy()
        else: k=m&~Cm; C[k]=a[k]; Cm|=m
    import pickle; pickle.dump(R,open(S+f'fp/{q}_aj.pkl','wb')); cv2.imwrite(S+f'pr/aj_{q}.jpg',C,[1,88])
elif sys.argv[1]=='prof': prof(malla(V,10))
else:
    import pickle; n,ppd=int(sys.argv[3]),float(sys.argv[4]); po='poste' in sys.argv; R=pickle.load(open(S+f'fp/{q}_aj.pkl','rb'))[n]; c=CF[n]; D=malla(V,ppd); H,W=D.shape[:2]
    # solo la ventana que toca esta foto
    d=malla(V,2); x,y,ok=pix(n,V['P'].astype(np.float32)+d*30); m=ok&(x>-90)&(x<c['w']+90)&(y>-90)&(y<c['h']+90); ys,xs=np.where(m); e=ppd/2; y0,y1,x0,x1=[int(v) for v in (max(0,(ys.min()-2)*e),min(H,(ys.max()+3)*e),max(0,(xs.min()-2)*e),min(W,(xs.max()+3)*e))]; D=D[y0:y1,x0:x1]; h,w=D.shape[:2]
    if po: T=RP/np.maximum(np.hypot(D[...,0],D[...,1]),1e-3)
    else:
        T0=prof(malla(V,10)); mx,my=np.meshgrid(((np.arange(x0,x1)+.5)/ppd*10-.5).astype(np.float32),((np.arange(y0,y1)+.5)/ppd*10-.5).astype(np.float32)); T=cv2.remap(T0,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if not po and n!=ORD[0]:
        mx,my=np.meshgrid(((np.arange(x0,x1)+.5)/ppd*12-.5).astype(np.float32),((np.arange(y0,y1)+.5)/ppd*12-.5).astype(np.float32)); f=cv2.remap(R['fl'],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        lo=np.radians(V['lon'][0]+(mx+f[...,0]+.5)/12); la=np.radians(V['lat'][1]-(my+f[...,1]+.5)/12); D=np.stack([-np.sin(lo)*np.cos(la),np.cos(lo)*np.cos(la),np.sin(la)],-1).astype(np.float32)
        T=cv2.remap(T0,(mx+f[...,0]+.5)/1.2-.5,(my+f[...,1]+.5)/1.2-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    x,y,ok=pix(n,V['P'].astype(np.float32)+D*T[...,None]); b=np.minimum(np.minimum(x,c['w']-1-x)/c['w'],np.minimum(y,c['h']-1-y)/c['h']); m=ok&(b>.004); a=cv2.remap(nucleo(foto(n),c['fp']*np.pi/180/ppd),x,y,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    if n in VID and ppd>16: a=np.clip(a.astype(np.float32)*1.55-cv2.GaussianBlur(a,(0,0),ppd/14).astype(np.float32)*.55,0,255).astype(np.uint8)
    a=color(a,R['K'])
    if q=='oe': a=color(a,pickle.load(open(S+'fp/fr_aj.pkl','rb'))[7105]['K'])     # al mismo color que el lado de la calle
    a[~m]=0; pr=(.02 if n==7107 else .22) if n in VID else 1; w_=np.where(m,np.clip(b/.10,0,1)*pr+.005,0); np.savez(S+f'fp/{q}_{n}{"_p" if po else ""}.npz',a=a,w=(w_*200).round().clip(0,255).astype(np.uint8),o=np.array((y0,x0,H,W))); print(q,n,a.shape,round(time.time()-t0),'s')
