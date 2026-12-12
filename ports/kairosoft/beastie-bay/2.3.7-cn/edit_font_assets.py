import UnityPy, os, zipfile, shutil, io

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
print('extracted assets')

env = UnityPy.load(os.path.join(edit, 'bin', 'Data'))
changed = []
for obj in env.objects:
    if obj.type.name != 'Font':
        continue
    try:
        d = obj.read()
        nm = getattr(d, 'm_Name', '')
        if nm in ('default-ja', 'default-en-switch', 'LegacyRuntime', 'default-zh', 'default-cn'):
            old = len(bytes(d.m_FontData)) if d.m_FontData else 0
            d.m_FontData = ttf
            d.save()
            changed.append((nm, old, len(ttf)))
    except Exception as e:
        print('font err', repr(e))
print('changed', changed)
env.save()
print('saved assets')

# repack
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
zout.close()
zin.close()
print('repacked', out_apk, os.path.getsize(out_apk), 'kept', kept, 'dropped', dropped)
