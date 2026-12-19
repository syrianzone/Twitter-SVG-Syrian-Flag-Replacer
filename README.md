# Twitter SVG Flag Replacer

A Chrome extension that shows the new Syrian flag emoji on Twitter/X.

## Installation

1. Download or clone this repository
2. Open Chrome and navigate to `chrome://extensions/`
3. Enable "Developer mode" by toggling the switch in the top right corner
4. Click "Load unpacked" and select the directory containing this extension
5. The extension should now be installed and active

## How it works

X draws emojis as text, using an emoji font. `flag.css` puts `syrian-flag.woff2`, a tiny font containing only the Syrian flag, ahead of that font. Other flags are not affected.

Anything that still uses the old `1f1f8-1f1fe` emoji image is pointed to the local SVG instead.

The extension runs no JavaScript on the page.

## Rebuilding the font

The font is generated from `1f1f8-1f1fe.svg`. After changing the SVG, run:

```sh
pip install fonttools brotli
python build-font.py
```
