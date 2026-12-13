# Phronema.xyz

My personal website uses static HTML, CSS and a small inline JavaScript enhancement. The seven pages are Home, Posts, Services, Gallery, About, Contact and Web Buttons. Posts and the RSS feed are currently empty.

## Local preview

From the repository root, run `python3 preview.py` and open <http://127.0.0.1:8787/>. The tools use the Python 3 standard library. Navigation and default images work without JavaScript.

## Editing

Edit pages directly in `phronema/`. Keep shared navigation consistent across all seven pages. The gallery uses 12 thumbnail and full-size WebP pairs. Decorative photos rotate per tab while the gallery and QR codes stay fixed.

Edit `rotate.js` at the repository root. After script, page or asset changes, refresh the inline script and page sizes, then validate and package the site.

```sh
python3 check.py --update-sizes
python3 check.py
python3 package.py
sha256sum -c phronema.tar.gz.sha256
```

The footer updates the page weight as photos change. Test the connection label on HTTPS since the local HTTP preview cannot verify HTTP/3.

Only the contents of the packaged `phronema/` directory belong in the document root. See [deployment instructions](DEPLOY.md) for Debian 13, nginx, gzip and optional HTTP/3.
