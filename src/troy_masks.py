import numpy as np, cv2, sys
from PIL import Image
A='/home/claude/crossingheroes/a/'
def gold(rgb):
    r,g,b=[rgb[...,i].astype(int) for i in range(3)]
    m=(r>140)&(r-b>45)&(g>80); m[:50]=0; m[291:]=0; return m
for n in ['1','5','20']:
    rgb=np.asarray(Image.open(A+f't{n}b.webp').convert('RGB')); ref=np.asarray(Image.open(A+f'm{n}.png'))[...,3]>40
    g=gold(rgb); print(n, round((g&ref).sum()/(g|ref).sum(),3))
for n in ['101','109','110','112']:
    rgb=np.asarray(Image.open(f'out/t{n}b.webp').convert('RGB'))
    g=cv2.GaussianBlur(gold(rgb).astype(np.uint8)*255,(3,3),0)
    a=np.zeros((340,340,4),np.uint8); a[...,:3]=255; a[...,3]=g
    Image.fromarray(a).save(f'out/m{n}.png',optimize=True)
