import sys; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from lib import *; import onnxruntime as ort
_e=_d=None
def _ses():
    global _e,_d
    if _e is None: o=ort.SessionOptions(); o.intra_op_num_threads=3; _e,_d=[ort.InferenceSession(S+f'modelos/sam/{n}.onnx',o,providers=['CPUExecutionProvider']) for n in ('vision_encoder','prompt_encoder_mask_decoder')]
def recorta(im,cajas):
    """silueta de cada cosa dentro de una ventana comun: cajas = [(x0,y0,x1,y1,[(x,y,1|0)...])]"""
    _ses(); c=np.array([b[:4] for b in cajas]); x0,y0=np.maximum(0,c[:,:2].min(0)-70); x1,y1=np.minimum((im.shape[1],im.shape[0]),c[:,2:].max(0)+70); w=im[y0:y1,x0:x1]; e=1024/max(w.shape[:2]); r=cv2.resize(w,None,fx=e,fy=e,interpolation=cv2.INTER_CUBIC if e>1 else cv2.INTER_AREA)[...,::-1].astype(np.float32); r=(r-(123.675,116.28,103.53))/(58.395,57.12,57.375); p=np.zeros((1024,1024,3),np.float32); p[:r.shape[0],:r.shape[1]]=r
    s=_e.run(None,{'pixel_values':p.transpose(2,0,1)[None].astype(np.float32)}); no=[k.name for k in _e.get_outputs()]; emb=dict(zip(no,s)); out=[]
    for b in cajas:
        P=[(b[0],b[1],2),(b[2],b[3],3)]+(list(b[4]) if len(b)>4 else []); pt=np.array([[[(x-x0)*e,(y-y0)*e] for x,y,_ in P]],np.float32)[None]; lb=np.array([[[l for *_,l in P]]],np.int64); q=_d.run(None,{'input_points':pt,'input_labels':lb,'image_embeddings':emb['image_embeddings'],'image_positional_embeddings':emb['image_positional_embeddings']}); d=dict(zip([k.name for k in _d.get_outputs()],q)); k=int(d['iou_scores'][0,0].argmax()); m=cv2.resize(d['pred_masks'][0,0,k],(1024,1024),interpolation=cv2.INTER_CUBIC)[:r.shape[0],:r.shape[1]]; m=cv2.resize(m,(w.shape[1],w.shape[0]),interpolation=cv2.INTER_AREA if e>1 else cv2.INTER_CUBIC); M=np.zeros(im.shape[:2],np.float32); M[y0:y1,x0:x1]=np.clip(.5+m/6,0,1); out.append(M)
    return out
if __name__=='__main__':
    im=cv2.imread(S+'fp/fr.png'); B=[(1935,2335,2515,2560,[(2200,2450,1)]),(3155,2060,3375,2215,[(3230,2165,1)]),(3400,1812,3500,1950,[(3440,1910,1)]),(3785,1860,3905,1955,[(3850,1900,1)])]; v=im.copy().astype(np.float32); import time; t=time.time()
    for b in B: M=recorta(im,[b])[0]; print(b[:4],M.sum(),round(time.time()-t)); v=v*(1-M[...,None]*.6)+np.array((255,0,255))*M[...,None]*.6; np.save(S+f'fp/s_{b[0]}.npy',M)
    cv2.imwrite(S+'pr/sam.jpg',np.vstack([cv2.resize(v[2280:2600,1880:2560],(1360,640)),cv2.resize(v[1780:2260,3100:3950],(1360,768))]))
