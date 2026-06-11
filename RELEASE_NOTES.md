# v0.12

This release continues from the original `0.11` Webmin Nginx module and packages the modernized module as:

- `webmin-nginx-modern-0.12.wbm.gz`

## Highlights

- Added enabled, disabled, and all virtual host filtering.
- Added Create Virtual Host flow based on reusable templates.
- Added template management UI for adding, editing, and deleting templates.
- Bundled default templates for static sites, reverse proxy, WebSocket proxy, Django, Laravel, PHP-FPM, Node/Next.js, SSL redirect, and maintenance pages.
- Hardened file handling for virtual host paths, template paths, redirects, and config editing.
- Updated README installation instructions for the `v0.12` package.
- Added screenshots for the create form, template manager, and virtual host status filter.

## Install

Download the package from the `v0.12` release:

```text
https://github.com/djamic/webmin-nginx-module/releases/download/v0.12/webmin-nginx-modern-0.12.wbm.gz
```

Install from Webmin:

1. Open `Webmin` -> `Webmin Configuration` -> `Webmin Modules`.
2. Select `From uploaded file`.
3. Upload `webmin-nginx-modern-0.12.wbm.gz`.
4. Click `Install Module`.
5. Refresh Webmin modules if needed.

Install from shell:

```sh
curl -L -o webmin-nginx-modern-0.12.wbm.gz \
  https://github.com/djamic/webmin-nginx-module/releases/download/v0.12/webmin-nginx-modern-0.12.wbm.gz

/usr/share/webmin/install-module.pl webmin-nginx-modern-0.12.wbm.gz
```

## Checksum

```text
64b9f4e4f684e9ffd43e2d893e476108315c374a3b8b3443477c102dfcdc888a  webmin-nginx-modern-0.12.wbm.gz
```
