"""Import settings for Godot: tiles as VRAM textures with mipmaps, light maps and pictures as small lossy files, looping music."""
import re,glob
def put(f,**k):
    s=open(f).read()
    for a,b in k.items(): s=re.sub(r'^'+re.escape(a.replace('__','/'))+r'=.*$',f"{a.replace('__','/')}={b}",s,flags=re.M)
    open(f,'w').write(s)
for f in glob.glob('assets/textures/*.import')+glob.glob('assets/terrain/*_alb_ht.png.import'):
    # never VRAM-compressed: Safari's graphics process crashes on, or garbles, compressed uploads
    big=not re.search(r'_n\.jpg|leaves|atlas|detail|fair',f); put(f,compress__mode=1,compress__lossy_quality=.85,mipmaps__generate='true',detect_3d__compress_to=0)
for f in glob.glob('assets/textures/real/*.import'): put(f,compress__mode=1,compress__lossy_quality=.9,mipmaps__generate='true',detect_3d__compress_to=0,process__fix_alpha_border='false')
for f in glob.glob('assets/light/*.import'): put(f,compress__mode=1 if 'lm_street' in f else 0,compress__lossy_quality=.92,mipmaps__generate='true' if 'pano' in f else 'false',detect_3d__compress_to=0)
for f in glob.glob('assets/ui/*.import'): put(f,compress__mode=1,compress__lossy_quality=.9,mipmaps__generate='true',detect_3d__compress_to=0)
for f in glob.glob('assets/audio/*.import'):
    if re.search(r'/(idle|work|tense|sneak|title|birds|murmur|band0|band1|band2|evening|static|sea|class|yard|street)\.',f): put(f,loop='true')
