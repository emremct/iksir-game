"""Draws the fine detail of cloth, hair and knitwear, one kind in each channel, and the pattern of Emre's cardigan.
R weave, G creases, B hair, A stitches.  usage: python art/detail.py"""
import os,numpy as np
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); N=512; rng=np.random.default_rng(3); y,x=np.mgrid[0:N,0:N]/N; T=2*np.pi
def noise(fx,fy,o=1,g=.5):
    """tiling noise from a filtered spectrum"""
    s=np.fft.fft2(rng.normal(size=(N,N))); kx=np.fft.fftfreq(N)*N; ky=kx[:,None]; w=np.exp(-((np.abs(kx)/fx)**2+(np.abs(ky)/fy)**2)); w[0,0]=0; a=np.fft.ifft2(s*w).real; return a/a.std()
n01=lambda a,k=2.4: np.clip(.5+a/(2*k),0,1)
weave=.5+.22*np.sin(T*x*64)*np.sin(T*y*64)+.10*noise(60,3)+.10*noise(3,60)
ridge=lambda a: 1-np.abs(a)/np.abs(a).max(); cre=.55*ridge(noise(5,3))**3+.45*ridge(noise(9,7))**4+.12*n01(noise(4,4))
hair=.5+.26*noise(70,2.0)+.16*noise(150,4)+.12*noise(18,1.5)
u=(x*32)%1-.5; v=(y*32+np.abs(u)*.9)%1; knit=np.clip(1-((np.abs(u)-.24)/.20)**2,0,1)*(.55+.45*np.sin(np.pi*v))*(.9+.1*n01(noise(40,40)))
im=np.stack([np.clip(q,0,1) for q in(weave,cre/cre.max(),hair,knit)],-1); Image.fromarray((im*255).astype(np.uint8)).save(R+'/assets/textures/detail.png')
# the band across the chest: rows of stitches, 24 wide, 20 high; 0 wool, 1 light grey, 2 blue-grey
P=["111111111111111111111111","000000000000000000000000","100010001000100010001000","010101010101010101010101","001000100010001000100010","000000000000000000000000","222222222222222222222222","000001000000000001000000","000011100000000011100000","001011101000001011101000","011101011100011101011100","111110111110111110111110","011101011100011101011100","001011101000001011101000","000011100000000011100000","000001000000000001000000","222222222222222222222222","000000000000000000000000","001000100010001000100010","010101010101010101010101"]
a=np.array([[int(c) for c in r] for r in P],np.uint8)*110; Image.fromarray(a).resize((24*8,20*8),0).save(R+'/assets/textures/fair.png'); print(im.shape,a.shape)
