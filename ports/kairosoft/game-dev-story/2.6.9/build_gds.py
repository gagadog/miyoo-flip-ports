import UnityPy, os, zipfile, json, shutil

src = r'C:\Users\wang\Downloads\gamedev3en-2.6.9.apk'
data = r'C:\Users\wang\AppData\Local\Temp\gds_data'
work = r'D:\wendang\默认项目\dv2-port\gds'
app = os.path.join(work, 'app', 'App', '游戏发展国')
lib = os.path.join(app, 'arm64', 'lib')
ttf = open(r'D:\wendang\默认项目\dv2-port\mujin237\app\App\Mujin237\arm64\lib\simhei.ttf', 'rb').read()
os.makedirs(lib, exist_ok=True)

# 1. fonts
files = [
    '29e5ebdc402138e459e53ecd638bc581',
    '4d74fef8b3f22f14b8a185dd84adbd57',
    '7f99c03b8449ee944b6a844b86827c7d',
    'b29e56fc3dad0c44ea472cf4919eaa0a',
    'unity default resources',
]
for h in files:
    p = os.path.join(data, h)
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
        print('font', getattr(d, 'm_Name', ''), old, '->', len(ttf), 'in', h[:8])
    if n:
        open(p, 'wb').write(env.file.save())
        print('saved', h[:8])

# 2. repack apk without native libs / dex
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
zout.close()
zin.close()
print('repacked', os.path.getsize(out_apk), 'kept', kept, 'dropped', dropped)

# 3. native libs
zin = zipfile.ZipFile(src)
for n in ['lib/arm64-v8a/libil2cpp.so', 'lib/arm64-v8a/libunity.so', 'lib/arm64-v8a/libmain.so']:
    b = zin.read(n)
    dst = os.path.join(lib, os.path.basename(n))
    open(dst, 'wb').write(b)
    print('lib', os.path.basename(n), len(b))
zin.close()

# 4. android_package.json
pkg = {
    "package": "net.kairosoft.android.gamedev3en",
    "apk": "game.apk",
    "version_code": 269,
    "version_name": "2.6.9",
    "min_sdk": 24,
    "target_sdk": 34,
    "source": "apk",
    "unity_version": "2022.3.62f2",
    "meta_data": {}
}
open(os.path.join(app, 'arm64', 'android_package.json'), 'w').write(json.dumps(pkg, indent=2) + '\n')
print('done')
