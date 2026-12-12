import UnityPy, os, io
p = r'E:\备份\arialuni'
env = UnityPy.load(p)
out = io.open(r'D:\wendang\默认项目\dv2-port\mujin237\arialuni_inspect.txt', 'w', encoding='utf-8')
for obj in env.objects:
    out.write('%s path_id=%s\n' % (obj.type.name, obj.path_id))
    try:
        d = obj.read()
        nm = getattr(d, 'm_Name', '') or getattr(d, 'name', '')
        out.write('  name=%r\n' % (nm,))
        if obj.type.name in ('Font', 'TextAsset'):
            for attr in ('m_FontData','m_Script','m_Text'):
                v = getattr(d, attr, None)
                if v is not None:
                    try:
                        b = bytes(v)
                    except Exception:
                        b = None
                    if b is not None:
                        out.write('  %s len=%d head=%s\n' % (attr, len(b), b[:8].hex()))
                        if obj.type.name == 'Font':
                            fn = r'D:\wendang\默认项目\dv2-port\mujin237\arialuni.ttf'
                            open(fn, 'wb').write(b)
                            out.write('  saved %s\n' % fn)
    except Exception as e:
        out.write('  err %r\n' % (e,))
out.close()
print('done')
