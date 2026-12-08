#!/usr/bin/env python3
"""Espgaluda Omake patcher.  python patch.py [--write-web]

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
BUILD = 15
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
    (0x1AEC00, "00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000", "0c794f520081f00067064ef9001ae88a2f00080100044ef9001781460c794f520081f00067064ef9001aea002e2900124a874ef9001710e00c794f520081f00067064ef9001aeb804ef90017d72a4eb9001ae9f64ef90013e6224eb90013e85848e7fffe30390080120080790080120608000000670833fc4f520081f00008000001670642790081f0000c794f520081f00041fa00a8660441fa0084303c0000323c0017343c00004eb90013c6700c794f520081f00041fa00c0670441fa009c303c0000323c0015343c00004eb90013c6704cdf7fff3f39008011fe3f390080120430390080120008000004670800798000008011fe30390080120608000004670800798000008012044eb90013d48633df0080120433df008011fe4e752020202020203e204f524947494e414c204152434144452020202020000020202020202020204f524947494e414c20415243414445202020202000002020202020203e204f4d414b45202020202020202020202020202020000020202020202020204f4d414b452020202020202020202020202020200000"),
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
    # Omake: gold max 9999 (bonus step stays at its 1000 level), no extra gem loss leaving Kakusei
    (0x1AEEE0, "0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000", "0c794f520081f00067140c79270f0081293a650833fc270f0081293a4e750c7903e80081293a650833fc03e80081293a4e750c794f520081f00067140c79270f0081293c650833fc270f0081293c4e750c7903e80081293c650833fc03e80081293c4e7533c1008129420c794f520081f000671a0c7903e80081293a651033fc00240081293e33fc0064008129424e7533c1008129440c794f520081f000671a0c7903e80081293c651033fc00240081294033fc0064008129444e750c794f520081f000670e0c5003e8650832bc002434bc00644cdf07004e75383c00170c794f520081f00067060c40270f4e750c4003e84e754a6e0070671c4a6e007267160c794f520081f00067064ef9001253744ef9001252b64ef900125290"),
    (0x137BF6, "0c7903e80081293c650833fc03e80081293c", "4eb9001aef124e714e714e714e714e714e71"),
    (0x137C5E, "0c7903e80081293a650833fc03e80081293a", "4eb9001aeee04e714e714e714e714e714e71"),
    (0x137B2A, "33c100812942", "4eb9001aef44"),
    (0x137B62, "33c100812944", "4eb9001aef70"),
    (0x137BA0, "33c100812942", "4eb9001aef44"),
    (0x137BE4, "33c100812944", "4eb9001aef70"),
    (0x12690E, "4cdf07004e75", "4ef9001aef9c"),
    (0x17FCC0, "383c00170c4003e8", "4eb9001aefba4e71"),
    (0x125284, "4a6e007067064a6e00726626", "4ef9001aefd44e714e714e71"),
    (0x1AEB80, "00" * 26, "0668000affb60c680fa0ffb66306317c0fa0ffb64ef90017d72a"),
    (0x16F800, "4eb90017d72a", "4eb9001aec38"),
    (0x16F99C, "4eb90017d72a", "4eb9001aec38"),
    # Kill-credit routine jumps to it first
    (0x178140, "2f0008010004", "4ef9001aec00"),
    # Builds 11-14 (Omake): lasting xNN readout under the gold counter, x500 while gems are full, gold appears at once
    (0x1AEAC0, "00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000", "4eb90017fcb80c794f520081f000670000a448e7f8c041f90081f010226e00524a2e004d670258484a690066670450d0607e4a506b140c6901f4006e650630bc01f4601e0c5001f4660a4269008a337c000400944a5067584a69008a660430bc000130100c4001f46608243c003f0030600c0c400064650c243c003f0000363c02206012c0fc000a43f900170208d2c024113629000822060681f80000004a2e004d67040641b00078174eb9001168b44cdf031f226e00564ef90017fc48"),
    (0x1AEB9C, "00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000", "0c794f520081f00067000044206e003c4a68006656ee003466340c6801f4006e650c3d7c07d00028303c01f4600c7000302e002680fc000a524041f90081f0100cae0080ef36003c660258483080302e002641f9001702124ef9001700e4"),
    (0x1AE9C0, "000000000000000000000000000000000000000000000000000000000000", "0c794f520081f00067084a2e003466024e7543ee000220194ef9001701f4"),
    (0x1AE9DE, "000000000000000000000000000000000000000000000000", "42b90081f01042b90081f01441f90081293a4ef900137a94"),
    (0x1AF000, "000000000000000000000000000000000000000000000000000000000000", "1d7c0018003b0c794f520081f000670c4a2e003466061d7c0001003b4e75"),
    (0x17FC42, "6174226e0056", "4ef9001aeac0"),
    (0x1700DA, "302e002641fa01324e71", "4ef9001aeb9c4e714e71"),
    (0x1701EE, "43ee00022019", "4ef9001ae9c0"),
    (0x137A8E, "41f90081293a", "4ef9001ae9de"),
    (0x1700FC, "1d7c0018003b", "4eb9001af000"),
    # Mode menu opens on Original Arcade
    (0x1AE9F6, "00000000000000000000", "33fc4f520081f0004e75"),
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


# New glyphs, composed from the user's own sprite ROMs: (source tile, rows kept, row the last "0"
# is taken from, new mask word address, new colour word address). Rows run along the text.
GLYPHS = [(0x34D8, 23, 15, 0x3F0000, 0x7F8000), (0x3938, 24, 16, 0x3F0030, 0x7F8100)]
MASK, COL_LO, COL_HI = "cave_b04801w064.u1", "cave_a04801w064.u7", "cave_a04802w064.u8"


def add_glyphs(roms):
    mask, col = bytearray(roms[MASK]), bytearray(roms[COL_LO] + roms[COL_HI])
    word = lambda d, i: d[2 * i] | d[2 * i + 1] << 8
    def put(d, i, v):
        d[2 * i], d[2 * i + 1] = v & 255, v >> 8
    for src, keep, zero, tile, at in GLYPHS:
        pos = ((word(mask, src + 1) << 16 | word(mask, src)) >> 2) * 3
        rows = []
        for y in range(24):
            row = []
            for x in range(16):
                opaque = not word(mask, src + 2 + y) >> x & 1
                row.append(word(col, pos // 3) >> 5 * (pos % 3) & 31 if opaque else None)
                pos += opaque
            rows.append(row)
        rows = rows[:keep] + rows[zero:zero + 8]
        rows += [[None] * 16] * (32 - len(rows))
        put(mask, tile, at << 2 & 0xFFFF)
        put(mask, tile + 1, at >> 14)
        pixels = []
        for y, row in enumerate(rows):
            put(mask, tile + 2 + y, sum(1 << x for x in range(16) if row[x] is None))
            pixels += [p for p in row if p is not None]
        for i in range(0, len(pixels), 3):
            put(col, at + i // 3, sum(p << 5 * k for k, p in enumerate(pixels[i:i + 3])))
    half = len(roms[COL_LO])
    return {MASK: bytes(mask), COL_LO: bytes(col[:half]), COL_HI: bytes(col[half:])}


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
    glyphs = add_glyphs(dict(parts))
    return [(name, glyphs.get(name, data)) for name, data in parts]


def write_web():
    date = datetime.date.today().strftime("%Y.%m.%d")
    made = dict(read_parts(date))
    crc = "%08x" % zlib.crc32(made[PROG])
    mra = MRA.read_text()
    mra = re.sub(r"\d{4}\.\d\d\.\d\d B\d*\)</name>", f"{date} B{BUILD})</name>", mra)
    mra = re.sub(rf'(name=")(?:{re.escape(PROG)}|{re.escape(MAME_PROG)})(" crc=")[0-9a-f]{{8}}', rf"\g<1>{PROG}\g<2>{crc}", mra)
    for name in (MASK, COL_HI):
        mra = re.sub(rf'(name="{re.escape(name)}" crc=")[0-9a-f]{{8}}', rf"\g<1>{zlib.crc32(made[name]):08x}", mra)
    MRA.write_text(mra, newline="\n")
    config = dict(BUILD=BUILD, TEXT_AT=TEXT_AT, STRIDE=STRIDE, WIDTH=WIDTH, PROG=PROG,
                  LINES=LINES, OLD=OLD, CODE=CODE, FILES=FILES, PROGCRC=crc, GLYPHS=GLYPHS, GLYPHCRC={n: "%08x" % zlib.crc32(made[n]) for n in (MASK, COL_HI)}, DATE=date, MRA=mra)
    page = (ROOT / "src" / "web_template.html").read_text(encoding="utf-8")
    (ROOT / "index.html").write_text(page.replace("/*CONFIG*/", "const C = " + json.dumps(config) + ";"), newline="\n")


if __name__ == "__main__":
    if "--write-web" in sys.argv:
        write_web()
    parts = read_parts(mra_date())
    MAME_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(MAME_OUTPUT, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts:
            z.writestr(MAME_PROG if name == PROG else name, data)
    with zipfile.ZipFile(OUTPUT, "w") as z:
        for name, data in parts:
            info = zipfile.ZipInfo(name, (1996, 12, 24, 23, 32, 0))
            info.create_system, info.external_attr = 0, 0o600 << 16
            z.writestr(info, data, zipfile.ZIP_DEFLATED)
            print(f"{name:24} {zlib.crc32(data):08x}")
    print("wrote", OUTPUT)
    print("wrote", MAME_OUTPUT, "(for MAME testing)")
