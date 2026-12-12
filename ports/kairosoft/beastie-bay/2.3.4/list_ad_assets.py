import zipfile, re, io
p = r'C:\Users\wang\Downloads\1139387.apk'
z = zipfile.ZipFile(p)
out = io.open(r'D:\wendang\默认项目\dv2-port\mujin\assets_ad.txt', 'w', encoding='utf-8')
for n in z.namelist():
    if re.search(r'ad|banner|friend|promo|title|logo|site', n, re.I):
        out.write('%s %d\n' % (n, z.getinfo(n).file_size))
out.close()
