# junta todo lo de las fotos para el visor: luz/foto_f.webp foto_o.webp foto_c.webp foto_s.webp (y livianas en movil/) + foto.json + plano.json['foto']
import sys,pickle,json,base64,time,os; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from rejas import *; import geo,geo_o,lib
WEB=S+'dev/web/'; T0=time.time(); buf=bytearray(); M={}
def mete(a): 
    while len(buf)%4: buf.append(0)
    o=len(buf); buf.extend(a.tobytes()); return [o,int(a.size)]
def dirs(V,lo,la): lo,la=np.radians(lo),np.radians(la); return np.stack([-np.sin(lo)*np.cos(la),np.cos(lo)*np.cos(la),np.sin(la)],-1).astype(np.float32)
# ---- fondos: una malla en abanico desde donde se tomaron las fotos, con la distancia de cada punto
def fondo(n,V,prof,lat_fina):
    lo=np.arange(V['lon'][0],V['lon'][1]+.01,.5); la=np.concatenate([np.arange(V['lat'][0],-60,1.5),np.arange(-60,lat_fina,.5),np.arange(lat_fina,V['lat'][1]+.01,2.)]); la[-1]=V['lat'][1]
    L,A=np.meshgrid(lo,la); D=dirs(V,L,A); t=np.clip(prof(D),1.2,390); M[n]=dict(P=[float(v) for v in V['P']],lon=V['lon'],lat=V['lat'],nx=len(lo),ny=len(la),la=mete(la.astype(np.float32)),d=mete(np.round(np.log(t)/6*65535).astype(np.uint16))); print(n,len(lo),len(la),round(time.time()-T0),'s',flush=True)
def sin_rejas(D):   # la profundidad sin rejas ni baranda: esas van aparte
    der,izq,ba=geo.DER,geo.IZQ,geo.BAR; geo.DER=[geo.ESQ,(8.421,12.051)]; geo.IZQ=[geo.ESQ,(8.421,12.051)]; geo.BAR=[geo.ESQ,(8.421,12.051)]; t=geo.prof_fr(D); geo.DER,geo.IZQ,geo.BAR=der,izq,ba; return telon(P0,CIU_FR,D,t)
def oe_sin(D): d=geo_o.DER; geo_o.DER=[geo.ESQ,(8.421,12.051)]; t=geo_o.prof_oe(D); geo_o.DER=d; return t
# ---- recortes
tiles=[]   # (vista, x0,y0, rgba, R(lon), orden)
B=4
def trozos(V,ppd,im,a,R,grupo,orden,paso=192,x0=0,y0=0):
    h,w=a.shape; ig,ag=np.pad(im,((B,B),(B,B),(0,0)),mode='edge') if im.shape[:2]==a.shape else None,np.pad(a,B)   # con su borde de verdad, para que no se vea la union entre trozos
    if ig is None: ig=cv2.copyMakeBorder(im,B,B,B,B,cv2.BORDER_REPLICATE)
    for j in range(0,w,paso):
        for i in range(0,h,paso):
            q=a[i:i+paso,j:j+paso]; y,x=np.where(q>10)
            if len(x)<4: continue
            ya,yb,xa,xb=i+y.min(),i+y.max()+1,j+x.min(),j+x.max()+1; tiles.append(dict(V=V,ppd=ppd,x=x0+xa,y=y0+ya,rgb=im[ya:yb,xa:xb],a=a[ya:yb,xa:xb],gr=ig[ya:yb+2*B,xa:xb+2*B],ga=ag[ya:yb+2*B,xa:xb+2*B],R=R,g=grupo,o=orden))
def recta_R(P,L): return lambda lon:cortina(P,L,lon)
def plano_en(P,X):   # plano parado, de cara a la camara, que pasa por X
    dx,dy=X[0]-P[0],X[1]-P[1]; l0=np.arctan2(-dx,dy); r=np.hypot(dx,dy); return lambda lon:r/np.maximum(np.cos(np.radians(lon)-l0),.2)
def base3(V,ppd,px,py):
    lo,la=V['lon'][0]+px/ppd,V['lat'][1]-py/ppd; d=dirs(V,np.array([[lo]]),np.array([[la]])); t,_=rayo(V['P'],d); return V['P']+d[0,0]*t[0,0]
def cables(t,vs,ix,W,Hh):   # tres cables de verdad (cintas finas) que pasan por los aisladores y cuelgan un poco entre poste y poste
    LV=36.; h,w=t['a'].shape
    for px,py in t['cable']:
        lo,la=FR['lon'][0]+px/30,FR['lat'][1]-py/30; r=float(plano_en(P0,(*POSTE,0))(np.array(lo))); d=dirs(FR,np.array([[lo]]),np.array([[la]]))[0,0]; X=P0+d*r/np.cos(np.radians(la)); u0=float(FU(X[0],X[1])[0])
        for sg in (-1,1):
            k=np.linspace(0,1,25); u=k*LV*sg; z=X[2]+(float(CALZ(u0+sg*9))-float(CALZ(u0)))/9*k*LV*.9-4*.85*k*(1-k); x,y=X[0]+DV[0]*u,X[1]+DV[1]*u; an=.016+.0009*np.abs(u)   # un pelo mas ancho a lo lejos para que no parpadee
            p=np.concatenate([np.stack([x,z+an,y],1),np.stack([x,z-an,y],1)]); uv=np.concatenate([np.stack([np.full(25,(t['ax']+w/2)/W),np.full(25,1-(t['ay']+1)/Hh)],1),np.stack([np.full(25,(t['ax']+w/2)/W),np.full(25,1-(t['ay']+h-1)/Hh)],1)])
            b=sum(len(v) for v in vs[0]); vs[0].append(np.column_stack([p,uv])); i=np.arange(24)+b; ix[0].append(np.stack([i,i+25,i+1,i+1,i+25,i+26],1).ravel())
def dibuja():
    fr3=cv2.imread(S+'fp/fr3.png'); oe=cv2.imread(S+'fp/oe.png'); g=lambda n:np.load(S+f'fp/{n}.npy')
    k=g('a_der'); us=9.62-1143/90; lim=int((np.degrees(np.arctan2(-(FP(us,-5.95)[0]-P0[0]),FP(us,-5.95)[1]-P0[1]))+64)*30); print('corte',us,lim); k[:,lim:]=0; far=lambda X:float(np.hypot(X[0]-3.,X[1]-4.6))
    der=list(geo.DER); trozos(FR,30,fr3,k,recta_R(P0,[ (geo.ESQ[0]+.35,geo.ESQ[1]+.069)]+der[1:]),0,12.); trozos(FR,30,fr3,g('a_izq'),recta_R(P0,geo.IZQ),0,14.); trozos(FR,30,fr3,g('a_bar'),recta_R(P0,geo.BAR),0,13.)
    trozos(OE,26,oe,g('ao_der'),recta_R(P1,der),2,16.); mu=[(m[0],m[1]) for m in geo_o.MUX]; i0=min(range(len(mu)),key=lambda i:mu[i][0]); trozos(OE,26,oe,g('ao_bar'),recta_R(P1,mu[i0:]+[(6,8)]),1,9.)
    fr2=cv2.imread(S+'fp/fr2.png')
    for c in pickle.load(open(S+'fp/c3.pkl','rb')): X=base3(FR,30,*c['base']); X=X if c['n']!='p1' else P0+(X-P0)*(29.7-(.379*P0[0]+.925*P0[1]))/(.379*(X[0]-P0[0])+.925*(X[1]-P0[1])); h,w=c['a'].shape; trozos(FR,30,fr2[c['y']:c['y']+h,c['x']:c['x']+w],c['a'],plano_en(P0,X),0,far(X),320,c['x'],c['y']); print(c['n'],X.round(1),end=' ')
    p=cv2.imread(S+'fp/c_poste.png',-1); trozos(FR,30,p[...,:3],p[...,3],plano_en(P0,(*POSTE,0)),0,8.,192,3040,560)
    ca=np.zeros((16,64,4),np.uint8); ca[...,:3]=(34,32,31); ca[4:12,:,3]=255   # pedacito de cable
    tiles.append(dict(V=FR,ppd=30,x=0,y=0,rgb=ca[...,:3],a=ca[...,3],gr=np.pad(ca[...,:3],((B,B),(B,B),(0,0)),mode='edge'),ga=np.pad(ca[...,3],((B,B),(0,0))) if 0 else np.pad(ca[...,3],B),R=None,g=0,o=7.5,cable=[(3469,611),(3453,933),(3438,1302)])); print(len(tiles),'trozos')
    # atlas por estantes
    esc=1.; W=2048; ts=sorted(tiles,key=lambda t:-t['a'].shape[0]); x=y=f=0
    for t in ts:
        h,w=t['a'].shape; h+=2*B; w+=2*B
        if x+w>W: x=0; y+=f; f=0
        t['ax'],t['ay']=x+B,y+B; x+=w; f=max(f,h)
    Hh=int(np.ceil((y+f)/64)*64); A=np.zeros((Hh,W,4),np.uint8)
    for t in ts:
        h,w=t['a'].shape; c=t['gr'].astype(np.float32); al=t['ga'].astype(np.float32)/255; z=c.copy(); k=(al>.55).astype(np.float32)[...,None]; n,d=c*k,k
        for s in (1,2,4,8,16,40): n2,d2=cv2.GaussianBlur(c*k,(0,0),s),cv2.GaussianBlur(k,(0,0),s); d2=d2.reshape(*d2.shape[:2],1); m=(d<.02)&(d2>=.02); n=np.where(m,n2,n); d=np.where(m,d2,d)
        z=np.where(d>.02,n/np.maximum(d,1e-4),c); A[t['ay']-B:t['ay']+h+B,t['ax']-B:t['ax']+w+B]=np.dstack([z,t['ga']]).clip(0,255)   # el color del borde sale de adentro del recorte
    # mallas: rejilla por trozo; los que estan mas lejos se dibujan primero
    vs=[[],[],[]]; ix=[[],[],[]]
    for t in sorted(tiles,key=lambda t:-t['o']):
        if 'cable' in t: g=0; cables(t,vs,ix,W,Hh); continue
        h,w=t['a'].shape; V,q=t['V'],t['ppd']; nx,ny=max(2,int(np.ceil(w/32))+1),max(2,int(np.ceil(h/32))+1); X,Y=np.meshgrid(np.linspace(0,w,nx),np.linspace(0,h,ny)); lo,la=V['lon'][0]+(t['x']+X)/q,V['lat'][1]-(t['y']+Y)/q; r=t['R'](lo)
        if np.isnan(r).any(): r=np.where(np.isnan(r),np.nanmean(r) if np.isfinite(r).any() else 1,r); print('fuera de linea',t['x'],t['y'],end=' ')
        D=dirs(V,lo,la); d=r/np.cos(np.radians(la)); 
        if t['g']==1: pis=lib.piso; lib.piso=geo_o.piso
        s,_=rayo(V['P'],D); 
        if t['g']==1: lib.piso=pis
        abajo=la<np.radians(0)+1; d=np.where(abajo,np.minimum(d,s*.992),d); p=V['P']+D*d[...,None]; g=t['g']; b=sum(len(v) for v in vs[g]); vs[g].append(np.column_stack([p.reshape(-1,3)[:,[0,2,1]],((t['ax']+X)/W).ravel(),(1-(t['ay']+Y)/Hh).ravel()]))
        i=np.arange(nx*ny).reshape(ny,nx)[:-1,:-1].ravel()+b; ix[g].append(np.stack([i,i+nx,i+1,i+1,i+nx,i+nx+1],1).ravel())
    M['c']=[dict(v=mete(np.concatenate(vs[g]).astype(np.float32)),i=mete(np.concatenate(ix[g]).astype(np.uint32))) for g in range(3)]; print('atlas',A.shape,'vertices',[sum(map(len,v)) for v in vs]); return A
def webp(n,a,q,lado=None):
    from PIL import Image
    im=Image.fromarray(a[...,[2,1,0]+([3] if a.shape[2]==4 else [])]); 
    for d,l in (('',lado[0]),('movil/',lado[1])):
        os.makedirs(WEB+d+'luz',exist_ok=True); z=im if l==im.width else im.resize((l,round(im.height*l/im.width)),Image.LANCZOS); z.save(f'{WEB}{d}luz/{n}.webp',quality=q,method=5,exact=True); print(n,d,z.size,round(os.path.getsize(f'{WEB}{d}luz/{n}.webp')/1e3),'KB')
if __name__=='__main__':
    fondo('f',FR,sin_rejas,2.); fondo('o',OE,oe_sin,8.); A=dibuja(); webp('foto_c',A,86,(2048,1448))
    if 'solo' not in sys.argv:
        webp('foto_f',cv2.imread(S+'fp/fr7.png'),82,(4096,2560)); webp('foto_o',cv2.imread(S+'fp/oe7.png'),82,(3328,2048)); webp('foto_s',cv2.imread(S+'fp/cielo.png'),82,(2048,1280))
    M['poste']=[*POSTE,RP]; pickle.dump((bytes(buf),M),open(S+'fp/foto.pkl','wb')); json.dump(dict(datos=base64.b64encode(bytes(buf)).decode()),open(WEB+'foto.json','w')); p=json.load(open(WEB+'plano.json')); p['foto']=M; json.dump(p,open(WEB+'plano.json','w'),separators=(',',':')); print('bin',len(buf)//1000,'KB',round(time.time()-T0),'s')
