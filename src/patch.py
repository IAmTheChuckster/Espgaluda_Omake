#!/usr/bin/env python3
"""Espgaluda Arrange Plus patcher.  python patch.py [--write-web]

Reads roms/espgal.zip, writes espgalomake.zip. --write-web first stamps today's
date into the MRA and regenerates index.html from src/web_template.html.
"""
import datetime, json, re, sys, zipfile, zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "src" else HERE
MRA = ROOT / "mister" / "Espgaluda Omake.mra"
SOURCE = ROOT / "roms" / "espgal.zip"
OUTPUT = ROOT / "work" / "espgalomake.zip"
BUILD = 9
PROG = "omake.u38"             # patched program ROM
MAME_PROG = "espgaluda_v100.u38"  # the name MAME needs
MAME_OUTPUT = ROOT / "work" / "mame" / "espgal.zip"
TEXT_AT, STRIDE, WIDTH = 0x13D1CA, 32, 28  # 14 warning screen lines (file and CPU address)
LINES = [
    "THIS PROJECT IS", "UNOFFICIAL AND IS NOT", "AFFILIATED WITH,", "ENDORSED BY, OR",
    "AUTHORIZED BY CAVE. ALL", "RIGHTS TO THE ORIGINAL", "GAME AND ITS ASSOCIATED",
    "INTELLECTUAL PROPERTY", "REMAIN WITH THEIR", "RESPECTIVE RIGHTS", "HOLDERS.", "", "",
]
# Code patches: (address, original bytes, new bytes). 68000, plain (decrypted) values.
CODE = [
    # Normal-mode kill: bullets within 48 px, then chained within 24 px, become gold.
    # Only the first 32 cancelled bullets spread the chain (limits slowdown).
    (0x1AE88A, "00" * 308,
     "48e7fffe4a2e00236600011a41f90080ee9634390081293e0801000466000016"
     "41f90080ef3634390081294008010003670000f24a28005f660000ea382e0002"
     "3a2e00044fefff00244f264f49ef01003a7c0c002c7c000240007c0043f90081"
     "83523e3c00c74a116a000096081100066600008e0ca900170020002267000082"
     "3029000290446a024440b04d620000723629000496456a024443b64d62000062"
     "e648e64bc0c0c6c3d083b08e62000052237c001700da0022b5cc6400000624e9"
     "00020011004033410036334200382348003c3368008a00263368009400283006"
     "e448334000162348002a0c6803de008a6400000e0668000a008a586800945246"
     "43e9004051cfff60b7ca67000014381b3a1b3a7c06002c7c000090006000ff3e"
     "4fef01004cdf7fff2f00080100044ef900178146"),
    # Four-bullet fan (-12, -4, +4, +12 angle units; 256 = full circle) unless a main boss health bar is up
    (0x1AEA00, "00" * 190,
     "4eb9001aeec0660000aa48e703707c0245f9008183523e3c00c74a526700000e"
     "45ea004051cffff46000005826487e1f34db51cffffc45eaffc03e06e74f4447"
     "0647000cdf2a001bdf2a00292e2900126700002c48e7fffe204a22473e06de47"
     "44475647d2070201003f2e092c2f003c246f0048266f004c4e914cdf7fff51ce"
     "ff900428000c001b0428000c00294cdf0ec02e2900126700001448e7fffe5701"
     "0201003f22474e914cdf7fff4ef9001710ee2e2900124a874ef9001710e0"),
    (0x1710DA, "2e2900124a87", "4ef9001aec1c"),
    # Each green gem pickup (small or large) also adds 10 to the shield gauge, capped at 4000
    # Title screen text, and the mode menu shown after a coin. RAM 0x81F000 = 0x4F52 means Original Arcade.
    (0x1AEC00, "00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000", "0c794f520081f00067064ef9001ae88a2f00080100044ef9001781460c794f520081f00067064ef9001aea002e2900124a874ef9001710e00c794f520081f00067064ef9001aeb804ef90017d72a42790081f0004ef90013e6224eb90013e85848e7fffe30390080120080790080120608000000670833fc4f520081f00008000001670642790081f0000c794f520081f00041fa00a8660441fa0084303c0000323c0017343c00004eb90013c6700c794f520081f00041fa00c0670441fa009c303c0000323c0015343c00004eb90013c6704cdf7fff3f39008011fe3f390080120430390080120008000004670800798000008011fe30390080120608000004670800798000008012044eb90013d48633df0080120433df008011fe4e752020202020203e204f524947494e414c204152434144452020202020000020202020202020204f524947494e414c20415243414445202020202000002020202020203e204f4d414b45202020202020202020202020202020000020202020202020204f4d414b452020202020202020202020202020200000"),
    (0x13D0F4, "4eb90013e622", "4eb9001aec4e"),
    (0x13D100, "4eb90013e8586100037e", "4eb9001aec5a4e714e71"),
    # Title screen sprite letters: SALE BY AMI -> NOT FOR SALE
    (0x1AED96, "000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000", "49f9001aedc40c94ffffffff6700001e22144e71242c0004363c0208383c00044eb900114a1849ec000860da4e750e000b00000006d80e000d80000006c00e001000000006c00e001280000006e40e001680000007a40e0019000000078c0e001b80000008880e001e00000007bc0e002200000007a40e002480000008340e002680000006a80e002840000006900e002a40000008100e002c80000008700e002f00000007b00e003100000006a809400f00000008280940118000000834094014000000087009401800000007c809401a800000083409401d00000008580940210000000864094023800000078c094026000000081009402880000007bcffffffff"),
    (0x13E7CA, "49faff060c94", "4ef9001aed96"),
    # Menu screen: no PRESS START prompt
    (0x1AEEA0, "000000000000000000000000000000000000000000000000000000000000", "0c7900030081354a6700000e52790081354c4ef90013cfda4ef90013cff8"),
    (0x13CFD4, "52790081354c", "4ef9001aeea0"),
    # Fan check: off for main bosses only (mid-bosses fan too)
    (0x1AEEC0, "0000000000000000000000000000000000000000", "4a790081e0306700000a0c7900010081e0444e75"),
    (0x1AEB80, "00" * 26, "0668000affb60c680fa0ffb66306317c0fa0ffb64ef90017d72a"),
    (0x16F800, "4eb90017d72a", "4eb9001aec38"),
    (0x16F99C, "4eb90017d72a", "4eb9001aec38"),
    # Kill-credit routine jumps to it first
    (0x178140, "2f0008010004", "4ef9001aec00"),
]
# Original lines, needed to turn old encrypted bytes into new ones
OLD = [
    "  THIS GAME IS FOR USE IN", "           JAPAN", "  ONLY. SALES, EXPORT, OR",
    "  OPERATION OUTSIDE THIS", "  COUNTRY MAY BE CONSTRUED", "  AS COPYRIGHT AND",
    "  TRADEMARK INFRINGEMENT.", "  VIOLATORS ARE SUBJECT TO", "  SEVERE PENALTIES AND",
    "  WILL BE PROSECUTED TO", "  THE FULL EXTENT OF THE", "  LAW.", "",
    "    2003/10/15 MASTER VER",
]
FILES = [["pgm_p02s.u20", "espgalbl/pgm_p02s.u20", 131072, "78c15fa2"], ["pgm_t01s.rom", "t01s.u18", 2097152, "1a7123a0"], ["pgm_m01s.rom", "espgalbl/pgm_m01s.rom", 2097152, "45ae7159"], ["omake.u38", "espgaluda_v100.u38", 2097152, "08ecec34"], ["cave_t04801w064.u19", "cave_t04801w064.u19", 8388608, "6021c79e"], ["cave_w04801b032.u17", "cave_w04801b032.u17", 4194304, "60298536"], ["cave_a04801w064.u7", "cave_a04801w064.u7", 8388608, "26dd4932"], ["cave_a04802w064.u8", "cave_a04802w064.u8", 8388608, "0e6bf7a9"], ["cave_b04801w064.u1", "cave_b04801w064.u1", 8388608, "98dce13a"]]


def patch_prog(raw, date):
    """The cart program is byte-swapped and XOR-encrypted by address, so
    new_encrypted = old_encrypted ^ old_plain ^ new_plain.
    The source CRC check guarantees OLD matches what is there."""
    out = bytearray(raw)
    new = ["  " + s if s else "" for s in LINES] + [" " * 7 + f"{date} B{BUILD}"]
    for n, (old, text) in enumerate(zip(OLD, new)):
        a, b = old.ljust(WIDTH).encode(), text.ljust(WIDTH).encode()
        assert len(a) == len(b) == WIDTH, text
        for i in range(WIDTH):
            at = TEXT_AT + n * STRIDE + i
            out[at ^ 1] ^= a[i] ^ b[i]
    for at, old, new in CODE:
        old, new = bytes.fromhex(old), bytes.fromhex(new)
        assert len(old) == len(new)
        for i, (a, b) in enumerate(zip(old, new)):
            out[(at + i) ^ 1] ^= a ^ b
    return bytes(out)


def mra_date():
    return re.search(r"<name>[^<]*?(\d{4}\.\d\d\.\d\d) B\d*\)</name>", MRA.read_text()).group(1)


def read_parts(date):
    parts = []
    with zipfile.ZipFile(SOURCE) as z:
        for out, src, size, crc in FILES:
            data = z.read(src)
            if len(data) != size or "%08x" % zlib.crc32(data) != crc:
                raise SystemExit(f"{src}: wrong size or CRC")
            parts.append((out, patch_prog(data, date.replace(".", "/")) if out == PROG else data))
    return parts


def write_web():
    date = datetime.date.today().strftime("%Y.%m.%d")
    crc = "%08x" % zlib.crc32(dict(read_parts(date))[PROG])
    mra = MRA.read_text()
    mra = re.sub(r"\d{4}\.\d\d\.\d\d B\d*\)</name>", f"{date} B{BUILD})</name>", mra)
    mra = re.sub(rf'(name=")(?:{re.escape(PROG)}|{re.escape(MAME_PROG)})(" crc=")[0-9a-f]{{8}}', rf"\g<1>{PROG}\g<2>{crc}", mra)
    MRA.write_text(mra, newline="\n")
    config = dict(BUILD=BUILD, TEXT_AT=TEXT_AT, STRIDE=STRIDE, WIDTH=WIDTH, PROG=PROG,
                  LINES=LINES, OLD=OLD, CODE=CODE, FILES=FILES, PROGCRC=crc, DATE=date, MRA=mra)
    page = (ROOT / "src" / "web_template.html").read_text(encoding="utf-8")
    (ROOT / "index.html").write_text(page.replace("/*CONFIG*/", "const C = " + json.dumps(config) + ";"), newline="\n")


if __name__ == "__main__":
    if "--write-web" in sys.argv:
        write_web()
    parts = read_parts(mra_date())
    MAME_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(MAME_OUTPUT, "w", zipfile.ZIP_STORED) as z:
        for name, data in parts:
            z.writestr(MAME_PROG if name == PROG else name, data)
    with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_STORED) as z:
        for name, data in parts:
            info = zipfile.ZipInfo(name, (1996, 12, 24, 23, 32, 0))
            info.create_system, info.external_attr = 0, 0o600 << 16
            z.writestr(info, data)
            print(f"{name:24} {zlib.crc32(data):08x}")
    print("wrote", OUTPUT)
    print("wrote", MAME_OUTPUT, "(for MAME testing)")
