import os, shutil, json, re, zipfile

base = r'D:\wendang\默认项目\worldbox-port'
src = os.path.join(base, 'device-stock', 'App', 'WorldBox')
dst = os.path.join(base, 'device-stock', 'App', '世界盒子')
os.makedirs(dst, exist_ok=True)

# copy the whole app dir (arm64, home, etc.)
if os.path.exists(dst):
    for name in os.listdir(dst):
        p = os.path.join(dst, name)
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)
for name in os.listdir(src):
    s = os.path.join(src, name)
    d = os.path.join(dst, name)
    if os.path.isdir(s):
        shutil.copytree(s, d)
    else:
        shutil.copyfile(s, d)

# launch.sh: Chinese app path + bring cpu2/3 online + restore them
launch = open(os.path.join(src, 'launch.sh'), encoding='utf-8').read()
launch = launch.replace('/mnt/SDCARD/App/WorldBox', '/mnt/SDCARD/App/世界盒子')

snap = '''CPU_ON0=$(cat /sys/devices/system/cpu/cpu0/online 2>/dev/null)
CPU_ON1=$(cat /sys/devices/system/cpu/cpu1/online 2>/dev/null)
CPU_ON2=$(cat /sys/devices/system/cpu/cpu2/online 2>/dev/null)
CPU_ON3=$(cat /sys/devices/system/cpu/cpu3/online 2>/dev/null)
CAP_STATE=/tmp/cpufreq_cap.state
CAP_OWN=0
[ -f "$CAP_STATE" ] || { printf 'WorldBox %s\\n' "$(date)" > "$CAP_STATE" 2>/dev/null && CAP_OWN=1; }
# the stock OS keeps cpu2/cpu3 offline; bring all four cores up
for c in 0 1 2 3; do
    [ -f /sys/devices/system/cpu/cpu$c/online ] && echo 1 > /sys/devices/system/cpu/cpu$c/online 2>/dev/null
done
'''
launch = launch.replace('CPU_GOV=$(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null)',
                        snap + '\nCPU_GOV=$(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null)')

restore_extra = '''[ "$CPU_ON2" = "0" ] && echo 0 > /sys/devices/system/cpu/cpu2/online 2>/dev/null
[ "$CPU_ON3" = "0" ] && echo 0 > /sys/devices/system/cpu/cpu3/online 2>/dev/null
[ "$CAP_OWN" = "1" ] && rm -f "$CAP_STATE" 2>/dev/null

'''
launch = launch.replace('echo "=== WorldBox exit rc=$RC $(date) ===" >> "$APP/run.log"',
                        restore_extra + 'echo "=== 世界盒子 exit rc=$RC $(date) ===" >> "$APP/run.log"')
launch = launch.replace('echo "=== WorldBox $(date) ===" >> "$APP/run.log"',
                        'echo "=== 世界盒子 $(date) ===" >> "$APP/run.log"')
open(os.path.join(dst, 'launch.sh'), 'w', encoding='utf-8', newline='\n').write(launch)

# config
cfg = {
    'package': 'com.mkarpenko.worldbox.port',
    'label': '世界盒子',
    'label.ch.lang': '世界盒子',
    'icon': 'icon.png',
    'iconsel': 'icon.png',
    'launch': 'launch.sh',
    'description': '世界盒子 (WorldBox) 0.51.4 personal port'
}
open(os.path.join(dst, 'config.json'), 'w', encoding='utf-8').write(json.dumps(cfg, ensure_ascii=False, indent=2) + '\n')

# port.json
pj = json.load(open(os.path.join(src, 'port.json'), encoding='utf-8'))
pj['name'] = '世界盒子.zip'
pj['items'] = ['世界盒子.sh', '世界盒子']
pj['attr']['title'] = '世界盒子'
pj['attr']['desc'] = '世界盒子 (WorldBox) 0.51.4, fullscreen 640x480, pointer controls.'
open(os.path.join(dst, 'port.json'), 'w', encoding='utf-8').write(json.dumps(pj, ensure_ascii=False, indent=2) + '\n')

# instructions: replace the English name in the title line
ins = open(os.path.join(src, 'instructions.txt'), encoding='utf-8').read()
ins = ins.replace('WorldBox', '世界盒子 (WorldBox)')
open(os.path.join(dst, 'instructions.txt'), 'w', encoding='utf-8', newline='\n').write(ins)
shutil.copyfile(os.path.join(dst, 'instructions.txt'), os.path.join(base, 'device-stock', '安装说明.txt'))

# PM wrapper + folder
pm = os.path.join(base, 'device-stock', 'Roms', 'PM')
os.makedirs(os.path.join(pm, '世界盒子'), exist_ok=True)
open(os.path.join(pm, '世界盒子.sh'), 'w', encoding='utf-8', newline='\n').write(
    '#!/bin/bash\n# PORTMASTER: 世界盒子.zip, 世界盒子.sh\nexec /mnt/SDCARD/App/世界盒子/launch.sh\n')
shutil.copyfile(os.path.join(dst, 'port.json'), os.path.join(pm, '世界盒子', 'port.json'))
shutil.copyfile(os.path.join(dst, 'cover.png'), os.path.join(pm, '世界盒子', 'cover.png'))

print('built', dst)
