# lado del cerro (foto del costado): reja y baranda aparte, sin carros ni reflejos del vidrio. Y, en la vista de frente, el fondo detras de los panos de arriba
import sys,time; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from rejas import *; from lama import repara
q=sys.argv[1]; t=time.time(); e=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
if q=='mo':
    im=cv2.imread(S+'fp/oe.png'); H,W=im.shape[:2]; us,hs,P,r,am,gr,az=der(im,OE,26); a=alfa_oe(r,gr); np.save(S+'fp/ao_der.npy',(a_pano(a,P,im.shape,OE,26)*255).astype(np.uint8)); b=a_pano(alfa_oe(r,gr,False),P,im.shape,OE,26); b0=alfa_der(r,am,gr,az,False); b0[:,1150:]=0; b=np.maximum(b,a_pano(b0,P,im.shape,OE,26))
    x=np.where(a[:,1990:3034].max(0)>0)[0]; k=np.zeros_like(a); k[:,2015:3034]=(a[:,2015:3034]>0); k=a_pano(k,P,im.shape,OE,26)   # panos lejanos: se borra todo el alto
    w=lambda x,y:(2020+x/1.7,1520+y/1.7); v=lambda x,y:(3080+x/1.7,1520+y/1.7); R=np.zeros((H,W),np.uint8); L=lambda p,g:cv2.polylines(R,[np.round(np.array(p,float)*16).astype(np.int32)],False,255,g,cv2.LINE_AA,4)
    A=[w(*z) for z in ((463,432),(480,365),(510,315),(600,241),(725,173),(858,118),(920,105),(985,104),(1080,109),(1250,136),(1460,156),(1640,164))]; B=[w(*z) for z in ((1640,163),(1715,167),(1800,184),(1870,186))]+[v(*z) for z in ((50,184),(235,199),(390,212),(650,233),(830,240),(1130,253),(1500,259),(1836,260))]
    L(A,6); L(B,9); L([w(*z) for z in ((468,482),(508,397),(600,313),(725,236),(858,186),(920,176),(985,174),(1080,181),(1250,213),(1460,243),(1635,268))],6); L([w(*z) for z in ((1630,267),(1720,277),(1870,293))]+[v(*z) for z in ((240,316),(650,356),(1140,386),(1680,400),(1836,401))],9)
    for z,g in (([w(464,430),w(465,540)],6),([w(507,325),w(510,457)],6),([w(600,245),w(601,382)],6),([w(724,172),w(724,307)],6),([w(858,118),w(857,250)],6),([w(980,104),w(979,247)],6),([w(1077,108),w(1076,265)],6),([w(1251,138),w(1247,318)],7),([w(1460,156),w(1463,344)],7),([w(1716,170),w(1722,394)],8),([v(237,203),v(250,446)],8),([v(648,235),v(657,496)],9),([v(1130,255),v(1150,533)],9),([v(1676,262),v(1690,557)],10)): L(z,g)
    np.save(S+'fp/ao_bar.npy',R); m=cv2.dilate(((b>.15)|(R>40)).astype(np.uint8),e(5))|cv2.dilate((k>.3).astype(np.uint8),e(9)); D=lambda *z:cv2.rectangle(m,z[:2],z[2:],1,-1)
    for z in ((2186,1478,2242,1530),(395,1682,448,1730),(536,1640,648,1684),(672,1660,740,1700),(865,1580,925,1625)): D(*z)
    cv2.imwrite(S+'fp/mo.png',m*255); g=np.zeros((H,W),np.uint8); cv2.fillPoly(g,[np.array([(812,985),(996,985),(996,1390),(812,1390)],np.int32)],1); cv2.imwrite(S+'fp/mo2.png',g*255)
    z=im.astype(np.float32); z=z*(1-.6*(m|g)[...,None])+np.array((255,0,255))*.6*(m|g)[...,None]; cv2.imwrite(S+'pr/mo.jpg',cv2.resize(z[900:2700].astype(np.uint8),None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA))
elif q=='oe':
    im=cv2.imread(S+'fp/oe.png'); m,g=[cv2.imread(S+f'fp/{n}.png',0)//255 for n in ('mo','mo2')]; r,n=repara(im,g,.4,300,4); r,k=repara(r,m,1.,360); cv2.imwrite(S+'fp/oe4.png',r); print('LISTO oe',n+k,round(time.time()-t),'s')
elif q=='fr':
    im=cv2.imread(S+'fp/fr4.png'); a=np.load(S+'fp/a_der.npy')>10; a[:,:3640]=False; a[:,4600:]=False; m=cv2.dilate(a.astype(np.uint8),e(11)); r,n=repara(im,m,.7,320); cv2.imwrite(S+'fp/fr5.png',r); print('LISTO fr',n,round(time.time()-t),'s')
