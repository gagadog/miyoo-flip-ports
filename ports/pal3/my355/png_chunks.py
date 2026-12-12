from PIL import Image
import struct, os

def chunks(path):
    out=[]
    with open(path,'rb') as f:
        sig=f.read(8)
        while True:
            h=f.read(8)
            if len(h)<8: break
            ln,typ=struct.unpack('>I4s',h)
            data=f.read(ln); f.read(4)
            out.append((typ.decode('latin1'),ln))
            if typ==b'IEND': break
    return out

for p in ['/mnt/c/Users/wang/AppData/Local/Temp/opencode/kodi-icon.png',
          '/mnt/d/wendang/默认项目/openpal3/port/my355/app/icon.png']:
    im=Image.open(p)
    print(os.path.basename(p), im.size, im.mode, chunks(p))
