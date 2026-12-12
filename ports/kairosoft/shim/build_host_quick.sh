#!/bin/sh
set -e
ln -sfn '/mnt/d/wendang/默认项目/miyoo-sdk/Miyoo Flip SDK/aarch64-rk3566' /tmp/aarch64-sdk
ln -sfn '/mnt/c/Users/wang/AppData/Local/Temp/portmaster-unity-src/portmaster-unity-main' /tmp/pmu-src
B="/tmp/aarch64-sdk/bin"
CC="$B/aarch64-buildroot-linux-gnu-gcc.br_real"
CXX="$B/aarch64-buildroot-linux-gnu-g++.br_real"
STRIP="$B/aarch64-buildroot-linux-gnu-strip"
SYS="--sysroot=/tmp/aarch64-sdk/aarch64-buildroot-linux-gnu/sysroot -fstack-protector-strong -pie -Wl,-z,now -Wl,-z,relro"
R="/tmp/pmu-src/runtime"
HO="$R/host/out/arm64"
export CC SYS HO
F="-fPIC -O2 -g -Wall -I../jni/include -I../jni -DUA_NO_STEAMSTUB"
export F
cd "$R/host"
FILES="ua_host input pointer osk frames framerate gcbudget uinav monoinvoke jitlog jitwarm guiwarm lockstep monoaot quality glhooks hitches prof threads futex gltrace glfill gltexdump monodump glopt glpersist glstate glarena glpresent glmemo gpuidle glpass glspec glrename glrec glrec_fg glmerge msaafix display display_sdl fbdev gldriver plugins plugstubs fmodstub wwise desktopenv mono64 unityhooks fmodasync unitypool unityverts unityjobs unityprefetch nativebeh enginerw unityphys2d unityforeach unityanim unityreverb unitylayers icallcount memledger monoimage glprobe"
cat > /tmp/cc_one.sh <<'EOF'
#!/bin/sh
f="$1"
o="$HO/$f.o"
if [ ! -f "$o" ] || [ "$o" -ot "$f.c" ]; then
  "$CC" $SYS $F -ffunction-sections -c "$f.c" -o "$o"
fi
EOF
chmod +x /tmp/cc_one.sh
printf '%s\n' $FILES | xargs -P 8 -n 1 /tmp/cc_one.sh
"$CC" $SYS $F -c wwise_tramp.S -o "$HO/wwise_tramp.o"
"$CC" $SYS $F -c wwplay.c -o "$HO/wwplay.o"
"$CC" $SYS -fPIC -O3 -ffast-math -g -w -c wwplay_vorbis.c -o "$HO/wwplay_vorbis.o"
"$CC" $SYS $F -O3 -c fmplay.c -o "$HO/fmplay.o"
OBJS=""
for f in $FILES; do OBJS="$OBJS $HO/$f.o"; done
"$CXX" $SYS -o "$HO/ua_host" $OBJS "$HO/wwise_tramp.o" "$HO/wwplay.o" "$HO/wwplay_vorbis.o" "$HO/fmplay.o" \
    "$R/loader/out/arm64/libsoloader.a" "$R/android/out/arm64/libandroidshims.a" "$R/jni/out/arm64/libfakejni.a" "$R/media/out/arm64/libuamedia.a" \
    -Wl,--dynamic-list=exports.list -lSDL2 -lz -ldl -lpthread -lm -lrt
"$STRIP" "$HO/ua_host"
ls -l "$HO/ua_host"
cp "$HO/ua_host" /mnt/d/wendang/默认项目/dv2-port/shim/ua_host_sdk
echo done
