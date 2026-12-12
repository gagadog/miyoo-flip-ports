import os, sys, time, math, threading
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

URL = 'https://s-04.filesincloud.com/storage/22/803/arm64_v8a-armeabi_v7a/844708caa4edfe40c44e92081351e6ca/Beastie_Bay-2.3.7.apk?s=4Hpii7ju8rYsI-_JGduR4A&e=1796804874&lang=en&apk_id=3630&premium_speed=0'
OUT = r'C:\Users\wang\Downloads\Beastie_Bay-2.3.7c.apk'
TOTAL = 61374680
PARTS = 16
H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36',
     'Referer': 'https://apk.cafe/'}
SEG = math.ceil(TOTAL / PARTS)
lock = threading.Lock()
done_bytes = 0

def fetch(i):
    start = i * SEG
    end = min(TOTAL - 1, start + SEG - 1)
    path = OUT + '.part%02d' % i
    want = end - start + 1
    if os.path.exists(path) and os.path.getsize(path) == want:
        return i, want, 'cached'
    for attempt in range(20):
        try:
            got = 0
            if os.path.exists(path):
                got = os.path.getsize(path)
            if got >= want:
                return i, want, 'ok'
            h = dict(H)
            h['Range'] = 'bytes=%d-%d' % (start + got, end)
            r = requests.get(URL, headers=h, stream=True, timeout=(30, 120))
            if r.status_code not in (200, 206):
                raise RuntimeError('HTTP %d' % r.status_code)
            mode = 'ab' if got else 'wb'
            with open(path, mode) as f:
                for chunk in r.iter_content(262144):
                    if chunk:
                        f.write(chunk)
                        got += len(chunk)
                        if got >= want:
                            break
            r.close()
            if got >= want:
                return i, want, 'ok'
        except Exception as e:
            sys.stderr.write('part %d attempt %d: %s\n' % (i, attempt + 1, e))
            sys.stderr.flush()
            time.sleep(min(10, 1 + attempt))
    raise RuntimeError('part %d failed' % i)

def main():
    if os.path.exists(OUT):
        os.remove(OUT)
    print('total', TOTAL, 'parts', PARTS, 'seg', SEG, flush=True)
    for i in range(PARTS):
        p = OUT + '.part%02d' % i
        if os.path.exists(p):
            print('resume part %d from %d' % (i, os.path.getsize(p)), flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=PARTS) as ex:
        futs = {ex.submit(fetch, i): i for i in range(PARTS)}
        for k, fut in enumerate(as_completed(futs), 1):
            i, want, st = fut.result()
            results.append((i, want))
            print('part %d/%d done (%s) %d bytes' % (i + 1, PARTS, st, want), flush=True)
    results.sort()
    with open(OUT, 'wb') as w:
        for i, want in results:
            p = OUT + '.part%02d' % i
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
