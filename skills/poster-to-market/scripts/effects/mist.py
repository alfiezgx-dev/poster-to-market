import ctypes as ct, numpy as np, scipy.ndimage as ndi, multiprocessing as mp
from PIL import Image
import sys,os
os.makedirs('frames',exist_ok=True)
lib=ct.CDLL('./mist.so')
lib.mist.argtypes=[ct.c_void_p,ct.c_float]
H,W=620,420
y,x=np.mgrid[:H,:W]
f=np.minimum.reduce([x,W-1-x,y,np.full_like(x,44)]).astype('f')/44
f=f*f*(3-2*f)
r=np.clip((619-y).astype("f")/24,0,1)
f*=r*r*(3-2*r)
def render(i):
 d=np.zeros((H,W),'f')
 lib.mist(d.ctypes.data,i/24.+1.3)
 a=ndi.gaussian_filter(d,1.7)
 b=ndi.gaussian_filter(d,5)
 c=ndi.gaussian_filter(d,13)
 m=(1.-np.exp(-(.235*a+.43*b+.335*c)*.235))*f
 im=Image.fromarray(np.uint8(255*m+.5))
 im.save('frames/%04d.png'%i, compress_level=2)
if __name__=='__main__':
 with mp.Pool(5) as pool: pool.map(render,list(map(int,sys.argv[1:])) or range(240))
