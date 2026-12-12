import UnityPy, os, zipfile, json, shutil

src = r'C:\Users\wang\Downloads\gds_cn_leiting.apk'
data = r'C:\Users\wang\AppData\Local\Temp\gdscn_data'
work = r'D:\wendang\默认项目\dv2-port\gdscn'
app = os.path.join(work, 'app', 'App', '游戏发展国')
lib = os.path.join(app, 'arm64', 'lib')
os.makedirs(lib, exist_ok=True)
ttf = open(r'D:\wendang\默认项目\dv2-port\mujin237\app\App\Mujin237\arm64\lib\simhei.ttf', 'rb').read()

# fonts to replace (skip built-in Arial for now)
files = [
    '29e5ebdc402138e459e53ecd638bc581',  # default-en-switch
    '8e40c89189ee13049a1c8767fcae9a2a',  # default-hi (this build)
    '7f99c03b8449ee944b6a844b86827c7d',  # default-th
    'b802903316b6dbd43910d531f8df9c9d',  # default-ja
]
for h in files:
    p = os.path.join(data, h)
    if not os.path.exists(p):
        print('missing', h)
        continue
    env = UnityPy.load(p)
    n = 0
    for obj in env.objects:
        if obj.type.name != 'Font':
            continue
        d = obj.read()
        old = len(bytes(d.m_FontData)) if d.m_FontData else 0
        d.m_FontData = ttf
        d.save()
        n += 1
        print('font', getattr(d, 'm_Name', ''), old, '->', len(ttf), h[:8])
    if n:
        blob = env.file.save()
        open(p, 'wb').write(blob)
        print('saved', h[:8], len(blob))

out_apk = os.path.join(app, 'arm64', 'game.apk')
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
zout.close(); zin.close()
print('repacked', os.path.getsize(out_apk), kept, dropped)

zin = zipfile.ZipFile(src)
for n in ['lib/arm64-v8a/libil2cpp.so', 'lib/arm64-v8a/libunity.so', 'lib/arm64-v8a/libmain.so']:
    open(os.path.join(lib, os.path.basename(n)), 'wb').write(zin.read(n))
    print('lib', n)
zin.close()

pkg = {
    "package": "com.leiting.gamedev3",
    "apk": "game.apk",
    "version_code": 209,
    "version_name": "2.0.9",
    "min_sdk": 19,
    "target_sdk": 28,
    "source": "apk",
    "unity_version": "2018.4.13f1",
    "meta_data": {}
}
open(os.path.join(app, 'arm64', 'android_package.json'), 'w').write(json.dumps(pkg, indent=2) + '\n')
print('done')
