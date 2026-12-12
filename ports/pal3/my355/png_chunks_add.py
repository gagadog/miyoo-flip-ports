import struct, zlib, shutil

def add_chunks(src, dst):
    with open(src,'rb') as f:
        data=f.read()
    sig=data[:8]
    rest=data[8:]
    # parse chunks
    chunks=[]
    i=0
    while i < len(rest):
        ln=struct.unpack('>I',rest[i:i+4])[0]
        typ=rest[i+4:i+8]
        body=rest[i+8:i+8+ln]
        crc=rest[i+8+ln:i+12+ln]
        chunks.append((typ,body))
        i += 12+ln
        if typ==b'IEND': break
    out=[sig]
    for typ,body in chunks:
        out.append(struct.pack('>I',len(body))+typ+body+struct.pack('>I',zlib.crc32(typ+body)&0xffffffff))
        if typ==b'IHDR':
            for t,b in [(b'sRGB',b'\x00'),(b'gAMA',struct.pack('>I',45455)),(b'pHYs',struct.pack('>IIB',2835,2835,1))]:
                out.append(struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff))
    with open(dst,'wb') as f:
        f.write(b''.join(out))

if __name__=='__main__':
    add_chunks('/mnt/d/wendang/默认项目/openpal3/port/my355/app/icon.png',
               '/mnt/d/wendang/默认项目/openpal3/port/my355/app/icon_kodi_style.png')
    print('ok')
