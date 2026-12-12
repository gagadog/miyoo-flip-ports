import zipfile, os, re, io
p = r'C:\Users\wang\Downloads\1139387.apk'
out = io.open(r'D:\wendang\默认项目\dv2-port\cn\mujin_report.txt', 'w', encoding='utf-8')
def w(*a):
    out.write(' '.join(str(x) for x in a) + '\n')
z = zipfile.ZipFile(p)
names = z.namelist()
md = z.read('assets/bin/Data/Managed/Metadata/global-metadata.dat')
w('metadata size', len(md))
for term in ['开始游戏','設定','设置','语言','語言','冒险','冒險','岛屿','島嶼','开拓','開拓','简体','簡體','繁体','繁體','中文','日本語','English','ゲーム','スタート']:
    b = term.encode('utf-8')
    w(term, md.count(b))
texts = []
for m in re.finditer(rb'(?:[\x20-\x7e\xe0-\xef\x80-\xbf\xc2-\xdf\n\r\t]){4,}', md):
    try:
        t = m.group(0).decode('utf-8')
        if any('\u4e00' <= c <= '\u9fff' for c in t):
            texts.append(t)
    except: pass
w('cjk strings', len(texts))
for t in texts[:60]:
    w(repr(t[:160]))
w('--- assets top-level ---')
tops = sorted(set('/'.join(n.split('/')[:3]) for n in names if n.startswith('assets/')))
for t in tops[:40]: w(t)
w('--- manifest version ---')
m2 = z.read('AndroidManifest.xml').decode('utf-16le', 'ignore')
for m in re.finditer(r'[ -~]{5,}', m2):
    t = m.group(0)
    if 'ersion' in t or 'mujin' in t:
        w(t)
w('--- language-ish asset files ---')
for n in names:
    if re.search(r'lang|locale|language|\.csv$|ja\.|zh\.', n, re.I):
        w(n)
out.close()
