import json, bisect, struct, sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

LIB = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
SCRIPT = r'C:\Users\wang\AppData\Local\Temp\il2cppdumper\script.json'

data = open(LIB, 'rb').read()
script = json.load(open(SCRIPT, encoding='utf-8'))
methods = sorted((m['Address'], m['Name']) for m in script['ScriptMethod'])
addrs = [a for a, _ in methods]

def method_at(va):
    i = bisect.bisect_right(addrs, va) - 1
    if i < 0:
        return None
    return methods[i]

md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)

# Decode only 4-byte words, track ADRP target per register and match ADD.
targets = {
    0x14C9DA0: 'android.opengl.GLES20',
    0x14C9DA8: 'glGetString',
    0x14C9DB0: 'GL_EXTENSIONS',
    0x14CB568: 'Error',
    0x14CA100: 'showDialog',
    0x14CB310: 'android.util.DisplayMetrics',
    0x14CB370: 'getRealSize',
    0x14C9DF0: 'toString?',
}

# Capstone whole-text disasm is too slow; decode candidate words manually.
words = struct.unpack_from('<%dI' % (len(data) // 4), data)
adrp = {}  # reg -> (pc, page)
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
        page = (pc & ~0xFFF) + (imm << 12)
        adrp[rd] = (pc, page)
        continue
    if (w & 0xFF800000) == 0x91000000:
        rd = w & 0x1F
        rn = (w >> 5) & 0x1F
        imm12 = (w >> 10) & 0xFFF
        sh = (w >> 22) & 1
        if sh:
            imm12 <<= 12
        if rn in adrp:
            apc, page = adrp[rn]
            if pc - apc <= 64 and rd == rn:
                va = page + imm12
                if va in targets:
                    hits.append((va, pc, method_at(pc), method_at(pc + 4)))

for va, pc, m, m2 in hits:
    print('0x%x -> %-28s at 0x%x  in %s' % (va, targets[va], pc, m))
