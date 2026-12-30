import sys,glob,io,pickle,re,time,numpy as np,torch
from PIL import Image
sys.path.insert(0,'/tmp/eye'); from t2 import seg
src=open('prep.py').read().split('names=')[0].replace("import pyarrow.parquet as pq, ","import "); exec(src)   # KIND, L (ADE number -> kind)
A=np.zeros(151,np.uint8)
for i in range(1,151): A[i]=L[i]
F=[f for f in sorted(glob.glob('panos/*.jpg')) if re.search(r'living|dining|kitchen|bed|bath|work|studio|office|hotel|lounge|tea-room|piano|wash|cloak|apart|loft|small|photo|empty|home|house|cabin|room',f.split('/')[-1]) and not re.search('abandon|lantern|boiler|church|cinema|hospital|industrial',f)]
rng=np.random.default_rng(11); order=rng.permutation(len(F)); print(len(F),flush=True); out=[]; t=time.time()
def strip(P,up,W=2048):           # the photo unrolled, up to `up` radians above and below eye level, seen as a phone sees it
    h=P.shape[0]; H=int(2*np.tan(up)*W/(2*np.pi)); y=(np.arange(H)+.5)/H; e=np.arctan((.5-y)*2*np.tan(up)); r=np.clip(((.5-e/np.pi)*h).astype(int),0,h-1); return np.asarray(Image.fromarray(P[r]).resize((W,H),2))
for n,i in enumerate(order):
    test=n%10==0; P=np.asarray(Image.open(F[i]).convert('RGB')); B,M=[],[]
    for k in range(4):
        up=rng.uniform(.38,.62) if k<2 else .847; S=strip(np.roll(P,rng.integers(P.shape[1]),1),up); H=S.shape[0]; s=min(S.shape[1],int(H*(rng.uniform(1,2.1) if k<2 else rng.uniform(.9,1.5)))); x=rng.integers(0,S.shape[1]-s+1); c=Image.fromarray(S[:,x:x+s]).resize((512,512),2); B.append(np.asarray(c).transpose(2,0,1)); M.append(c)
    Z=seg(B)
    for c,z in zip(M,Z):
        K=np.zeros((32,128,128),np.float32); 
        for a in range(150):
            g=L[a+1]
            if g!=255: K[g]+=z[a].numpy()
        ig=sum(z[a].numpy() for a in range(150) if L[a+1]==255); b=K.argmax(0).astype(np.uint8); m=K.max(0); b[(m<.35)|(ig>m)]=255
        j=io.BytesIO(); c.save(j,'JPEG',quality=88); q=io.BytesIO(); Image.fromarray(b).resize((256,256),0).save(q,'PNG'); out.append((int(test),'pano',j.getvalue(),q.getvalue(),F[i].split('/')[-1]))
    if n%25==0: pickle.dump(out,open('p.pkl.tmp','wb')); import os; os.replace('p.pkl.tmp','p.pkl'); print(n,round((time.time()-t)/60,1),'min',flush=True)
pickle.dump(out,open('p.pkl','wb')); print('done',len(out),flush=True)
