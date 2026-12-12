import zipfile, os, re, io
p = r'C:\Users\wang\Downloads\Beastie_Bay-2.3.7e.apk'
z = zipfile.ZipFile(p)
out = io.open(r'D:\wendang\默认项目\dv2-port\mujin237\asset_scan.txt', 'w', encoding='utf-8')
needles = [b'script.google.com', b'deployId', b'BeastieBay', b'Beastie_Bay', b'langpack', b'language_pack', b'zh-CN', b'zh-TW']
for n in z.namelist():
    if not n.startswith('assets/'):
        continue
    info = z.getinfo(n)
    if info.file_size > 3_000_000:
        continue
    b = z.read(n)
    hits = [x.decode() for x in needles if x in b]
    if hits:
        out.write('%s %d %s\n' % (n, len(b), hits))
        # print short context for each needle
        for x in needles:
            i = b.find(x)
            if i >= 0:
                s = b[max(0,i-80):i+160]
                out.write('  %s: %r\n' % (x.decode(), s))
out.close()
print('done')
