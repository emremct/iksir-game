"""The houses around the yard, cut out of a panorama (urban_courtyard_02, Poly Haven, CC0): the sky becomes see-through.
usage: python (with numpy) art/backdrop.py <yard.jpg 8192x4096>"""
import sys,os,subprocess,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W,H=4096,880
b=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vf','crop=8192:1760:0:492,scale=4096:880:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
a=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)/255
x0,x1,y0,y1=[int(v) for v in(190/1800*W,262/1800*W,(312/900-.12)/.43*0+(312/900*4096-492)/2,(388/900*4096-492)/2)]  # a shop sign goes
for y in range(y0,y1): t=np.linspace(0,1,x1-x0)[:,None]; a[y,x0:x1]=a[y,x0-3]*(1-t)+a[y,x1+3]*t+np.random.default_rng(y).normal(0,.012,(x1-x0,1))
l=a.mean(2); sat=a.max(2)-a.min(2); cand=(l>.47)&(sat<.11)&(np.arange(H)[:,None]<770); m=np.zeros((H,W),bool); m[0]=True
for _ in range(1400): # the sky is what can be reached from the top
    n=m.copy(); n[1:]|=m[:-1]; n[:-1]|=m[1:]; n|=np.roll(m,1,1)|np.roll(m,-1,1); n&=cand; n[0]=True
    if (n==m).all(): break
    m=n
X=np.arange(W)[None]/W*1800; m|=(cand&(X>765)&(X<1235)) # gaps between the leaves
al=1-m.astype(np.float32); al=(al*2+np.roll(al,1,1)+np.roll(al,-1,1)+np.vstack([al[:1],al[:-1]])+np.vstack([al[1:],al[-1:]]))/6; al=np.clip((al-.35)/.6,0,1)
# colours of the houses run under the edge, so that no bright rim is left
c=a.copy(); w=(al>.95).astype(np.float32)[...,None]; s=c*w; k=w.copy()
for _ in range(6): s=(s+np.roll(s,1,1)+np.roll(s,-1,1)+np.roll(s,1,0)+np.roll(s,-1,0))/5; k=(k+np.roll(k,1,1)+np.roll(k,-1,1)+np.roll(k,1,0)+np.roll(k,-1,0))/5
c=np.where(w>0,c,np.where(k>1e-3,s/np.maximum(k,1e-3),.4)); o=(np.clip(np.concatenate([c,al[...,None]],2),0,1)*255+.5).astype(np.uint8)
subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-i','-',R+'/assets/textures/real/houses.png'],input=o.tobytes(),check=True); print('sky',m.mean())
