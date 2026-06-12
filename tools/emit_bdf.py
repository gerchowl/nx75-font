#!/usr/bin/env -S uv run --script
"""Emit installable BDF bitmap fonts from the nx75 masters — one font
per integer scale k, each parity-dispatched to its optical master
(even k -> v1 kernel-pull, odd k -> v2 connection-kernel)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from bake_glyph_font import ALPHABET, resolve_glyph, raster_image_v1, raster_image_v2

def emit(k: int) -> Path:
    v = 1 if k % 2 == 0 else 2
    font = json.loads(Path(f"masters/glyph-font.v{v}.json").read_text())
    raster = raster_image_v1 if v == 1 else raster_image_v2
    w, h = 5 * k, 7 * k
    out = []
    out.append("STARTFONT 2.1")
    out.append(f"FONT -nx75-nx75-medium-r-normal--{h}-{h * 10}-75-75-M-{6 * k * 10}-ISO10646-1")
    out.append(f"SIZE {h} 75 75")
    out.append(f"FONTBOUNDINGBOX {w} {h} 0 0")
    out.append("STARTPROPERTIES 4")
    out.append(f"FONT_ASCENT {h}")
    out.append("FONT_DESCENT 0")
    out.append('COPYRIGHT "nx75 (c) 2026 Lars Gerchow, MIT"')
    out.append(f'FAMILY_NAME "nx75"')
    out.append("ENDPROPERTIES")
    out.append(f"CHARS {len(ALPHABET)}")
    row_bytes = (w + 7) // 8
    for ch in ALPHABET:
        anchors, edges = resolve_glyph(font[ch])
        img = raster(anchors, edges, k)
        out.append(f"STARTCHAR {ch}")
        out.append(f"ENCODING {ord(ch)}")
        out.append(f"SWIDTH {6 * k * 1000 // h} 0")
        out.append(f"DWIDTH {6 * k} 0")
        out.append(f"BBX {w} {h} 0 0")
        out.append("BITMAP")
        for row in img:
            bits = "".join(str(v2_) for v2_ in row).ljust(row_bytes * 8, "0")
            out.append("".join(f"{int(bits[i:i+8], 2):02X}" for i in range(0, row_bytes * 8, 8)))
        out.append("ENDCHAR")
    out.append("ENDFONT")
    p = Path(f"fonts/nx75-{w}x{h}.bdf")
    p.parent.mkdir(exist_ok=True)
    p.write_text("\n".join(out) + "\n")
    return p

if __name__ == "__main__":
    for k in (2, 3, 4, 6, 8):
        p = emit(k)
        print(f"{p}  (k={k}, master v{1 if k % 2 == 0 else 2})")
