"""Static upload checks. Run with python3 check.py from the project folder."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import re, json, html as markup
import base64, hashlib
import sys
import xml.etree.ElementTree as ET

if not __debug__:
    raise SystemExit("Run with Python assertions enabled")

root = Path(__file__).resolve().parent / 'phronema'

class Links(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.file = file
        self.files = set()
        self.current = 0

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if tag == "script":
            assert not attrs, self.file.name
        assert tag not in ( "form", "iframe", "object", "embed", "base"), self.file.name
        assert not any(k.startswith("on") for k in props), self.file.name
        if tag == "img":
            assert "alt" in props, self.file.name
        self.current += props.get("aria-current") == "page"
        for key in ("href", "src"):
            target = urlsplit(props.get(key, ''))
            if target.scheme or target.netloc:
                assert tag == "a" and target.scheme in ("https", "mailto", "xmpp")
                assert not target.username and not target.password
                continue
            if not target.path:
                continue
            path = (self.file.parent / target.path).resolve()
            if path.is_dir():
                path /= "index.html"
            assert path.is_relative_to(root) and path.is_file(), path.name
            if tag in ('img', 'link') and props.get('rel') != 'alternate':
                self.files.add(path)

# Only the gallery supplies the rotation pool. Keep all paths local.
catalog = []
for name, w, h, alt in re.findall(r'<img src="photos/([a-z0-9-]+)-thumb.webp" width="(\d+)" height="(\d+)" alt="([^"]+)"', (root/'gallery.html').read_text()):
    catalog.append([name, markup.unescape(alt), int(w), int(h), (root/f'photos/{name}-thumb.webp').stat().st_size])
assert len(catalog) >= 6 and len(catalog) == (root/'gallery.html').read_text().count('<figure>')
payload = markup.escape(json.dumps(catalog, separators=(',', ':')), quote=False).replace("'", "&#39;")
rotation = root.parent.joinpath('rotate.js').read_text().strip()
uptime = root.parent.joinpath('uptime.js').read_text().strip()
assets = set()
for url in re.findall(r'url\(["\']?([^"\')]+)', (root/'style.css').read_text()):
    assert (root/url).resolve().is_relative_to(root) and (root/url).is_file(), url
    assets.add(root/url)
for page in sorted(root.rglob("*.html")):
    parser = Links(page)
    before = html = page.read_text()
    rotating = 'data-photos=' in html
    if rotating:
        html = re.sub(r"data-photos='[^']*'", lambda _: "data-photos='" + payload + "'", html)
    script = uptime + ("\n" + rotation if rotating else "")
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    assert html.lower().count("<script") == 1
    assert "connect-src 'self';" in html and "unsafe-inline" not in html
    assert "https://status.phronema.xyz/" in html
    html = re.sub(r'<script>.*?</script>', lambda _: '<script>' + script + '</script>', html, flags=re.S)
    html = re.sub(r"script-src 'sha256-[^']+';", f"script-src 'sha256-{digest}';", html)
    assert f"script-src 'sha256-{digest}';" in html and 'id="uptime"' in html
    assert '<script>' + script + '</script>' in html
    parser.feed(html)
    assert parser.current == 1, page.name
    # Count unique initial local resources, using the PNG favicon in modern browsers.
    resources = parser.files | assets
    resources.discard(root / "favicon.ico")
    resources.discard(root / "apple-touch-icon.png")
    if 'class="picture ' not in page.read_text():
        resources.discard(root / "images/grain.svg")
    fixed = sum(p.stat().st_size for p in resources)
    after = html
    thumbs = sum(p.stat().st_size for p in resources if p.name.endswith('-thumb.webp'))
    for _ in range(3):
        size = fixed + len(after.encode())
        after, hits = re.subn(r'\d+KB Page', f'{(size+500)//1000}KB Page', after)
        assert hits == 1
        if rotating:
            after = re.sub(r'data-base="[0-9]+"', f'data-base="{size-thumbs:06}"', after)
    if before != after:
        if '--update-sizes' not in sys.argv:
            raise SystemExit(f"Outdated footer in {page.name}. Run python3 check.py --update-sizes")
        page.write_text(after)
    print(page.relative_to(root), size, "bytes including local assets")
for svg in root.rglob('*.svg'):
    for element in ET.parse(svg).iter():
        assert element.tag.split('}')[-1].lower() not in ('script', 'foreignobject'), svg.name
        for key, value in element.attrib.items():
            key = key.split('}')[-1].lower()
            assert not key.startswith('on') and (key != 'href' or value.startswith('#')), svg.name
channel = ET.parse(root/'index.xml').find('channel')
assert channel is not None and all(channel.findtext(k) for k in ('title','link','description'))
print('RSS items:', len(channel.findall('item')))
print("Local links, images, stylesheets, font and XML passed.")
