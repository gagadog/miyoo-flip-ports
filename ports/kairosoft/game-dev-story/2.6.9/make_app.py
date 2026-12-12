import os, shutil, json

base = r'D:\wendang\默认项目\dv2-port'
gds = os.path.join(base, 'gds')
app = os.path.join(gds, 'app', 'App', '游戏发展国')
lib = os.path.join(app, 'arm64', 'lib')
os.makedirs(os.path.join(app, 'home'), exist_ok=True)

shutil.copyfile(os.path.join(base, 'shim', 'ua_host_sdk'), os.path.join(app, 'arm64', 'ua_host64'))
for f in ('libkairo.so', 'libsigshim.so'):
    shutil.copyfile(os.path.join(base, 'shim', f), os.path.join(lib, f))
shutil.copyfile(os.path.join(base, 'mujin237', 'app', 'App', 'Mujin237', 'arm64', 'lib', 'simhei.ttf'),
                os.path.join(lib, 'simhei.ttf'))
shutil.copyfile(os.path.join(base, 'mujin237', 'app', 'App', 'Mujin237', 'exitwatch.py'),
                os.path.join(app, 'exitwatch.py'))
shutil.copyfile(os.path.join(base, 'mujin237', 'app', 'App', 'Mujin237', 'icon.png'),
                os.path.join(app, 'icon.png'))

launch = r'''#!/bin/sh
# 游戏发展国 (Game Dev Story) 2.6.9 (Unity 2022.3.62f2, IL2CPP arm64)
# Miyoo Flip stock OS personal port.
APP=/mnt/SDCARD/App/游戏发展国
BASE=$APP/arm64
cd "$APP" || exit 1

export HOME="$APP/home"
export SDL_VIDEODRIVER=kmsdrm
export SDL_AUDIODRIVER=alsa
export LD_LIBRARY_PATH="$BASE/lib:/mnt/SDCARD/pyui/lib:/usr/lib:/usr/lib32${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export SDL_GAMECONTROLLERCONFIG_FILE="${SDL_GAMECONTROLLERCONFIG_FILE:-/mnt/SDCARD/App/PortMaster/gamecontrollerdb.txt}"

export UA_SCRIPTING=il2cpp
export UA_PAD_NAME="Xbox Wireless Controller"
export UA_DATA_DIR=/mnt/sdcard/Android/data/net.kairosoft.android.gamedev3en/files

export UA_POINTER=touch
export UA_POINTER_MOVE=lstick
export UA_POINTER_SPEED=2
export UA_POINTER_BUTTONS="x:left"
export UA_KEYMAP="up:up,down:down,left:left,right:right,a:enter,b:back,guide:back"

EXITWATCH=$APP/exitwatch.py
WATCHPID=""
if [ -f "$EXITWATCH" ]; then
    ( sleep 4; exec python3 "$EXITWATCH" >>"$APP/exitwatch.log" 2>&1 ) &
    WATCHPID=$!
fi

mkdir -p "$HOME"
chmod +x "$BASE/ua_host64"
: > "$APP/run.log"
echo "=== 游戏发展国 $(date) ===" >> "$APP/run.log"
LD_PRELOAD="$BASE/lib/libsigshim.so" "$BASE/ua_host64" "$BASE" >> "$APP/run.log" 2>&1
RC=$?
if [ -n "$WATCHPID" ]; then kill "$WATCHPID" 2>/dev/null; fi
for p in $(pgrep -f exitwatch.py); do kill "$p" 2>/dev/null; done
echo "=== 游戏发展国 exit rc=$RC $(date) ===" >> "$APP/run.log"
sync
exit "$RC"
'''
open(os.path.join(app, 'launch.sh'), 'w', encoding='utf-8', newline='\n').write(launch)

cfg = {
    'package': 'net.kairosoft.android.gamedev3en.port',
    'label': '游戏发展国',
    'label.ch.lang': '游戏发展国',
    'icon': 'icon.png',
    'iconsel': 'icon.png',
    'launch': 'launch.sh',
    'description': '游戏发展国 (Game Dev Story) 2.6.9 Chinese personal port',
}
open(os.path.join(app, 'config.json'), 'w', encoding='utf-8').write(json.dumps(cfg, ensure_ascii=False, indent=2) + '\n')

pj = {
    'version': 4,
    'name': '游戏发展国.zip',
    'items': ['游戏发展国.sh', '游戏发展国'],
    'items_opt': [],
    'attr': {
        'title': '游戏发展国',
        'porter': ['personal'],
        'desc': '游戏发展国 (Game Dev Story) 2.6.9 Chinese.',
        'desc_md': None,
        'inst': 'Personal build.',
        'inst_md': None,
        'genres': ['simulation'],
        'image': None,
        'rtr': False,
        'exp': True,
        'runtime': [],
        'store': [],
        'availability': 'paid',
        'reqs': [],
        'arch': ['aarch64'],
        'min_glibc': '',
    },
}
open(os.path.join(app, 'port.json'), 'w', encoding='utf-8').write(json.dumps(pj, ensure_ascii=False, indent=2) + '\n')

ins = '''游戏发展国 (Game Dev Story) 2.6.9 中文版
Miyoo Flip 原厂系统个人移植

操作
----
A             Enter（确定）
X             在光标位置点击（触摸）
左摇杆        移动光标
十字键        方向键
B / Menu      返回
Start+Select  强制退出（卡死时用）

说明
----
- 中文界面，字体已替换为 CJK 字体（发布包不含字体，请自备 OFL 授权的 Noto Sans CJK / 思源黑体）。
- 存档在 /mnt/sdcard/Android/data/net.kairosoft.android.gamedev3en/files/
- 启动器：/mnt/sdcard/Roms/PM/游戏发展国.sh
'''
open(os.path.join(app, 'instructions.txt'), 'w', encoding='utf-8', newline='\n').write(ins)

pm = os.path.join(gds, 'app', 'Roms', 'PM')
os.makedirs(os.path.join(pm, '游戏发展国'), exist_ok=True)
open(os.path.join(pm, '游戏发展国.sh'), 'w', encoding='utf-8', newline='\n').write(
    '#!/bin/bash\n# PORTMASTER: 游戏发展国.zip, 游戏发展国.sh\nexec /mnt/SDCARD/App/游戏发展国/launch.sh\n')
shutil.copyfile(os.path.join(app, 'port.json'), os.path.join(pm, '游戏发展国', 'port.json'))
shutil.copyfile(os.path.join(app, 'icon.png'), os.path.join(pm, '游戏发展国', 'cover.png'))
shutil.copyfile(os.path.join(app, 'instructions.txt'), os.path.join(gds, 'app', '安装说明.txt'))
print('built app tree')
