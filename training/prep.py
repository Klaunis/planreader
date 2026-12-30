import pyarrow.parquet as pq, io, numpy as np, json, os, sys
from PIL import Image
KIND="other wall floor ceiling window curtain door bed sofa armchair chair table coffee desk cabinet wardrobe shelf counter painting mirror tv lamp light fan plant fridge washer stove sink toilet bath rug".split()
M={'wall':'1','floor':'4','ceiling':'6','window':'9','curtain':'19 64','door':'15 59','bed':'8','sofa':'24','armchair':'31','chair':'20 76 111 32','table':'16','coffee':'65 98','desk':'34','cabinet':'11 45 100','wardrobe':'36','shelf':'25 63','counter':'46 71 74','painting':'23 101 145','mirror':'28','tv':'90 131 142 144 75','lamp':'37','light':'83 86 135','fan':'140','plant':'18 126 67','fridge':'51','washer':'108 130','stove':'72 119 125','sink':'48','toilet':'66','bath':'38 146','rug':'29'}
L=np.zeros(256,np.uint8); L[0]=255
for k,v in M.items():
    for i in v.split(): L[int(i)]=KIND.index(k)
for i in (40,58,132,82,68,56,42,99,113,116,136,138,143,148): L[i]=255   # cushions, blankets and small things say nothing about the furniture under them
names=json.loads(json.dumps(pq.read_schema('v.pq').metadata[b'huggingface'].decode())); names=json.loads(names)['info']['features']['scene_category']['names']
IN=set("bathroom bedroom living_room kitchen dining_room home_office office childs_room hotel_room dorm_room television_room closet dressing_room corridor hallway entrance_hall attic basement studio playroom recreation_room game_room parlor sunroom utility_room laundromat kitchenette galley nursery loft artists_loft dinette_home alcove breakfast_table bow_window_indoor waiting_room conference_room reception lobby youth_hostel poolroom_home home_theater shower room staircase guesthouse bedchamber dining_area cottage chalet storage_room pantry fireplace wet_bar window_seat study_hall library_indoor misc".split())
o=[]
for f,t in (('v',1),('t0',0),('t1',0)):
    P=pq.ParquetFile(f'{f}.pq')
    for b in P.iter_batches(200):
        for r in b.to_pylist():
            c=names[r['scene_category']]
            if c not in IN: continue
            a=L[np.asarray(Image.open(io.BytesIO(r['annotation']['bytes'])))]
            if (a==1).mean()<.08: continue
            im=Image.open(io.BytesIO(r['image']['bytes'])).convert('RGB'); k=420/min(im.size)
            if k<1: im=im.resize((round(im.width*k),round(im.height*k)),Image.BILINEAR)
            j=io.BytesIO(); im.save(j,'JPEG',quality=88); lab=Image.fromarray(a).resize((im.width//2,im.height//2),0); z=io.BytesIO(); lab.save(z,'PNG'); o.append((t,c,j.getvalue(),z.getvalue()))
import pickle; pickle.dump((KIND,o),open('d.pkl','wb')); import collections; print(len(o),sum(x[0] for x in o),collections.Counter(x[1] for x in o).most_common(12))
