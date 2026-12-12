import zipfile, re, struct, io
p = r'C:\Users\wang\Downloads\1139387.apk'
z = zipfile.ZipFile(p)
d = z.read('AndroidManifest.xml')
# extract ASCII and UTF-16LE runs
out = []
for m in re.finditer(rb'(?:[\x20-\x7e]\x00){3,}', d):
    try: out.append(m.group(0).decode('utf-16le'))
    except: pass
for m in re.finditer(rb'[\x20-\x7e]{3,}', d):
    out.append(m.group(0).decode('ascii','ignore'))
vers = sorted(set(s for s in out if re.fullmatch(r'\d+(\.\d+){1,3}', s)))
print('versions', vers)
print('mujin strings', [s for s in out if 'mujin' in s.lower()][:10])
print('all short strings sample', [s for s in out if len(s) < 40][:80])
