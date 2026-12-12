import UnityPy, os, zipfile, time

src = r'D:\wendang\默认项目\dv2-port\cn\apk\game.apk'
data = r'D:\wendang\默认项目\dv2-port\cn\assets_data'
out_apk = r'D:\wendang\默认项目\dv2-port\cn\app\App\DungeonVillage2CN\arm64\game.apk'
ttf_path = r'D:\wendang\默认项目\dv2-port\mujin237\app\App\Mujin237\arm64\lib\simhei.ttf'
ttf = open(ttf_path, 'rb').read()
print('ttf', len(ttf))

files = [
    '184133f9092f952419b8c57b6d83ddd6',
    '29e5ebdc402138e459e53ecd638bc581',
    '7f99c03b8449ee944b6a844b86827c7d',
    'b802903316b6dbd43910d531f8df9c9d',
    'unity default resources',
]
for h in files:
    p = os.path.join(data, h)
    if not os.path.exists(p):
        print('missing', h)
        continue
    env = UnityPy.load(p)
    changed = 0
    for obj in env.objects:
        if obj.type.name != 'Font':
            continue
        d = obj.read()
        nm = getattr(d, 'm_Name', '')
        old = len(bytes(d.m_FontData)) if d.m_FontData else 0
        d.m_FontData = ttf
        d.save()
        changed += 1
        print('font', h[:12], nm, old, '->', len(ttf))
    if changed:
        blob = env.file.save()
        open(p, 'wb').write(blob)
        print('saved', h[:12], len(blob))

if os.path.exists(out_apk):
    os.remove(out_apk)
zin = zipfile.ZipFile(src, 'r')
zout = zipfile.ZipFile(out_apk, 'w', allowZip64=True)
kept = dropped = 0
for info in zin.infolist():
    n = info.filename
    if n.endswith('/'):
        continue
    if n.startswith('lib/') or n.endswith('.dex'):
        dropped += 1
        continue
    if n.startswith('META-INF/') and n.rsplit('.', 1)[-1].upper() in ('SF', 'RSA', 'DSA', 'MF'):
        dropped += 1
        continue
    if n.startswith('assets/bin/Data/'):
        rel = n[len('assets/bin/Data/'):]
        ep = os.path.join(data, rel.replace('/', os.sep))
        blob = open(ep, 'rb').read() if os.path.exists(ep) else zin.read(n)
    else:
        blob = zin.read(n)
    zi = zipfile.ZipInfo(n, date_time=info.date_time)
    zi.compress_type = info.compress_type
    zi.external_attr = info.external_attr
    zi.internal_attr = info.internal_attr
    zi.create_system = info.create_system
    zout.writestr(zi, blob)
    kept += 1
zout.close()
zin.close()
print('repacked', os.path.getsize(out_apk), 'kept', kept, 'dropped', dropped)
