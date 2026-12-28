import sys; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from lib import *; import onnxruntime as ort
_s=None
def _lama(a,m):
    global _s
    if _s is None: o=ort.SessionOptions(); o.intra_op_num_threads=3; _s=ort.InferenceSession(S+'modelos/lama/lama.onnx',o,providers=['CPUExecutionProvider'])
    i=[k.name for k in _s.get_inputs()]; r=_s.run(None,{i[0]:(a[...,::-1].transpose(2,0,1)[None]/255).astype(np.float32),i[1]:(m[None,None]>0).astype(np.float32)})[0][0].transpose(1,2,0)[...,::-1]; return np.clip(r*(255 if r.max()<=1.5 else 1),0,255)
def repara(im,m,esc=1.0,paso=320,suave_=2):
    """rellena lo marcado, por cuadros de 512 a la escala pedida"""
    H,W=m.shape; h,w=int(round(H*esc)),int(round(W*esc)); a=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32) if esc!=1 else im.astype(np.float32).copy(); k=(cv2.resize(m.astype(np.uint8)*255,(w,h),interpolation=cv2.INTER_AREA)>20) if esc!=1 else m>0
    ph,pw=max(0,512-h),max(0,512-w); a=np.pad(a,((0,ph),(0,pw),(0,0)),mode='reflect' if ph<h and pw<w else 'edge'); k=np.pad(k,((0,ph),(0,pw))); hh,ww=k.shape; ref=a.copy(); num=np.zeros_like(a); den=np.zeros((hh,ww,1),np.float32); v=np.hanning(514)[1:-1]; v=(np.outer(v,v)+1e-3)[...,None].astype(np.float32); n=0
    for y in sorted({min(y,hh-512) for y in range(0,hh,paso)}):
        for x in sorted({min(x,ww-512) for x in range(0,ww,paso)}):
            km=k[y:y+512,x:x+512]
            if not km.any(): continue
            num[y:y+512,x:x+512]+=_lama(ref[y:y+512,x:x+512],km)*v; den[y:y+512,x:x+512]+=v; n+=1
    r=np.where(den>0,num/np.maximum(den,1e-6),a)[:h,:w]
    if esc!=1: r=cv2.resize(r,(W,H),interpolation=cv2.INTER_CUBIC)
    g=cv2.GaussianBlur(cv2.dilate(m.astype(np.uint8),np.ones((3,3))).astype(np.float32),(0,0),suave_)[...,None]; g=np.maximum(g,(m>0)[...,None].astype(np.float32)); return np.clip(im*(1-g)+r*g,0,255).astype(np.uint8),n
if __name__=='__main__':
    import time; t=time.time(); im=cv2.imread(S+'fp/fr.png')[1900:3100,1000:2500]; m=np.zeros(im.shape[:2],np.uint8); cv2.line(m,(0,300),(1499,700),1,20); r,n=repara(im,m); cv2.imwrite(S+'pr/lama.jpg',cv2.resize(np.vstack([np.where(m[...,None]>0,255,im).astype(np.uint8),r]),None,fx=.6,fy=.6)); print(n,round(time.time()-t,1),'s')
