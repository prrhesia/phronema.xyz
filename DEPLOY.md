# Publish Phronema on Debian 13

## Upload from your computer

Use the SSH login and host you normally use for the VPS. Verify the host fingerprint on first use. Only the archive and checksum go to the server. Use a fresh staging directory to avoid overwriting a previous upload.

```bash
# Run from the repository root after building the archive.
server='YOUR_USER@YOUR_VPS'
sha256sum -c phronema.tar.gz.sha256 &&
ssh "$server" 'mkdir -m 700 phronema-incoming' &&
scp phronema.tar.gz phronema.tar.gz.sha256 "$server:phronema-incoming/" &&
ssh "$server"
```

If the staging directory already exists, choose a fresh name throughout. With a custom port use ssh -p and scp -P. See [OpenSSH scp](https://man.openbsd.org/scp).

## Stage on the VPS

Run these steps in the same SSH session. Stop if a command fails. Check the SHA-256 against the local copy too.

```bash
cd "$HOME/phronema-incoming"
sha256sum -c phronema.tar.gz.sha256
ls -l /etc/nginx/sites-enabled/
sudo nginx -V 2>&1 | grep -oE -- '--with-http_(gzip_static|v3)_module'
release=$(sudo mktemp -d /var/www/phronema-XXXXXXXX)
sudo tar --extract --gzip --file=phronema.tar.gz --touch --no-same-owner --strip-components=1 --directory="$release"
sudo find "$release" -type d -exec chmod 755 {} +
sudo find "$release" -type f -exec chmod 644 {} +
sudo ls "$release"/{index.html,index.html.gz,index.xml,posts/index.html}
echo "$release"
```

Use the actual sites-available target for the enabled phronema.xyz HTTPS block. Adjust the example filename below. Keep the old document root intact for rollback. Confirm any required ACME challenge paths, aliases and server-only files will still work.

```bash
conf=/etc/nginx/sites-available/phronema.xyz
backup=$(sudo mktemp /root/phronema-nginx-XXXXXXXX)
sudo cp -p "$conf" "$backup"
echo "$backup"
sudoedit "$conf"
```

Record the backup path. In the existing site block change root to the absolute directory printed above. Keep index index.html, certificates, redirects and other domains intact. Check for location-specific root overrides. Keep directory listing off. Keep the existing sites-enabled link.

## Gzip

When nginx -V shows the gzip_static module, merge these directives into the static site's server block once. Keep existing gzip settings for other sites.

```nginx
gzip_static on;
gzip_vary on;
```

The [nginx static gzip module](https://nginx.org/en/docs/http/ngx_http_gzip_static_module.html) selects adjacent .gz files for clients accepting gzip. Normal URLs stay unchanged. If the module is missing, omit gzip_static and use [dynamic gzip](https://nginx.org/en/docs/http/ngx_http_gzip_module.html) for text in the static location, merging existing settings.

```nginx
gzip on;
gzip_vary on;
gzip_min_length 256;
gzip_types text/css text/plain application/xml application/rss+xml image/svg+xml;
```

HTML is included by default. Keep WebP and WOFF2 in their existing formats. Footer KB measures initial local file bytes before HTTP compression and caching. Full gallery downloads are separate.

## Optional HTTP/3

If a CDN terminates HTTPS, configure HTTP/3 there. For direct nginx, check for the v3 module above, TLS 1.3 and UDP 443 access at the provider and host. Keep the existing TCP 443 HTTPS listener. If this is the first QUIC listener on this address, add the following in the same TLS server block. Coordinate shared listeners so reuseport is specified only once per address and port. Mirror the binding for IPv6 if used.

```nginx
listen 443 quic reuseport;
add_header Alt-Svc 'h3=":443"; ma=3600' always;
```

Review [header inheritance](https://nginx.org/en/docs/http/ngx_http_headers_module.html) before adding Alt-Svc. Preserve inherited security headers at the same level and check locations that set their own headers. If the module is missing, skip these lines and use existing HTTPS. See [nginx HTTP/3](https://nginx.org/en/docs/http/ngx_http_v3_module.html) and [QUIC setup](https://nginx.org/en/docs/quic.html).

## Test and switch

```bash
sudo nginx -t && sudo systemctl reload nginx
```

After a successful [configuration test](https://nginx.org/en/docs/switches.html) and reload, run from your computer.

```bash
for path in / /posts/ /services.html /gallery.html /about.html /contact.html /webbuttons.html /index.xml; do
  curl -fsS -o /dev/null -w '%{http_code} %{url_effective}\n' "https://phronema.xyz$path"
done
curl -fsSI -H 'Accept-Encoding: gzip' https://phronema.xyz/style.css
curl -fsSI -H 'Accept-Encoding: identity' https://phronema.xyz/style.css
curl -V
curl --http3-only -fsS -o /dev/null -w '%{http_version}\n' https://phronema.xyz/
```

Expect 200 for each page, Content-Encoding gzip only for the gzip request, and Vary Accept-Encoding. The last command needs a curl build with HTTP3 and should report 3. Otherwise check the browser Network protocol column for h3 after another load. Check prior security headers, empty Posts and RSS, the retired article returning 404 or 410, the gallery, and the QR destinations. Verify wallet ownership independently.

## Roll back on the VPS

```bash
sudo cp -p "$backup" "$conf"
sudo nginx -t && sudo systemctl reload nginx
```

Keep the previous site until verification succeeds. Rename the staging directory after success to free its name for next time.

## Future edits

Edit phronema/ locally. Run `python3 check.py --update-sizes && python3 package.py` in the project directory. Review new content for privacy before upload. Always replace the entire release so older gzip variants cannot shadow new content.

## Verify this release

Use the archive and checksum from the same build. The current release has 82 original files and 31 additional gzip variants. The tarball contains the entire public tree. Keep rotate.js, check.py, preview.py, package.py and project notes local.

- Check that nginx serves .webp as image/webp. Open a full photo and check both Gallery and the paired frames on Services. The Gallery always shows twelve photos in the same order. Reload Home or follow a menu link to see a new set. The tab remembers only the next photo index. If storage is disabled the script chooses randomly.
- Every page pins the allowed inline script with its SHA-256 hash. If nginx or a CDN also supplies a Content-Security-Policy, allow the exact script hashes from the current HTML policies there too. Keep other restrictions intact. Avoid HTML rewriting that changes the script bytes. Do not enable unsafe-inline. All links and default photos work without scripts.
- On production HTTPS the footer reads [nextHopProtocol](https://developer.mozilla.org/en-US/docs/Web/API/PerformanceResourceTiming/nextHopProtocol) for the page navigation. An h3 result shows HTTP/3/QUIC Secured. Other HTTPS results show HTTPS Secured. The plain HTTP preview omits the label. Compare with the browser’s Network panel after a fresh navigation.
- Check Services in an ordinary browser. The automated SearXNG request received HTTP 429 during development. Check About links, email and XMPP anchors, and scan the new Bitcoin QR against your wallet before sharing. Verify on iOS Safari and desktop after switching roots.
- For edits, change the thumbnail markup in gallery.html and maintain its width, height and alt attributes. Keep at least six photos. The local rotate.js file supplies the inline rotation code. Run the two commands under Future edits to refresh embedded photo data, sizes and policy hashes before packaging. The two nonrotating pages use the separate small protocol script checked by check.py.
