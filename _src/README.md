# lolalabs.io

The site of Lola Labs, served by GitHub Pages from this repository (`master`, root).
Folders starting with `_` are not published, so this one holds the sources.

## Build

From the repository root:

```sh
uv run --with pillow --with playwright python _src/build.py
```

It writes `index.html`, `pt/index.html`, `es/index.html`, `404.html`, `sitemap.xml`,
`robots.txt`, the icons (`favicon.svg`, `favicon-32.png`, `apple-touch-icon.png`,
`icon-512.png`) and the share image `og.png`. The PNGs are drawn by the installed
Google Chrome, the same engine that draws the site. Edit the words in `build.py`, the look in
`assets/site.css`, the motion in `assets/site.js`, then build and commit the output.

## Changing the logo

The logo lives in one file: `_src/logo.svg`, one line (`fill="none"`, a stroke) in a
120 × 120 box. Replace it and build: the header, the cat on the yarn, the big wordmark,
the icons and the share image all follow.

The "That's her in the logo" section draws the logo's line over the photo
`img/lola-fit.webp`. `TRACE_PHOTO` in `build.py` places the photo so this logo's line
follows Lola's outline. A new logo needs a new fit: move and scale the photo until the
line sits on her, then update `TRACE_PHOTO` and `TRACE_VIEW`.

## Photos

Images in `img/` carry no metadata (no camera or location data). Keep it that way when
adding photos: re-save them with Pillow, which drops it unless told otherwise.

## Fonts

Outfit, Figtree and Caveat (the handwritten note on the headline), served from
`assets/fonts` under the SIL Open Font License
(`assets/fonts/OFL-*.txt`).

## Also served here

`/legal/…` comes from the separate `lolalabs-io/legal` repository (privacy and support pages of the
apps). Don't create a `legal` folder in this repository.

Commit as Lola Labs: `git -c user.name='Lola Labs' -c user.email=hello@lolalabs.io commit …`
