"""Cleans the grain out of the baked light maps (edge-keeping blur on the light's logarithm). usage: <python with numpy, pillow> art/denoise.py zone..."""
import sys,os,numpy as np
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for z in sys.argv[1:]:
    a=np.load(R+f'/art/tex/lm_{z}.npy').astype(np.float32)[::-1]
    a=np.maximum(a,0)
    for step,sg in((1,.55),(2,.30),(4,.16),(8,.10)):      # wider and wider, more and more careful: takes out grain and blotches alike
        g=np.log(a.mean(2)+.006); acc=a.copy(); W=np.ones(g.shape,np.float32)
        for dy in range(-2,3):
            for dx in range(-2,3):
                if dx or dy:
                    q=(dy*step,dx*step); w=np.exp(-((np.roll(g,q,(0,1))-g)/sg)**2/2-(dx*dx+dy*dy)/3.).astype(np.float32); s=np.roll(a,q,(0,1)); s*=w[...,None]; acc+=s; W+=w
        a=acc/W[...,None]
    sc=6. if z=='outside' else 2.; q=np.sqrt(np.clip(a/sc,0,1)); Image.fromarray((np.clip(q,0,1)*255+.5).astype(np.uint8)).save(R+f'/assets/light/lm_{z}.png'); print(z,'mean',a.mean(),'p99',np.percentile(a,99))
