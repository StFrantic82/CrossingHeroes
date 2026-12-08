import pickle, numpy as np, cv2
from PIL import Image
A='/home/claude/crossingheroes/a/'; OUT='/home/claude/work/out/'
import os; os.makedirs(OUT,exist_ok=True)
S=470
res=pickle.load(open('crops.pkl','rb'))
def ours(n): return np.asarray(Image.open(A+n+'.webp').convert('RGB').resize((S,S),Image.LANCZOS)).astype(np.float32)
def feather(mask,r=6):
    d=cv2.distanceTransform((mask>0).astype(np.uint8),cv2.DIST_L2,5); return np.clip(d/r,0,1)
R0,R1=70,400   # bande frise+illustration
I0,I1=90,380   # illustration seule
# --- remplissages ---
def fill_shiftmap(k):
    img,vm=res[k]; rgb=img[...,:3]; bgr=cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR); o=np.zeros_like(bgr)
    cv2.xphoto.inpaint(bgr,(vm>0).astype(np.uint8),o,cv2.xphoto.INPAINT_SHIFTMAP); return cv2.cvtColor(o,cv2.COLOR_BGR2RGB).astype(np.float32)
def fill_mirror(k):
    img,vm=res[k]; rgb=img[...,:3].astype(np.float32); return rgb[:,::-1].copy()
def fill_booster():
    img,vm=res['t12']; card=img[...,:3].astype(np.float32); w=np.load('t12_boost.npy').astype(np.float32)
    rows=np.arange(S)[:,None]; sel=(vm>0)&(rows>200)&(rows<I1)
    sel=cv2.erode(sel.astype(np.uint8),np.ones((9,9)))>0
    X=np.c_[w[sel],np.ones(sel.sum())]; Y=card[sel]
    M,*_=np.linalg.lstsq(X,Y,rcond=None)
    return np.clip(np.c_[w.reshape(-1,3),np.ones(S*S)]@M,0,255).reshape(S,S,3)
def art(k,fill,frieze_from):
    img,vm=res[k]; off=img[...,:3].astype(np.float32); vis=(vm>0)
    a=fill.copy()
    rows=np.arange(S)[:,None]*np.ones((1,S))
    if frieze_from is not None:
        fr=((rows<I0)|(rows>=I1)); a[fr]=frieze_from[fr]
    wv=feather(vis,5)[...,None]
    return off*wv+a*(1-wv)
# --- icônes cheval ---
t9=res['t9'][0][...,:3].astype(np.float32); o9=ours('t109a')
BIG=(14,411,49,48); SM=(418,414,39,38)
def box(a,b): x,y,w,h=b; return a[y:y+h,x:x+w]
tpl={'big':(box(o9,BIG),box(t9,BIG)),'sm':(box(o9,SM),box(t9,SM))}
def swap_icons(face,name):
    g=cv2.cvtColor(face.astype(np.uint8),cv2.COLOR_RGB2GRAY); n=0
    for key,(tg,tr) in tpl.items():
        r=cv2.matchTemplate(g,cv2.cvtColor(tg.astype(np.uint8),cv2.COLOR_RGB2GRAY),cv2.TM_CCOEFF_NORMED)
        h,w=tg.shape[:2]
        while True:
            _,mx,_,(x,y)=cv2.minMaxLoc(r)
            if mx<0.75: break
            face[y:y+h,x:x+w]=tr; n+=1
            r[max(0,y-h//2):y+h//2,max(0,x-w//2):x+w//2]=-1
    return n
def save(face,name):
    Image.fromarray(np.clip(face,0,255).astype(np.uint8)).resize((340,340),Image.LANCZOS).save(OUT+name+'.webp',quality=88)
arts={}
arts[109]=t9
arts[101]=art('t1',fill_shiftmap('t1'),ours('t101b'))
arts[110]=art('t10',fill_mirror('t10'),ours('t110b'))

img,vm=res['t12']; off=img[...,:3].astype(np.float32); b=fill_booster()
valid=np.zeros((S,S),bool); valid[:, :438]=True
comb=np.where((vm>0)[...,None],off,b); known=(vm>0)|valid
bgr=cv2.cvtColor(comb.astype(np.uint8),cv2.COLOR_RGB2BGR); o=np.zeros_like(bgr)
cv2.xphoto.inpaint(bgr,known.astype(np.uint8),o,cv2.xphoto.INPAINT_SHIFTMAP)
fillc=cv2.cvtColor(o,cv2.COLOR_BGR2RGB).astype(np.float32)
fillc=np.where(valid[...,None],b,fillc)
arts[112]=art('t12',fillc,None)
log=[]
for tid in range(101,113):
    for s in 'ab':
        n=f't{tid}{s}'; f=ours(n)
        if tid in arts: f[R0:R1]=arts[tid][R0:R1]
        if n=='t109a': f=t9.copy()
        c=swap_icons(f,n); log.append((n,c)); save(f,n)
print(log)
# --- héros : icônes du haut au recto ---
h=res['h'][0]; hv=h[...,3]>128
for k in ['cunning','endurance','luck','strength','wisdom']:
    f=ours(f'ht_{k}_1'); reg=(slice(0,64),slice(0,170))
    patch=h[reg][...,:3].astype(np.float32); m=hv[reg]
    bg=np.median(f[5:60,170:220].reshape(-1,3),0)
    obg=np.median(h[5:60,170:220,:3].reshape(-1,3),0)
    icon=m&(np.abs(patch-obg).max(-1)>35)
    icon=cv2.dilate(icon.astype(np.uint8),np.ones((3,3)))>0
    oi=f[reg]; oi[:]=bg; oi[icon]=patch[icon]; f[reg]=oi
    save(f,f'ht_{k}_1')
