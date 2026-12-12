import os, sys, time, math
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

URL = 'https://s-04.filesincloud.com/storage/22/803/arm64_v8a-armeabi_v7a/844708caa4edfe40c44e92081351e6ca/Beastie_Bay-2.3.7.apk?s=4Hpii7ju8rYsI-_JGduR4A&e=1796804874&lang=en&apk_id=3630&premium_speed=0'
OUT = r'C:\Users\wang\Downloads\Beastie_Bay-2.3.7e.apk'
TOTAL = 61374680
PARTS = 12
PROXIES = {'http': 'http://192.168.1.98:20171', 'https': 'http://192.168.1.98:20171'}
H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36',
     'Referer': 'https://apk.cafe/'}
SEG = math.ceil(TOTAL / PARTS)

def fetch(i):
    start = i * SEG
    end = min(TOTAL - 1, start + SEG - 1)
    path = OUT + '.part%02d' % i
    want = end - start + 1
    for attempt in range(15):
        try:
            if os.path.exists(path):
                os.remove(path)
            h = dict(H)
            h['Range'] = 'bytes=%d-%d' % (start, end)
            r = requests.get(URL, headers=h, proxies=PROXIES, stream=True, timeout=(30, 120))
            if r.status_code != 206:
                raise RuntimeError('HTTP %d (want 206)' % r.status_code)
            cr = r.headers.get('Content-Range', '')
            if not cr.startswith('bytes %d-' % start):
                raise RuntimeError('Content-Range %r (want start %d)' % (cr, start))
            got = 0
            with open(path, 'wb') as f:
                for chunk in r.iter_content(262144):
                    if chunk:
                        if got + len(chunk) > want:
                            chunk = chunk[:want - got]
                        f.write(chunk)
                        got += len(chunk)
                        if got >= want:
                            break
            r.close()
            if got == want:
                return i, want, 'ok'
            raise RuntimeError('short %d/%d' % (got, want))
        except Exception as e:
            sys.stderr.write('part %d attempt %d: %s\n' % (i, attempt + 1, e))
            sys.stderr.flush()
            time.sleep(min(8, 1 + attempt))
    raise RuntimeError('part %d failed' % i)

def main():
    print('proxy', PROXIES['https'], 'total', TOTAL, 'parts', PARTS, 'seg', SEG, flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=PARTS) as ex:
        futs = {ex.submit(fetch, i): i for i in range(PARTS)}
        for fut in as_completed(futs):
            i, want, st = fut.result()
            results.append((i, want))
            print('part %d/%d done %s %d' % (i + 1, PARTS, st, want), flush=True)
    results.sort()
    with open(OUT, 'wb') as w:
        for i, want in results:
            p = OUT + '.part%02d' % i
            sz = os.path.getsize(p)
            assert sz == want, (p, sz, want)
            with open(p, 'rb') as f:
                while True:
                    b = f.read(1 << 20)
                    if not b: break
                    w.write(b)
    size = os.path.getsize(OUT)
    print('final', size, 'expected', TOTAL, 'ok', size == TOTAL, flush=True)
    if size == TOTAL:
        for i, _ in results:
            try: os.remove(OUT + '.part%02d' % i)
            except: pass

if __name__ == '__main__':
    main()
