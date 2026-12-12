#!/bin/bash

XDG_DATA_HOME=${XDG_DATA_HOME:-$HOME/.local/share}

if [ -d "/opt/system/Tools/PortMaster/" ]; then
  controlfolder="/opt/system/Tools/PortMaster"
elif [ -d "/opt/tools/PortMaster/" ]; then
  controlfolder="/opt/tools/PortMaster"
elif [ -d "$XDG_DATA_HOME/PortMaster/" ]; then
  controlfolder="$XDG_DATA_HOME/PortMaster"
else
  controlfolder="/roms/ports/PortMaster"
fi

source $controlfolder/control.txt
get_controls

GAMEDIR="/$directory/ports/worldbox"
cd "$GAMEDIR" || exit 1
> "$GAMEDIR/log.txt" && exec > >(tee "$GAMEDIR/log.txt") 2>&1

echo "WorldBox port; $CFW_NAME on $DEVICE_NAME, ${DISPLAY_WIDTH}x${DISPLAY_HEIGHT}"

# The pad reaches Unity as an Android gamepad (the host turns SDL2 into one).
export UA_PAD_NAME="Xbox Wireless Controller"
export SDL_GAMECONTROLLERCONFIG="$sdl_controllerconfig"

# The APK is Unity 2022.3 Mono. Its libil2cpp.so is a shim that starts Mono and
# then loads libunity.so, so let the host take the normal IL2CPP path.
export UA_SCRIPTING=il2cpp

# WorldBox is a pointer/mouse game. Uncomment and tune these once the host log
# shows which pointer variables this build understands:
# export UA_POINTER=1
# export UA_POINTER_BUTTONS="a:left"
# export UA_POINTER_SPEED=600
# export UA_POINTER_HIDE=1

$ESUDO chmod +x "$GAMEDIR/arm64/ua_host64"
$GPTOKEYB "ua_host64" -c "$GAMEDIR/worldbox_hotkey.gptk" &
pm_platform_helper "$GAMEDIR/arm64/ua_host64"
"$GAMEDIR/arm64/ua_host64" "$GAMEDIR/arm64"

pm_finish
