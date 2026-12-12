from PIL import Image
import struct
p='/mnt/d/wendang/默认项目/openpal3/port/my355/app/icon_kodi_style.png'
im=Image.open(p); print(im.size, im.mode)
with open(p,'rb') as f:
    d=f.read(); i=8; out=[]
    while i<len(d):
        ln=struct.unpack('>I',d[i:i+4])[0]; typ=d[i+4:i+8]; out.append(typ.decode()); i+=12+ln
        if typ==b'IEND': break
    print(out)
