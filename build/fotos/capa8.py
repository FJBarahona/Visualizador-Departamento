import sys,pickle,time; sys.path.insert(0,__import__('os').environ['TRABAJO']+'/fp'); from lib import *; from lama import repara
im=cv2.imread(S+'fp/fr7a.png'); H,W=im.shape[:2]; t0=time.time(); f=lambda *q:np.array([(x/.38,y/.38) for x,y in q],np.int32); m=np.zeros((H,W),np.uint8)
for t in pickle.load(open(S+'fp/cables.pkl','rb')):
    t=t[t[:,1]<1520-0*t[:,0]]; t=t[(t[:,1]<1330)|(t[:,0]<1300)]
    if len(t)>5 and t[:,1].max()<1500: cv2.polylines(m,[t.round().astype(np.int32)],False,1,44)
for q in (((325,472),(590,355),(780,295),(975,262)),((980,283),(1130,272),(1290,268),(1380,290),(1540,345),(1590,358)),((490,522),(805,443)),((955,405),(1140,375),(1310,365),(1400,388),(1525,417)),((1140,450),(1160,454)),((1182,68),(1196,76))): cv2.polylines(m,[f(*q)],False,1,40)
casas=np.zeros_like(m); cv2.fillPoly(casas,[f((0,560),(330,560),(420,530),(520,500),(700,505),(900,530),(1050,490),(1500,485),(1620,480),(1700,455),(1824,410),(1824,1482),(0,1482))],1); m[casas>0]=0
r,n=repara(im,m,.3,300,5); m2=np.zeros_like(m)
for x,y in ((290,1085),(371,1117),(455,1147),(721,1192)): cv2.rectangle(m2,tuple(f((x-10,y-24))[0].tolist()),tuple(f((x+10,y+24))[0].tolist()),1,-1)
cv2.fillPoly(m2,[f((697,1048),(716,1052),(800,1108),(880,1200),(955,1268),(925,1275),(885,1240),(880,1215),(800,1192),(745,1170),(700,1090))],1); r,k=repara(r,m2,.45,300); cv2.imwrite(S+'fp/fr7.png',r); print('cielo',n,k,round(time.time()-t0),'s'); cv2.imwrite(S+'pr/f8.jpg',cv2.resize(r[:3500],None,fx=.33,fy=.33,interpolation=cv2.INTER_AREA),[1,85])
