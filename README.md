# nx75 — the anchor font

A pixel-perfect 7x5 anchor typeface for machine-readable labels,
authored interactively, rendered by law, and scaled by N — hence the
name: **N x (7x5)**.

nx75 is not an outline font and not a bitmap font. Each glyph is a
tiny graph on a 7x5 lattice:

- **anchors** — the classic 7x5 pixels, but treated as nodes
- **connections** — orthogonal and diagonal edges between adjacent
  anchors (auto-derived, overridable per glyph)
- **corner-kernels** — every anchor carries a 4-bit quadrant config
  (from pure diamond to full square) deciding its residual ink

A renderer turns that graph into a binary raster at any integer scale
k. There is no antialiasing, no font hinting, no rasterizer variance:
the same input produces the same bits everywhere — the design goal is
labels whose text pixels are as deterministic as the QR modules
beside them.

## Optical masters (the parity dispatch)

nx75 ships two hand-authored masters, judged side by side at every
scale by the author:

| glyph scale k | master | render law |
|---|---|---|
| even (2, 4, 6, …) | `masters/glyph-font.v1.json` | **kernel-pull** — each anchor's kernel swept along its edges to the midpoints |
| odd (3, 5, …) | `masters/glyph-font.v2.json` | **connection-kernel** — connections own center-to-center ink (straight rects, corner diamonds); anchors are pure edge-px config |

The geometric reason: kernel-pull centers ink on cell centers
(symmetric when even k puts centers on pixel boundaries); connection
diamonds anchor on cell corners (symmetric at odd k).

## Design rules

Mined from the authored data — four rules cover ~96% of the alphabet,
six anchors are deliberate exceptions:

1. Anchors touching a diagonal are diamonds.
2. Orthogonal-only anchors are squares.
3. Diagonal tips keep only their outward corner.
4. Diagonals carry into their corner anchor; orthogonal stubs yield.

## The builder

- `tools/font_editor_gen.py` generates `editor.html` — a zero-dependency
  in-browser editor: toggle anchors (click/drag), toggle connections,
  click corner quadrants per anchor, live re-render at k = 2..12,
  per-parity master editing, JSON export. The editor's embedded JS is
  the **reference implementation** of both render laws.
- `tools/bake_glyph_font.py` bakes the masters into static tables +
  per-glyph ink checksums (the consumer's renderer is locked to the
  reference bit-for-bit; 155/155 cross-language images verified in the
  original integration).

```
uv run tools/font_editor_gen.py   # build the editor
open editor.html                   # author
uv run tools/bake_glyph_font.py    # bake (emits build/glyph_font.rs)
```

The Rust emitter is one backend; the baked format (anchors with
quadrant masks + typed edges + checksums) is trivially portable to
any language.

## Character set

Exactly **31 glyphs**, uppercase alphanumeric, Crockford-style
no-lookalike:

```
2 3 4 5 6 7 8 9
A B C D E F G H   J K   M N   P Q R S T U V W X Y Z
```

Deliberately excluded: `0 1 I L O` (and all lowercase, punctuation,
and space). The exclusions are channel-safety, not laziness: ids in
this alphabet survive being read aloud, handwritten, and retyped —
`O` can never be a valid symbol, so it is always detectably a typo.
nx75 was born as the label face of a parts-registry system whose ids
use exactly this set; codepoints map to their ASCII values, all other
codepoints are intentionally absent.

## Installable fonts

`tools/emit_bdf.py` emits one BDF bitmap font per integer scale,
each parity-dispatched to its optical master:

| file | k | master |
|---|---|---|
| `fonts/nx75-10x14.bdf` | 2 | v1 |
| `fonts/nx75-15x21.bdf` | 3 | v2 |
| `fonts/nx75-20x28.bdf` | 4 | v1 |
| `fonts/nx75-30x42.bdf` | 6 | v1 |
| `fonts/nx75-40x56.bdf` | 8 | v1 |

No scalable outline format is provided on purpose: nx75 is defined
per integer pixel scale — arbitrary-size antialiased rasterization is
exactly what it exists to avoid.

## License

MIT. The glyph data, the laws, and the tools are all first-party —
no third-party font is embedded or derived from.
