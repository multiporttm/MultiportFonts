# MultiportFonts

Fonts in `MLFonts/`:

- **LandUIPro** (`LandUIPro.ttf`), variable font derived from Inter.
- **LandUIHr** (`LandUIHr.otf`).
- 3,269 open-source fonts by other designers (Inter, Roboto, JetBrains Mono, Noto and many more), hosted unchanged. Each has a page (`<name>.html`) that shows its full license under a License tab (the zips include the license file too) and, for families with more than one file, a zip. Most come from the Google Fonts repository. The rest come from their own projects (for example Monaspace, Commit Mono, OpenDyslexic, Pretendard, DejaVu and the Material Icons and Material Symbols variants), under the OFL, Apache 2.0, MIT, CC0, the Unlicense or the Bitstream Vera license. About 950 of them are fonts listed on Fontsource that aren't on Google Fonts; each was taken from the project repository Fontsource names as its source, and its page's preview card loads Fontsource's copy. About 300 more come from Fontsource's own downloads, with each style's language subsets merged back into one file; those have no zip. Nimbra Sans is Multiport's reworked version of Red Hat Display (slightly narrower, with a taller x-height and roomier spacing), under the OFL.
- The site is served by Cloudflare Pages, which takes files of at most 25 MiB and at most 20,000 files in all. Chiron GoRound TC, Chiron Hei HK, Chiron Sung HK and Cactus Classical Serif have font files over that limit, so the site keeps only compressed web copies (`.woff2`) for their previews, and their pages send downloads to Google Fonts. Shippori Mincho B1's files are listed one by one, because their zip would be over the limit.
- **LandUI Mono Terminal** (`LandUIMonoTerminal-*.ttf`, all four styles in `LandUIMonoTerminal.zip`), a monospaced build of LandUI Pro for terminals and code editors.

## Website

`index.html` lists the fonts. Each card opens that font's own page: `landui-pro.html`, `landui-hr.html`, `landui-mono-terminal.html` and one page for each open-source font. The pages share `assets/font-page.css` and `assets/font-page.js`, and each one describes its font (styles, sliders, OpenType features) in a `font-config` block near the end.

The character tab on each page reads the `chars` ranges in that page's `font-config` block and looks up names and Unicode blocks in `assets/uni/`. After changing a font, print its new ranges and paste them in as `chars`:

```bash
python3 tools/char_ranges.py MLFonts/LandUIPro.ttf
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

## Make a Font

`make.html` lets anyone start from a font on the site, change its width, size, x-height, spacing, slant and baseline, and download it as an .otf under a new name. It runs in the browser with [opentype.js](https://github.com/opentypejs/opentype.js) (MIT, `assets/opentype.min.js`) and reads the font list from `assets/fonts.json`. The download keeps the original copyright notice and license.

## CDN

Each font has a stylesheet in `cdn/<font>.css` whose @font-face rules point at the hosted files. `_redirects` serves it at `https://cdn.multiportllc.com/install/id.product=fontfiles/<font>/npm` (the same path works on fontfiles.multiportllc.com), and `_headers` allows cross-site use. `functions/index.js` makes the bare cdn.multiportllc.com address return a 404 page.
