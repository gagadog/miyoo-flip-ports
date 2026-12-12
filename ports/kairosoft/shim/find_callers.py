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
    0xB60D58: 'Log.GetThrowableName',
    0xB607EC: 'Log.GetThrowableLog',
    0xB60968: 'Log.Error(string,Exception)',
    0xB60B48: 'Log.Error(Exception)',
    0xB605CC: 'Log.DebugLog',
}

words = struct.unpack_from('<%dI' % (len(data) // 4), data)
seen = set()
for i, w in enumerate(words):
    if (w & 0xFC000000) == 0x94000000:
        pc = i * 4
        imm = w & 0x3FFFFFF
        if imm & (1 << 25):
            imm -= (1 << 26)
        tgt = pc + (imm << 2)
        if tgt in targets:
            m = method_at(pc)
            key = (tgt, m[0] if m else 0)
            if key not in seen:
                seen.add(key)
                print('%-28s <- 0x%08x  %s' % (targets[tgt], pc, m[1] if m else '?'))
