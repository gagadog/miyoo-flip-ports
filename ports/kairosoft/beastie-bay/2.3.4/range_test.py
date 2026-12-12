import requests, sys
URL = 'https://s-04.filesincloud.com/storage/22/803/arm64_v8a-armeabi_v7a/844708caa4edfe40c44e92081351e6ca/Beastie_Bay-2.3.7.apk?s=4Hpii7ju8rYsI-_JGduR4A&e=1796804874&lang=en&apk_id=3630&premium_speed=0'
H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36',
     'Referer': 'https://apk.cafe/'}
r = requests.get(URL, headers={**H, 'Range': 'bytes=0-1023'}, stream=True, timeout=60)
print('status', r.status_code)
for k in ('Content-Range', 'Content-Length', 'Accept-Ranges', 'Content-Type'):
    print(k, r.headers.get(k))
chunk = next(r.iter_content(1024), b'')
print('got', len(chunk), chunk[:8].hex())
r.close()
