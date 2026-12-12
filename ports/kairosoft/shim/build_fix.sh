#!/bin/sh
set -e
P="/tmp/aarch64-sdk/bin/aarch64-buildroot-linux-gnu-"
CC="${P}gcc.br_real"; CXX="${P}g++.br_real"; AR="${P}ar"; STRIP="${P}strip"
SYS="--sysroot=/tmp/aarch64-sdk/aarch64-buildroot-linux-gnu/sysroot -fstack-protector-strong -pie -Wl,-z,now -Wl,-z,relro"
R="/tmp/pmu-src/runtime"
echo "=== check earlier outputs ==="
ls -l "$R/loader/out/arm64/libsoloader.a" "$R/android/out/arm64/libandroidshims.a" "$R/jni/out/arm64/libfakejni.a"
echo "=== media (UM_HAVE_MP4, other decoders stubbed) ==="
MD="$R/media/out/arm64"; mkdir -p "$MD/obj"; rm -f "$MD"/obj/*.o "$MD/libuamedia.a"
cd "$R/media"
MCF="-DUM_HAVE_MP4 -O2 -g -fPIC -std=gnu11 -Wall -Wno-unused-parameter -D_FILE_OFFSET_BITS=64"
for f in um_format um_extractor um_webm um_mp4 um_codec um_surface um_vpx um_audio um_h264 um_ffmpeg um_pmhwdec um_stubs um_compat; do
  "$CC" $SYS $MCF -c "$f.c" -o "$MD/obj/$f.o"
done
"$AR" rcs "$MD/libuamedia.a" "$MD"/obj/*.o
echo "=== host (fPIC) ==="
HO="$R/host/out/arm64"; mkdir -p "$HO"; rm -f "$HO"/*.o "$HO/ua_host"
cd "$R/host"
F="-fPIC -O2 -g -Wall -I../jni/include -I../jni -DUA_NO_STEAMSTUB"
OBJS=""
for f in ua_host input pointer osk frames framerate gcbudget uinav monoinvoke jitlog jitwarm guiwarm lockstep monoaot quality glhooks hitches prof threads futex gltrace glfill gltexdump monodump glopt glpersist glstate glarena glpresent glmemo gpuidle glpass glspec glrename glrec glrec_fg glmerge msaafix display display_sdl fbdev gldriver plugins plugstubs fmodstub wwise desktopenv mono64 unityhooks fmodasync unitypool unityverts unityjobs unityprefetch nativebeh enginerw unityphys2d unityforeach unityanim unityreverb unitylayers icallcount memledger monoimage glprobe; do
  "$CC" $SYS $F -ffunction-sections -c "$f.c" -o "$HO/$f.o"
  OBJS="$OBJS $HO/$f.o"
done
"$CC" $SYS $F -c wwise_tramp.S -o "$HO/wwise_tramp.o"; OBJS="$OBJS $HO/wwise_tramp.o"
"$CC" $SYS $F -c wwplay.c -o "$HO/wwplay.o"; "$CC" $SYS -fPIC -O3 -ffast-math -g -w -c wwplay_vorbis.c -o "$HO/wwplay_vorbis.o"; OBJS="$OBJS $HO/wwplay.o $HO/wwplay_vorbis.o"
"$CC" $SYS $F -O3 -c fmplay.c -o "$HO/fmplay.o"; OBJS="$OBJS $HO/fmplay.o"
"$CXX" $SYS -o "$HO/ua_host" $OBJS "$R/loader/out/arm64/libsoloader.a" "$R/android/out/arm64/libandroidshims.a" "$R/jni/out/arm64/libfakejni.a" "$MD/libuamedia.a" \
    -Wl,--dynamic-list=exports.list -lSDL2 -lz -ldl -lpthread -lm -lrt
"$STRIP" "$HO/ua_host"
ls -l "$HO/ua_host"
