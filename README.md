# MultiportFonts

Fonts in `MLFonts/`:

- **LandUIPro** (`LandUIPro.ttf`), variable font derived from Inter.
- **LandUIHr** (`LandUIHr.otf`).
- Open-source fonts by other designers, hosted unchanged, each with its own license file (`<Name>-OFL.txt`) and a zip with both:
  - **Inter** (`Inter-Variable.ttf`, `Inter-Variable-Italic.ttf`), by Rasmus Andersson and the Inter Project Authors.
  - **Roboto** (`Roboto-Variable*.ttf`), by Christian Robertson for Google.
  - **Google Sans** (`GoogleSans-Variable*.ttf`), by Google.
  - **Geist** (`Geist-Variable*.ttf`), by Vercel and Basement.studio.
  - **Comfortaa** (`Comfortaa-Variable.ttf`), by Johan Aakerlund. Its license reserves the name "Comfortaa", so a changed version needs a new name.
  - **Paper Mono** (`PaperMono-Variable.ttf`), by Paper.
- **LandUI Mono Terminal** (`LandUIMonoTerminal-*.ttf`, all four styles in `LandUIMonoTerminal.zip`), a monospaced build of LandUI Pro for terminals and code editors.

## Website

`index.html` lists the fonts. Each card opens that font's own page: `landui-pro.html`, `landui-hr.html`, `landui-mono-terminal.html`, `inter.html`, `roboto.html`, `google-sans.html`, `geist.html`, `comfortaa.html` and `paper-mono.html`. The pages share `assets/font-page.css` and `assets/font-page.js`, and each one describes its font (styles, sliders, OpenType features) in a `font-config` block near the end.

The character tab on each page reads `MLFonts/<font>-glyphs.json`. After changing a font, regenerate its list:

```bash
python3 tools/glyph_list.py MLFonts/LandUIPro.ttf MLFonts/LandUIPro-glyphs.json
```

```bash
python3 tools/glyph_list.py MLFonts/LandUIHr.otf MLFonts/LandUIHr-glyphs.json
```

(`tools/build_mono.py` writes the LandUI Mono Terminal list itself.)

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

LandUIPro and LandUI Mono Terminal are under the SIL Open Font License 1.1; see `MLFonts/OFL.txt`. The open-source fonts are under the same license, each with its own notice in `MLFonts/<Name>-OFL.txt`. Only add fonts whose license allows sharing them; commercial fonts like Arial, Helvetica, Proxima Nova and Times New Roman don't.
