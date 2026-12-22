# Upgrade Phronema on Debian 13 with nginx

Use this for an existing HTTPS site managed by systemd. Leave DNS, TLS, HTTP/3, ACME challenges and unrelated sites unchanged. Allow a short maintenance window. Keep your SSH session open and stop if a step fails. The timer setup below is for the first installation of this reader.

## 1. Verify and upload from your computer

Use Bash in the checkout containing this guide. The archive and its checksum are already built in the review checkout. For a fresh clone run `python3 -m unittest && python3 package.py` first. Substitute your usual SSH destination and verify its host key. Each upload gets a private staging directory.

```bash
server='YOUR_USER@YOUR_VPS'
sha256sum -c phronema.tar.gz.sha256 &&
sha256sum phronema.tar.gz uptime.py deploy/phronema-uptime.{service,timer} &&
stage=$(ssh "$server" 'mktemp -d "$HOME/phronema-incoming.XXXXXXXX"') &&
scp phronema.tar.gz phronema.tar.gz.sha256 uptime.py deploy/phronema-uptime.{service,timer} "$server:$stage/" &&
printf 'Staging directory on VPS: %s\n' "$stage" &&
ssh "$server"
```

## 2. Stage the release on the VPS

Paste the staging directory printed above. Compare the four hashes with your local output. Confirm that Python 3, CA certificates and nginx are installed. Inspect the enabled site symlinks to identify the actual HTTPS configuration.

```bash
cd 'PASTE_STAGING_DIRECTORY'
sha256sum -c phronema.tar.gz.sha256
sha256sum phronema.tar.gz uptime.py phronema-uptime.{service,timer}
command -v python3
test -s /etc/ssl/certs/ca-certificates.crt
sudo nginx -t
ls -l /etc/nginx/sites-enabled/
sudo nginx -V 2>&1 | grep -o -- '--with-http_gzip_static_module'
```

If the module check prints nothing, follow the dynamic gzip option in step 4. Extract to a new directory so obsolete files cannot survive an upgrade.

```bash
release=$(sudo mktemp -d /var/www/phronema-XXXXXXXX)
sudo tar --extract --gzip --file=phronema.tar.gz --touch --no-same-owner --strip-components=1 --directory="$release"
sudo find "$release" -type d -exec chmod 755 {} +
sudo find "$release" -type f -exec chmod 644 {} +
sudo ls "$release"/{index.html,index.html.gz,posts/index.html,index.xml,style.css.gz}
printf 'New document root: %s\n' "$release"
```

## 3. Install the uptime reader outside the web root

The reader makes one outbound HTTPS request to the [public Homepage monitor](https://status.phronema.xyz/api/services/17). No API key, inbound port or resident Python process is needed. It writes only a percentage and Unix timestamp. Confirm monitor 17 is still the public Homepage. Check for existing installations before using the first-install commands.

```bash
getent passwd phronema-uptime
systemctl list-unit-files 'phronema-uptime.*'
sudo ls -ld /usr/local/lib/phronema /var/lib/phronema-uptime
```

Missing entries are expected on first install. If any already exist, identify and back up the existing installation before changing it. For an existing dedicated account skip user creation and preserve the previous files and timer state for rollback.

```bash
sudo useradd --system --no-create-home --home-dir /var/lib/phronema-uptime --shell /usr/sbin/nologin phronema-uptime
sudo install -d -m 0755 /usr/local/lib/phronema
sudo install -m 0644 uptime.py /usr/local/lib/phronema/uptime.py
sudo systemd-analyze verify ./phronema-uptime.service ./phronema-uptime.timer
sudo install -m 0644 phronema-uptime.service phronema-uptime.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl start phronema-uptime.service
sudo -u www-data cat /var/lib/phronema-uptime/uptime.json
sudo systemctl enable --now phronema-uptime.timer
systemctl list-timers phronema-uptime.timer
```

Substitute your nginx worker account if it differs from Debian’s default. The oneshot service normally becomes inactive after success. The [timer](https://manpages.debian.org/trixie/systemd/systemd.timer.5.en.html) should remain active. Check failures with `sudo journalctl -u phronema-uptime.service -n 25 --no-pager`. Verify DNS, outbound HTTPS and the monitor ID. Never place Python scripts, units, raw API responses or credentials inside the public root.

## 4. Switch only the Phronema HTTPS site

Set `conf` to the actual enabled site target. Record the backup and release paths outside this session.

```bash
conf=/etc/nginx/sites-available/phronema.xyz
backup=$(sudo mktemp /root/phronema-nginx-XXXXXXXX)
sudo cp -p "$conf" "$backup"
printf 'Backup: %s\nNew root: %s\n' "$backup" "$release"
sudoedit "$conf"
```

Change the existing `root` to the absolute release path printed above. Check for location-specific overrides. Keep `index index.html;` and directory listings off. Merge the following once into the existing HTTPS server block. The exact [alias](https://nginx.org/en/docs/http/ngx_http_core_module.html#alias) serves only the small cache file.

```nginx
gzip_static on;
gzip_vary on;

location = /uptime.json {
    alias /var/lib/phronema-uptime/uptime.json;
    default_type application/json;
    expires 5m;
}
```

If [gzip_static](https://nginx.org/en/docs/http/ngx_http_gzip_static_module.html) is unavailable, replace just `gzip_static on;` with these directives, merging existing gzip settings.

```nginx
gzip on;
gzip_min_length 256;
gzip_types text/css text/plain application/xml application/rss+xml image/svg+xml;
```

Preserve existing security headers. If nginx or a CDN sends a separate CSP, allow same-origin connections and the exact inline script hashes in the new HTML. Keep HTML rewriting disabled. Do not enable unsafe-inline. Purge stale cached HTML, CSS, icons and the RackNerd GIF if a CDN caches them.

```bash
sudo nginx -t && sudo systemctl reload nginx
```

## 5. Verify before retiring anything

Run on the VPS. Compare the public homepage bytes and uptime response with the new files.

```bash
for path in / /posts/ /services.html /gallery.html /about.html /contact.html /webbuttons.html /index.xml /uptime.json; do
  curl -fsS -o /dev/null -w '%{http_code} %{url_effective}\n' "https://phronema.xyz$path"
done
curl -fsS --compressed https://phronema.xyz/ | cmp - "$release/index.html"
curl -fsSI -H 'Accept-Encoding: gzip' https://phronema.xyz/style.css
curl -fsSI -H 'Accept-Encoding: identity' https://phronema.xyz/style.css
curl -fsS https://phronema.xyz/uptime.json
systemctl list-timers phronema-uptime.timer
```

Expect 200 for each URL, silent cmp, gzip only on the gzip request and Vary Accept-Encoding. Verify that updated advances after the next timer cycle. A cached response may lag by five minutes. The footer omits data over an hour old on page load. The Status link remains available. Check the linked uptime on a fresh visit, reload Contact to see two new photos while the QR codes stay fixed, and test portrait and landscape on a real phone. Check existing TLS and security headers.

## 6. Roll back if necessary

Use the saved paths in the same SSH session. Restore the previous configuration and check it before reloading.

```bash
sudo cp -p "$backup" "$conf"
sudo nginx -t && sudo systemctl reload nginx
```

If this was a first install, stop the new timer after the previous site is restored.

```bash
sudo systemctl disable --now phronema-uptime.timer
sudo systemctl stop phronema-uptime.service
```

For an existing installation restore its previous reader and units and run `sudo systemctl daemon-reload` before reinstating its prior timer state. Keep the previous root, backup and release available until verification succeeds.
