import zipfile, os, shutil
src = r'D:\wendang\默认项目\dv2-port\mujin237\apk\game.apk'
dst = r'D:\wendang\默认项目\dv2-port\mujin237\app\App\Mujin237\arm64\game.apk'
os.makedirs(os.path.dirname(dst), exist_ok=True)
if os.path.exists(dst): os.remove(dst)
zin = zipfile.ZipFile(src, 'r')
zout = zipfile.ZipFile(dst, 'w', allowZip64=True)
kept = dropped = 0
for info in zin.infolist():
    n = info.filename
    if n.endswith('/'): continue
    if n.startswith('lib/') or n.endswith('.dex'):
        dropped += 1; continue
    if n.startswith('META-INF/') and n.rsplit('.',1)[-1].upper() in ('SF','RSA','DSA','MF'):
        dropped += 1; continue
    zi = zipfile.ZipInfo(n, date_time=info.date_time)
    zi.compress_type = info.compress_type
    zi.external_attr = info.external_attr
    zi.internal_attr = info.internal_attr
    zi.create_system = info.create_system
    zout.writestr(zi, zin.read(n))
    kept += 1
zout.close(); zin.close()
print('kept', kept, 'dropped', dropped, 'size', os.path.getsize(dst))
