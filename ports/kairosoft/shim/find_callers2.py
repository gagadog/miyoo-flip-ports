import json, bisect, struct

LIB = r'D:\wendang\默认项目\dv2-port\device-stock\App\DungeonVillage2\arm64\lib\libil2cpp.so'
SCRIPT = r'C:\Users\wang\AppData\Local\Temp\il2cppdumper\script.json'
data = open(LIB, 'rb').read()
script = json.load(open(SCRIPT, encoding='utf-8'))
methods = sorted((m['Address'], m['Name']) for m in script['ScriptMethod'])
addrs = [a for a, _ in methods]

def method_at(va):
    i = bisect.bisect_right(addrs, va) - 1
    return methods[i] if i >= 0 else None

targets = {
    0x991CB0: 'Lib.ShowDialog(string)',
    0x991DCC: 'Lib.Log(object)',
    0xB60D58: 'Log.GetThrowableName',
}

words = struct.unpack_from('<%dI' % (len(data) // 4), data)
seen = set()
for i, w in enumerate(words):
    pc = i * 4
    op = w & 0xFC000000
    if op != 0x94000000 and op != 0x14000000:
        continue
    imm = w & 0x3FFFFFF
    if imm & (1 << 25):
        imm -= (1 << 26)
    tgt = pc + (imm << 2)
    if tgt in targets:
        m = method_at(pc)
        key = (tgt, m[0] if m else 0)
        if key not in seen:
            seen.add(key)
            print('%s %-28s <- 0x%08x  %s' % ('BL' if op == 0x94000000 else 'B ', targets[tgt], pc, m[1] if m else '?'))
