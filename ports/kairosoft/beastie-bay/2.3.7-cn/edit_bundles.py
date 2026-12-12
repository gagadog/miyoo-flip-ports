import UnityPy, os, zipfile, shutil

src = r'C:\Users\wang\Downloads\Beastie_Bay-2.3.7e.apk'
edit = r'D:\wendang\默认项目\dv2-port\mujin237\assets_edit'
out_apk = r'D:\wendang\默认项目\dv2-port\mujin237\app\App\Mujin237\arm64\game.apk'
ttf = open(r'C:\Windows\Fonts\simhei.ttf', 'rb').read()
print('ttf', len(ttf))

if os.path.exists(edit):
    shutil.rmtree(edit)
os.makedirs(edit)
z = zipfile.ZipFile(src)
for n in z.namelist():
    if not n.startswith('assets/') or n.endswith('/'):
        continue
    p = os.path.join(edit, n.replace('/', os.sep))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(z.read(n))
z.close()
print('extracted')

bundles = [
    '673b5b0a0daff95439d230d669a7ad41',
    'a85fdf804728f464c8929d7a46e03678',
    'b2f733c2c123c114d8211c871c61f225',
    'f60f6fa7bc82b0842bc686171c20a8df',
]
for h in bundles:
    p = os.path.join(edit, 'assets', 'bin', 'Data', h)
    if not os.path.exists(p):
        print('missing', h); continue
    env = UnityPy.load(p)
    n = 0
    for obj in env.objects:
        if obj.type.name == 'Font':
            d = obj.read()
            nm = getattr(d, 'm_Name', '')
            old = len(bytes(d.m_FontData)) if d.m_FontData else 0
            d.m_FontData = ttf
            d.save()
            n += 1
            print('bundle', h[:8], nm, old, '->', len(ttf))
    if n:
        data = env.file.save()
        open(p, 'wb').write(data)
        print('saved bundle', h[:8], len(data))

# LegacyRuntime in the built-in resources file
p = os.path.join(edit, 'assets', 'bin', 'Data', 'unity default resources')
if os.path.exists(p):
    env = UnityPy.load(p)
    for obj in env.objects:
        if obj.type.name == 'Font':
            d = obj.read()
            nm = getattr(d, 'm_Name', '')
            if nm == 'LegacyRuntime':
                old = len(bytes(d.m_FontData)) if d.m_FontData else 0
                d.m_FontData = ttf
                d.save()
                print('builtin font', nm, old, '->', len(ttf))
    data = env.file.save()
    open(p, 'wb').write(data)
    print('saved unity default resources', len(data))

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
        dropped += 1; continue
    if n.startswith('META-INF/') and n.rsplit('.', 1)[-1].upper() in ('SF', 'RSA', 'DSA', 'MF'):
        dropped += 1; continue
    if n.startswith('assets/'):
        ep = os.path.join(edit, n.replace('/', os.sep))
        data = open(ep, 'rb').read() if os.path.exists(ep) else zin.read(n)
    else:
        data = zin.read(n)
    zi = zipfile.ZipInfo(n, date_time=info.date_time)
    zi.compress_type = info.compress_type
    zi.external_attr = info.external_attr
    zi.internal_attr = info.internal_attr
    zi.create_system = info.create_system
    zout.writestr(zi, data)
    kept += 1
zout.close(); zin.close()
print('repacked', os.path.getsize(out_apk), 'kept', kept, 'dropped', dropped)
