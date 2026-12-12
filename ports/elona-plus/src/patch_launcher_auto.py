#!/usr/bin/env python3
"""Build the compatibility settings launcher.

Starting from the unmodified Miyoo `elona_launcher`, this script:

1. rewrites the hard-coded /mnt/SDCARD/App/Elona paths to /tmp/elona;
2. adds a third resolution state (AUTO) to the launcher UI:
     640x480 -> 800x600 -> AUTO -> 640x480 ...
   (`elona.cfg` stores 640 / 800 / 0 for the three states);
3. inserts an AUTO label row into the label atlas for all three languages.

The code patches use the existing executable PT_LOAD segment as a code cave
(the launcher has no C++ exceptions, so overwriting .eh_frame is safe here).
"""

from __future__ import annotations

import pathlib
import struct
import sys

from PIL import Image, ImageDraw, ImageFont

OLD_PATH = b"/mnt/SDCARD/App/Elona"
NEW_PATH = b"/tmp/elona"

# ---------------------------------------------------------------------------
# AArch64 helpers
# ---------------------------------------------------------------------------

def u32(buf: bytearray, off: int) -> int:
    return struct.unpack_from("<I", buf, off)[0]


def put32(buf: bytearray, off: int, word: int) -> None:
    struct.pack_into("<I", buf, off, word & 0xFFFFFFFF)


def patch_word(buf: bytearray, off: int, expected: int, new: int, what: str) -> None:
    cur = u32(buf, off)
    if cur != expected:
        raise SystemExit(
            f"{what}: unexpected instruction at {off:#x}: "
            f"{cur:#010x} (expected {expected:#010x})"
        )
    put32(buf, off, new)


def b(target: int, pc: int) -> int:
    delta = target - pc
    if delta % 4:
        raise SystemExit(f"unaligned branch {pc:#x} -> {target:#x}")
    imm = delta // 4
    if not (-(1 << 25) <= imm < (1 << 25)):
        raise SystemExit("branch out of range")
    return 0x14000000 | (imm & 0x03FFFFFF)


def bcond(cond: int, target: int, pc: int) -> int:
    delta = target - pc
    if delta % 4:
        raise SystemExit("unaligned conditional branch")
    imm = delta // 4
    if not (-(1 << 18) <= imm < (1 << 18)):
        raise SystemExit("conditional branch out of range")
    return 0x54000000 | ((imm & 0x7FFFF) << 5) | (cond & 0xF)


NOP = 0xD503201F
COND_EQ = 0b0000
COND_GT = 0b1100

# ---------------------------------------------------------------------------
# Path patch (keeps every string the same byte length)
# ---------------------------------------------------------------------------

def patch_atlas_path(data: bytearray) -> int:
    """Point the launcher at compat/launcher_labels.bmp (longer path).

    This must run before the generic prefix replacement, while the original
    full string is still present.
    """
    old = b"/mnt/SDCARD/App/Elona/launcher_labels.bmp"
    new = b"/tmp/elona/compat/launcher_labels.bmp"
    start = data.find(old)
    if start < 0:
        raise SystemExit("launcher_labels.bmp path not found")
    end = data.find(b"\0", start)
    if end < 0:
        raise SystemExit("unterminated launcher_labels.bmp path")
    if len(new) > end - start:
        raise SystemExit("compat atlas path does not fit")
    data[start:end] = new + b"\0" * (end - start - len(new))
    return 1


def patch_paths(data: bytearray) -> int:
    count = 0
    pos = 0
    while True:
        start = data.find(OLD_PATH, pos)
        if start < 0:
            break
        end = data.find(b"\0", start)
        if end < 0:
            raise SystemExit("unterminated path string")
        old = bytes(data[start:end])
        new = NEW_PATH + old[len(OLD_PATH):]
        if len(new) > len(old):
            raise SystemExit(f"replacement too long: {old!r}")
        data[start:end] = new + b"\0" * (len(old) - len(new))
        count += 1
        pos = end
    if not count:
        raise SystemExit("no Miyoo paths found")
    return count


# ---------------------------------------------------------------------------
# Code patches
# ---------------------------------------------------------------------------

CAVE_DRAW = 0x2900
CAVE_TOGGLE = 0x2940


def patch_code(data: bytearray) -> None:
    # --- draw_label: 15 labels per language instead of 14 -----------------
    patch_word(data, 0x2490, 0x7100343F, 0x7100383F, "draw_label bound")  # cmp w1,#13 -> #14
    patch_word(data, 0x24C4, 0x528001C7, 0x528001E7, "draw_label stride")  # mov w7,#14 -> #15

    # --- main: resolution label is the state value 2/3/4 ------------------
    # 19bc: ldr w0,[x21] / cmp / cset / add  == 5 instructions; jump to cave.
    put32(data, 0x19BC, b(CAVE_DRAW, 0x19BC))
    for off in (0x19C0, 0x19C4, 0x19C8, 0x19CC):
        put32(data, off, NOP)

    # Cave: label = 2 + 2*(resolution==0) + 1*(resolution>799)
    c = CAVE_DRAW
    put32(data, c + 0x00, 0xB94002A0)          # ldr w0,[x21]
    put32(data, c + 0x04, 0x7100001F)          # cmp w0,#0
    put32(data, c + 0x08, 0x1A9F17E1)          # cset w1,eq
    put32(data, c + 0x0C, 0x0B010021)          # add w1,w1,w1
    put32(data, c + 0x10, 0x11000821)          # add w1,w1,#2
    put32(data, c + 0x14, 0x710C7C1F)          # cmp w0,#0x31f
    put32(data, c + 0x18, 0x1A9FD7E0)          # cset w0,gt
    put32(data, c + 0x1C, 0x0B000021)          # add w1,w1,w0
    put32(data, c + 0x20, b(0x1750, c + 0x20))  # b 1750 (call draw_label)

    # --- activate: cycle 640 -> 800 -> 0 -> 640 ---------------------------
    put32(data, 0x20E8, b(CAVE_TOGGLE, 0x20E8))
    for off in range(0x20EC, 0x2104, 4):
        put32(data, off, NOP)

    t = CAVE_TOGGLE
    put32(data, t + 0x00, 0xB94012E2)          # ldr w2,[x23,#16]
    put32(data, t + 0x04, 0x710A005F)          # cmp w2,#640
    put32(data, t + 0x08, bcond(COND_EQ, t + 0x24, t + 0x08))  # b.eq .L800
    put32(data, t + 0x0C, 0x710C805F)          # cmp w2,#800
    put32(data, t + 0x10, bcond(COND_EQ, t + 0x2C, t + 0x10))  # b.eq .Lauto
    put32(data, t + 0x14, 0x52805001)          # mov w1,#640
    put32(data, t + 0x18, b(t + 0x30, t + 0x18))  # b .Lstore
    put32(data, t + 0x1C, NOP)
    put32(data, t + 0x20, NOP)
    put32(data, t + 0x24, 0x52806401)          # .L800: mov w1,#800
    put32(data, t + 0x28, b(t + 0x30, t + 0x28))  # b .Lstore
    put32(data, t + 0x2C, 0x52800001)          # .Lauto: mov w1,#0
    put32(data, t + 0x30, 0xB90012E1)          # .Lstore: str w1,[x23,#16]
    # The original row-1 block also loaded the stack canary pointer into x0
    # at 0x20f0; that instruction was NOPed, so restore it here.
    put32(data, t + 0x34, 0x90000080)          # adrp x0, 0x12000
    put32(data, t + 0x38, 0xF947E800)          # ldr x0,[x0,#4048]
    put32(data, t + 0x3C, b(0x2104, t + 0x3C))  # b 2104 (canary check)

    # --- settings load: preserve 0 (AUTO) instead of normalising to 640 ---
    patch_word(data, 0x14D4, 0x52805002, 0x7100007F, "load normalise 1")  # cmp w3,#0
    patch_word(data, 0x14D8, 0x52806401, bcond(COND_EQ, 0x14E4, 0x14D8), "load normalise 2")
    patch_word(data, 0x14DC, 0x710C7C7F, NOP, "load normalise 3")
    patch_word(data, 0x14E0, 0x1A82C021, NOP, "load normalise 4")
    patch_word(data, 0x14E8, 0xB9001001, 0xB9001003, "load store w3")

    # --- shift label indices after the inserted AUTO row (index 4) -------
    shifts = {
        0x1748: (0x11001021, 0x11001421),  # radial on/off: 4/5 -> 5/6
        0x17A4: (0x11002421, 0x11002821),  # language: 9/10/11 -> 10/11/12
        0x18EC: (0x52800181, 0x528001A1),  # start: 12 -> 13
        0x1904: (0x528001A1, 0x528001C1),  # start selected: 13 -> 14
        0x19AC: (0x11001821, 0x11001C21),  # preset: 6/7 -> 7/8
        0x19B4: (0x52800101, 0x52800121),  # row 4: 8 -> 9
        0x19FC: (0x52800161, 0x52800181),  # language 2: 11 -> 12
    }
    for off, (old, new) in shifts.items():
        patch_word(data, off, old, new, f"label shift {off:#x}")


# ---------------------------------------------------------------------------
# Label atlas
# ---------------------------------------------------------------------------

ROW_H = 40
LABELS_OLD = 14
LABELS_NEW = 15
LANGS = 3

AUTO_TEXT = [
    "分辨率: 自动 (跟随屏幕)",
    "RESOLUTION: AUTO (CURRENT SCREEN)",
    "解像度: 自動 (現在の画面)",
]


def make_auto_row(lang: int, base_dir: pathlib.Path) -> Image.Image:
    row = Image.new("RGB", (640, ROW_H), (0, 0, 0))
    draw = ImageDraw.Draw(row)
    if lang == 1:
        font_path = pathlib.Path(r"C:\Windows\Fonts\consola.ttf")
        size = 20
    else:
        font_path = base_dir / "assets" / "font" / "cn.ttf"
        size = 24
    font = ImageFont.truetype(str(font_path), size)
    draw.text((45, 28), AUTO_TEXT[lang], font=font, fill=(255, 255, 255), anchor="ls")
    return row


def make_atlas(src: pathlib.Path, out: pathlib.Path, game_dir: pathlib.Path) -> None:
    im = Image.open(src).convert("RGB")
    if im.size != (640, ROW_H * LABELS_OLD * LANGS):
        raise SystemExit(f"unexpected atlas size: {im.size}")

    blocks = []
    for lang in range(LANGS):
        y0 = lang * LABELS_OLD * ROW_H
        block = im.crop((0, y0, 640, y0 + LABELS_OLD * ROW_H))
        top = block.crop((0, 0, 640, 4 * ROW_H))
        bottom = block.crop((0, 4 * ROW_H, 640, LABELS_OLD * ROW_H))
        auto = make_auto_row(lang, game_dir)
        new_block = Image.new("RGB", (640, LABELS_NEW * ROW_H), (0, 0, 0))
        new_block.paste(top, (0, 0))
        new_block.paste(auto, (0, 4 * ROW_H))
        new_block.paste(bottom, (0, 5 * ROW_H))
        blocks.append(new_block)

    atlas = Image.new("RGB", (640, LABELS_NEW * ROW_H * LANGS), (0, 0, 0))
    for lang, block in enumerate(blocks):
        atlas.paste(block, (0, lang * LABELS_NEW * ROW_H))
    atlas.save(out, format="BMP")


# ---------------------------------------------------------------------------

def main() -> None:
    if len(sys.argv) < 4:
        raise SystemExit("usage: patch_launcher_auto.py SRC_LAUNCHER GAME_DIR OUT_DIR")
    src = pathlib.Path(sys.argv[1])
    game_dir = pathlib.Path(sys.argv[2])
    out_dir = pathlib.Path(sys.argv[3])
    out_dir.mkdir(parents=True, exist_ok=True)

    data = bytearray(src.read_bytes())
    n = patch_atlas_path(data)
    n += patch_paths(data)
    patch_code(data)
    (out_dir / "elona_launcher").write_bytes(data)
    (out_dir / "elona_launcher").chmod(0o755)
    print(f"launcher patched: {n} paths, code patches applied")

    make_atlas(game_dir / "launcher_labels.bmp", out_dir / "launcher_labels.bmp", game_dir)
    print("atlas patched")


if __name__ == "__main__":
    main()
