<h1 align="center">Phronema.xyz</h1>

<p align="center"><em>My little corner of the web</em></p>

<p align="center">
  <a href="https://phronema.xyz/">Home</a> ·
  <a href="https://phronema.xyz/gallery.html">Gallery</a> ·
  <a href="https://phronema.xyz/services.html">Services</a> ·
  <a href="https://phronema.xyz/webbuttons.html">Web buttons</a> ·
  <a href="https://phronema.xyz/index.xml">RSS</a>
</p>

[![Phronema home page with the St. George crest, framed photographs and a row of favorite services](docs/screenshots/index.png)](docs/screenshots/index.png)

I built Phronema as a home for my photos, the services I run and a collection of little 88 × 31 web buttons. Open a few pages in the same tab and the prints in the margins change. In the gallery, each photograph keeps its place.

## ❧ From the gallery

[![The first four gallery prints, including Beneath the Willows and The Red Pavilion, on a dark damask background](docs/screenshots/gallery.png)](docs/screenshots/gallery.png)

[Browse all seventeen prints](phronema/photos/) · [Explore the button collection](phronema/webb/)

## ❧ A local copy

From the repository root, start the preview with Python 3.

```sh
python3 preview.py
```

Open <http://127.0.0.1:8787/>. The preview reloads when you save a change. All Python tools use the standard library.

## ❧ Inside the site

| File | What to edit |
| --- | --- |
| [phronema/](phronema/) | Seven static HTML pages. Keep the navigation and footer in sync across them. |
| [style.css](phronema/style.css) | The damask background, gilded frames, lettering and mobile layout. |
| [photos/](phronema/photos/) | Seventeen WebP pairs. Each thumbnail links to its full-size print. |
| [rotate.js](rotate.js) | Per-tab photo and badge rotation and page weight. Gallery prints and QR codes stay fixed. |
| [Posts](phronema/posts/index.html) and [RSS](phronema/index.xml) | Both are ready for the first entry. |

Navigation and default photos work with JavaScript disabled. After changing pages, assets or the script, refresh the inline JavaScript and page sizes before building the archive.

```sh
python3 check.py --update-sizes
python3 check.py
python3 package.py
sha256sum -c phronema.tar.gz.sha256
```

The footer updates the page weight as photos change. The [uptime reader](uptime.py) pulls the public Homepage monitor from Statping. Run `python3 uptime.py` in the repository root for an optional local reading. The preview serves only the percentage and timestamp at `/uptime.json`. After an hour without a refresh the footer omits the reading. The Status link always works without JavaScript.

Only the contents of the packaged `phronema/` directory belong in the document root. See [deployment instructions](DEPLOY.md) for Debian 13, nginx, gzip and the Statping timer.

---

<p align="center">
  <a href="https://landchad.net/"><img src="phronema/webb/landchad.gif" alt="LandChad"></a>
  <a href="https://debian.org/"><img src="phronema/webb/debian.gif" alt="Debian"></a>
  <a href="https://github.com/gorhill/uBlock"><img src="phronema/webb/ublock.webp" alt="uBlock Origin"></a>
  <a href="https://xmpp.org/"><img src="phronema/webb/xmpp.png" alt="XMPP"></a>
</p>
