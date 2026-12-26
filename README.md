# MultiportFonts

Fonts in `MLFonts/`:

- **LandUIPro** (`LandUIPro.ttf`), variable font derived from Inter.
- **LandUIHr** (`LandUIHr.otf`).
- **LandUI Mono Terminal** (`LandUIMonoTerminal-*.ttf`, all four styles in `LandUIMonoTerminal.zip`), a monospaced build of LandUI Pro for terminals and code editors. Its page on the site is `landui-mono-terminal.html`; the build script also writes `LandUIMonoTerminal-glyphs.json`, the character list that page shows.

## LandUI Mono Terminal

Regular, Bold, Italic and Bold Italic. Every glyph has the same width (0.6 em), so terminals and editors line it up in cells. It has no ligatures or kerning. I, l, 1, 0 and O are drawn so they're easy to tell apart. Box drawing (U+2500 to U+257F), block elements (U+2580 to U+259F) and Powerline separators (U+E0B0 to U+E0B3) fill the whole cell, so lines and bars join up between rows.

To use it, install the four `.ttf` files, then set the font family to `LandUI Mono Terminal` in your terminal (for example, `font-family = LandUI Mono Terminal` in Ghostty, or `"fontFace": "LandUI Mono Terminal"` in Windows Terminal).

To rebuild it from `LandUIPro.ttf`, run:

```bash
pip install fonttools
```

```bash
python3 tools/build_mono.py
```

Then rebuild the zip:

```bash
cd MLFonts && zip -X LandUIMonoTerminal.zip LandUIMonoTerminal-*.ttf OFL.txt
```

## License

LandUIPro and LandUI Mono Terminal are under the SIL Open Font License 1.1; see `MLFonts/OFL.txt`.
