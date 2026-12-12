import json, bisect, struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

LIB = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
SCRIPT = r'C:\Users\wang\AppData\Local\Temp\il2cppdumper\script.json'

data = open(LIB, 'rb').read()
script = json.load(open(SCRIPT, encoding='utf-8'))
methods = sorted((m['Address'], m['Name']) for m in script['ScriptMethod'])
addrs = [a for a, _ in methods]

def method_at(va):
    i = bisect.bisect_right(addrs, va) - 1
    return methods[i] if i >= 0 else None

targets = {}
for s in script['ScriptString']:
    if s['Value'] in ('GL_EXTENSIONS', 'showDialog', 'Error', 'android.opengl.GLES20',
                      'glGetString', 'android.util.DisplayMetrics', 'getRealSize'):
        targets[s['Address']] = s['Value']
        print('literal %-28s obj=0x%x' % (s['Value'], s['Address']))
        off = s['Address']
        if off + 0x20 < len(data):
            ln = struct.unpack_from('<i', data, off)[0]
            print('   prefix length field =', ln)
            try:
                print('   chars =', data[off+4:off+4+min(ln*2+2,60)].decode('utf-16le', 'replace'))
            except Exception as e:
                print('   err', e)

words = struct.unpack_from('<%dI' % (len(data) // 4), data)
adrp = {}
hits = []
for i, w in enumerate(words):
    pc = i * 4
    if (w & 0x9F000000) == 0x90000000:
        rd = w & 0x1F
        immlo = (w >> 29) & 3
        immhi = (w >> 5) & 0x7FFFF
        imm = (immhi << 2) | immlo
        if imm & (1 << 20):
            imm -= (1 << 21)
        adrp[rd] = (pc, (pc & ~0xFFF) + (imm << 12))
        continue
    # ADD imm64
    if (w & 0xFF800000) == 0x91000000:
        rd = w & 0x1F; rn = (w >> 5) & 0x1F
        imm12 = (w >> 10) & 0xFFF; sh = (w >> 22) & 1
        if sh: imm12 <<= 12
        if rn in adrp:
            apc, page = adrp[rn]
            if pc - apc <= 256 and rd == rn:
                va = page + imm12
                if va in targets:
                    hits.append((va, pc))
    # LDR (immediate, 64-bit unsigned offset) Xt,[Xn,#imm]  opc=01 111001 -> 0xF9400000
    if (w & 0xFFC00000) == 0xF9400000:
        rt = w & 0x1F; rn = (w >> 5) & 0x1F
        imm12 = (w >> 10) & 0xFFF
        if rn in adrp:
            apc, page = adrp[rn]
            if pc - apc <= 256:
                va = page + imm12 * 8
                if va in targets:
                    hits.append((va, pc))

for va, pc in hits:
    m = method_at(pc)
    print('ref %-28s at 0x%x in %s (0x%x)' % (targets[va], pc, m[1] if m else '?', m[0] if m else 0))
