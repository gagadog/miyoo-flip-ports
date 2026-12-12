#!/bin/bash
# Build the current portmaster-unity ua_host for Miyoo Flip (aarch64) with the SDK toolchain.
set -e
REPO=/home/wang/portmaster-unity/runtime
B=/home/wang/miyoo-local/aarch64-rk3566/bin
export PATH=$B:$PATH
CC=$B/aarch64-buildroot-linux-gnu-gcc.br_real
CXX=$B/aarch64-buildroot-linux-gnu-g++.br_real
AR=$B/aarch64-buildroot-linux-gnu-ar
STRIP=$B/aarch64-buildroot-linux-gnu-strip
SYS="--sysroot=/home/wang/miyoo-local/miyoo355_sdk_release/staging"

echo "==== loader"
cd "$REPO/loader"
mkdir -p out/arm64
CF="-O2 -g -Wall -fPIC -ffunction-sections"
for f in so_loader.c relayout.c eglproc.c fastclock.c bionic_setjmp.S; do
  $CC $SYS $CF -c "$f" -o "out/arm64/$(basename "$f" .${f##*.}).o"
done
H=../thirdparty/libhybris/hybris
HF="$CF -D_GNU_SOURCE -D_LARGEFILE64_SOURCE -w -Ihybris -I$H/include -I$H/common"
$CC $SYS $HF -c hybris_compat.c -o out/arm64/hybris_compat.o
for f in sysconf hooks_shm logging strlcpy strlcat legacy_properties/properties legacy_properties/cache legacy_properties/runtime_cache; do
  $CC $SYS $HF -c "$H/common/$f.c" -o "out/arm64/hybris_$(basename "$f").o"
done
$CC $SYS $HF -c "$H/properties/hybris_properties.c" -o out/arm64/hybris_hybris_properties.o
cat > out/arm64/dso_stub.c <<'EOF'
/* C stub for libhybris's C++ dso_handle_counters: the SysV toolchain here has no
   C++ headers. The target game keeps its libraries loaded, so tracking bionic
   thread-local destructors is not needed. */
void __hybris_add_thread_local_dtor(void *dso_handle) { (void)dso_handle; }
void __hybris_remove_thread_local_dtor(void *dso_handle) { (void)dso_handle; }
EOF
$CC $SYS $CF -c out/arm64/dso_stub.c -o out/arm64/hybris_dso.o
rm -f out/arm64/libsoloader.a
$AR rcs out/arm64/libsoloader.a out/arm64/so_loader.o out/arm64/relayout.o out/arm64/eglproc.o \
  out/arm64/fastclock.o out/arm64/bionic_setjmp.o out/arm64/hybris_*.o
ls -l out/arm64/libsoloader.a

echo "==== android"
cd "$REPO/android"
mkdir -p out/arm64/obj
ACF="-O2 -g -fPIC -ffunction-sections -std=gnu11 -Wall -Wextra -Wno-unused-parameter -D_FILE_OFFSET_BITS=64"
for f in log_shim native_window asset_manager looper_input_sensor choreographer ndk_newer opensles media_ndk egl_glue shim_tables; do
  $CC $SYS $ACF -c "$f.c" -o "out/arm64/obj/$f.o"
done
rm -f out/arm64/libandroidshims.a
$AR rcs out/arm64/libandroidshims.a out/arm64/obj/*.o
ls -l out/arm64/libandroidshims.a

echo "==== jni"
cd "$REPO/jni"
make ARCH=arm64 CROSS="$B/aarch64-buildroot-linux-gnu-" \
  CFLAGS="-O2 -g $SYS -std=gnu11 -fPIC -ffunction-sections -Wall -Wextra -Wno-unused-parameter" \
  out/arm64/libfakejni.a
ls -l out/arm64/libfakejni.a

echo "==== media (no external decoders)"
cd "$REPO/media"
mkdir -p out/arm64/obj
MCF="-O2 -g -fPIC -std=gnu11 -Wall -Wextra -Wno-unused-parameter -D_FILE_OFFSET_BITS=64 -DUM_HAVE_MP4"
for f in um_format um_extractor um_webm um_mp4 um_codec um_surface um_vpx um_audio um_h264 um_ffmpeg um_pmhwdec um_stubs um_compat; do
  $CC $SYS $MCF -c "$f.c" -o "out/arm64/obj/$f.o"
done
rm -f out/arm64/libuamedia.a
$AR rcs out/arm64/libuamedia.a out/arm64/obj/*.o
ls -l out/arm64/libuamedia.a

echo "==== host"
cd "$REPO/host"
mkdir -p out/arm64
F="-O2 -g -Wall -I../jni/include -I../jni "
LIST="ua_host input pointer osk frames framerate gcbudget uinav monoinvoke jitlog jitwarm guiwarm lockstep monoaot quality glhooks hitches prof threads futex gltrace glfill gltexdump monodump glopt glpersist glstate glarena glpresent glmemo gpuidle glpass glspec glrename glrec glrec_fg glmerge msaafix display display_sdl fbdev gldriver steamstub plugins plugstubs fmodstub wwise desktopenv mono64 unityhooks fmodasync unitypool unityverts unityjobs unityprefetch nativebeh enginerw unityphys2d unityforeach unityanim unityreverb unitylayers icallcount memledger monoimage glprobe"
OBJS=""
for f in $LIST; do
  $CC $SYS $F -ffunction-sections -c "$f.c" -o "out/arm64/$f.o"
  OBJS="$OBJS out/arm64/$f.o"
done
$CC $SYS $F -c wwise_tramp.S -o out/arm64/wwise_tramp.o; OBJS="$OBJS out/arm64/wwise_tramp.o"
$CC $SYS $F -c wwplay.c -o out/arm64/wwplay.o
$CC $SYS $F -O3 -ffast-math -w -c wwplay_vorbis.c -o out/arm64/wwplay_vorbis.o
OBJS="$OBJS out/arm64/wwplay.o out/arm64/wwplay_vorbis.o"
$CC $SYS $F -O3 -c fmplay.c -o out/arm64/fmplay.o; OBJS="$OBJS out/arm64/fmplay.o"
$CXX $SYS -no-pie -o out/arm64/ua_host $OBJS \
  ../loader/out/arm64/libsoloader.a ../android/out/arm64/libandroidshims.a \
  ../jni/out/arm64/libfakejni.a ../media/out/arm64/libuamedia.a \
  -Wl,--dynamic-list=exports.list -lSDL2 -lz -ldl -lpthread -lm -lrt
$STRIP out/arm64/ua_host
ls -l out/arm64/ua_host
file out/arm64/ua_host
