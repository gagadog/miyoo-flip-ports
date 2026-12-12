import os, shutil, zipfile, json, hashlib

src = r'C:\Users\wang\Downloads\game-dev-story-2.7.2-modgame-dev (1).apk'
data = r'C:\Users\wang\AppData\Local\Temp\gds272_data'
base = r'D:\wendang\默认项目\dv2-port'
old_data = r'C:\Users\wang\AppData\Local\Temp\gds_data'  # 2.6.9 patched fonts
old_app = os.path.join(base, 'gds', 'app', 'App', '游戏发展国')
work = os.path.join(base, 'gds272')
app = os.path.join(work, 'app', 'App', '游戏发展国')
lib = os.path.join(app, 'arm64', 'lib')
os.makedirs(lib, exist_ok=True)

# replace the identical font files with the patched ones from the 2.6.9 build
for h in ['29e5ebdc402138e459e53ecd638bc581',
          '4d74fef8b3f22f14b8a185dd84adbd57',
          '7f99c03b8449ee944b6a844b86827c7d',
          'b29e56fc3dad0c44ea472cf4919eaa0a']:
    shutil.copyfile(os.path.join(old_data, h), os.path.join(data, h))
    print('font replaced', h[:8])
# built-in resources: same originals, use the working patched one
shutil.copyfile(os.path.join(base, 'mujin237', 'assets_edit', 'assets', 'bin', 'Data', 'unity default resources'),
                os.path.join(data, 'unity default resources'))
print('builtin resources replaced')

# repack
out_apk = os.path.join(app, 'arm64', 'game.apk')
if os.path.exists(out_apk):
    os.remove(out_apk)
zin = zipfile.ZipFile(src)
zout = zipfile.ZipFile(out_apk, 'w', allowZip64=True)
k = d = 0
for info in zin.infolist():
    n = info.filename
    if n.endswith('/'):
        continue
    if n.startswith('lib/') or n.endswith('.dex'):
        d += 1
        continue
    if n.startswith('META-INF/') and n.rsplit('.', 1)[-1].upper() in ('SF', 'RSA', 'DSA', 'MF'):
        d += 1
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
    k += 1
zout.close()
zin.close()
print('repacked', os.path.getsize(out_apk), k, d)

# native libs
zin = zipfile.ZipFile(src)
open(os.path.join(lib, 'libil2cpp.so'), 'wb').write(zin.read('lib/arm64-v8a/libil2cpp.so'))
open(os.path.join(lib, 'libunity.so'), 'wb').write(zin.read('lib/arm64-v8a/libunity.so'))
zin.close()
print('libs extracted')

# patched libmain: both 2.6.9 and 2.7.2 have the same original, reuse the patched one
shutil.copyfile(os.path.join(base, 'gds', 'app', 'App', '游戏发展国', 'arm64', 'lib', 'libmain.so'),
                os.path.join(lib, 'libmain.so'))

# host, shim, font, watch, icon
shutil.copyfile(os.path.join(base, 'shim', 'ua_host_sdk'), os.path.join(app, 'arm64', 'ua_host64'))
shutil.copyfile(os.path.join(base, 'shim', 'libkairo.so'), os.path.join(lib, 'libkairo.so'))
shutil.copyfile(os.path.join(base, 'shim', 'libsigshim.so'), os.path.join(lib, 'libsigshim.so'))
shutil.copyfile(os.path.join(base, 'mujin237', 'app', 'App', 'Mujin237', 'arm64', 'lib', 'simhei.ttf'), os.path.join(lib, 'simhei.ttf'))
shutil.copyfile(os.path.join(base, 'mujin237', 'app', 'App', 'Mujin237', 'exitwatch.py'), os.path.join(app, 'exitwatch.py'))
shutil.copyfile(r'C:\Users\wang\Downloads\icons\gds_128.png', os.path.join(app, 'icon.png'))

# launch: copy from the 2.6.9 build, change the version comment
s = open(os.path.join(old_app, 'launch.sh'), encoding='utf-8').read()
s = s.replace('2.6.9', '2.7.2')
open(os.path.join(app, 'launch.sh'), 'w', encoding='utf-8', newline='\n').write(s)
shutil.copyfile(os.path.join(old_app, 'config.json'), os.path.join(app, 'config.json'))
shutil.copyfile(os.path.join(old_app, 'port.json'), os.path.join(app, 'port.json'))
ins = open(os.path.join(old_app, 'instructions.txt'), encoding='utf-8').read().replace('2.6.9', '2.7.2')
open(os.path.join(app, 'instructions.txt'), 'w', encoding='utf-8', newline='\n').write(ins)

pkg = {
    "package": "net.kairosoft.android.gamedev3en",
    "apk": "game.apk",
    "version_code": 272,
    "version_name": "2.7.2",
    "min_sdk": 26,
    "target_sdk": 34,
    "source": "apk",
    "unity_version": "2022.3.62f2",
    "meta_data": {}
}
open(os.path.join(app, 'arm64', 'android_package.json'), 'w').write(json.dumps(pkg, indent=2) + '\n')
print('built', app)
