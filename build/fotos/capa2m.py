# recortes de rejas y baranda llevados a la vista de las fotos: fp/a_der.npy a_izq a_bar
import sys,time; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from rejas import *
im=cv2.imread(S+'fp/fr2.png'); q=sys.argv[1]; t=time.time()
if q=='der':
    us,hs,P,r,am,gr,az=der(im); r2=primer(r); k=(abs(r2.astype(int)-r).sum(-1)>0).astype(np.float32); f=cv2.GaussianBlur(r2,(0,0),.8).astype(np.float32); B,G,R=f[...,0],f[...,1],f[...,2]; mx,mn=f.max(-1),f.min(-1); gr=np.where(k>0,ss(80,104,mn)*(1-ss(38,55,mx-mn)),gr); a=alfa_der(r2,am,gr,az); b=a_pano(alfa_der(r2,am,gr,az,False),P,im.shape)
    ESQN=np.zeros(im.shape[:2],np.uint8); [cv2.fillPoly(ESQN,[np.array(l,np.int32)],255,cv2.LINE_AA) for l in ([(2518,3190),(2542,3186),(2530,3326),(2508,3338)],[(2500,3140),(2542,3187),(2522,3193),(2500,3172)],[(2538,3192),(2568,3190),(2568,3198),(2538,3199)],[(2566,3059),(2587,3060),(2579,3280),(2557,3280)],[(2498,3186),(2522,3189),(2522,3193),(2498,3192)],[(2532,3276),(2660,3266),(2660,3272),(2532,3284)])]; b=np.maximum(b,ESQN/255.); np.save(S+'fp/b_der.npy',(b*255).astype(np.uint8)); cv2.fillPoly(ESQN,[np.array([(2499,3340),(2534,3326),(2536,3265),(2640,3252),(2640,3346),(2499,3360)],np.int32)],255,cv2.LINE_AA)
    for c in range(3): im[...,c]=np.where(a_pano(cv2.dilate(k,np.ones((3,3))),P,im.shape)>.5,a_pano(r2[...,c].astype(np.float32),P,im.shape),im[...,c])
    cv2.imwrite(S+'fp/fr3.png',im)
elif q=='izq': _,_,P,r,a=izq(im)
else: _,_,P,r,a=bar(im)
o=a_pano(a,P,im.shape); o=np.maximum(o,ESQN/255.) if q=='der' else o; np.save(S+f'fp/a_{q}.npy',(o*255).astype(np.uint8)); print(q,(o>.3).sum(),round(time.time()-t,1),'s')
