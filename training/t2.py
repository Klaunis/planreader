import torch,time,numpy as np
from transformers import EomtForUniversalSegmentation
torch.set_num_threads(2); m=EomtForUniversalSegmentation.from_pretrained('.').eval()
MEAN=torch.tensor([.485,.456,.406])[:,None,None]; STD=torch.tensor([.229,.224,.225])[:,None,None]
def seg(a):  # a: n,3,512,512 uint8 -> n,150,128,128 scores
    x=(torch.tensor(np.stack(a)).float()/255-MEAN)/STD
    with torch.no_grad(): o=m(pixel_values=x)
    c=o.class_queries_logits.float().softmax(-1)[...,:-1]; k=o.masks_queries_logits.float().sigmoid(); return torch.einsum('bqc,bqhw->bchw',c,k)
if __name__=='__main__':
    from PIL import Image
    im=Image.open('photo.png').convert('RGB'); w,h=im.size; N=[l.strip() for l in open('/dev/null')]
    S=[np.asarray(im.crop((x,0,x+int(h*1.6),h)).resize((512,512),2)).transpose(2,0,1) for x in (0,400,900,1300)]
    t=time.time(); z=seg(S[:1]); print(time.time()-t); t=time.time(); z=seg(S); print(z.shape,time.time()-t); np.save('z.npy',z.argmax(1).numpy())
