# Webmin Nginx Modern Module

This repository starts from the original Nginx Webmin module archive published by Justin D Hoffman.

## Features

- Manage Nginx virtual host configs from Webmin.
- Filter virtual hosts by `All`, `Enabled`, or `Disabled`.
- Create new virtual hosts from reusable templates.
- Add, edit, and delete virtual host templates.
- Template placeholders are rendered from the config name, including server names, document roots, log paths, and common backend values.
- Hardened file handling for virtual host paths, template files, redirects, and config editing.

## Installation

Download the Webmin package from the `v0.12` tag:

```text
https://github.com/djamic/webmin-nginx-module/raw/refs/tags/v0.12/dist/webmin-nginx-modern-0.12.wbm.gz
```

Release page:

```text
https://github.com/djamic/webmin-nginx-module/releases/tag/v0.12
```

### Install From Webmin

1. Open Webmin as an administrator.
2. Go to `Webmin` -> `Webmin Configuration` -> `Webmin Modules`.
3. Select `From uploaded file`.
4. Upload `webmin-nginx-modern-0.12.wbm.gz` from the `v0.12` package.
5. Click `Install Module`.
6. Go to `Refresh Modules` if the `NginX webserver` menu item does not appear immediately.

The module appears under `Servers` as `NginX webserver`.

### Install From The Server Shell

Download and install the release package on the Webmin server:

```sh
curl -L -o webmin-nginx-modern-0.12.wbm.gz \
  https://github.com/djamic/webmin-nginx-module/raw/refs/tags/v0.12/dist/webmin-nginx-modern-0.12.wbm.gz

/usr/share/webmin/install-module.pl webmin-nginx-modern-0.12.wbm.gz
```

Then refresh Webmin modules from the UI or restart Webmin:

```sh
systemctl restart webmin
```

### Nginx Paths

The default module configuration uses:

- Nginx config directory: `/etc/nginx`
- Virtual hosts: `/etc/nginx/sites-available`
- Enabled virtual host symlinks: `/etc/nginx/sites-enabled`
- Nginx binary: `/usr/sbin/nginx`

Adjust these in `NginX webserver` -> `Module Config` if your server uses different paths.

### Templates

Bundled default templates are stored in the module package under `nginx/default-templates/`.
On first run, Webmin seeds editable templates into:

```sh
/etc/webmin/nginx/templates
```

After that, templates can be added, edited, or deleted from the `Templates` tab in Webmin.

## Building The Webmin Package

Build a Webmin module package from the repository root:

```sh
mkdir -p dist
tar --exclude='dist' --exclude='.git' -czf dist/webmin-nginx-modern-0.12.wbm.gz nginx
sha256sum dist/webmin-nginx-modern-0.12.wbm.gz
```

The generated `.wbm.gz` archive contains the `nginx/` module directory expected by Webmin.

Current package:

- File: `dist/webmin-nginx-modern-0.12.wbm.gz`
- SHA-256: `64b9f4e4f684e9ffd43e2d893e476108315c374a3b8b3443477c102dfcdc888a`
- Release tag: `v0.12`

## Release Notes

### v0.12

This release continues from the original `0.11` Webmin Nginx module and adds:

- Webmin package: `webmin-nginx-modern-0.12.wbm.gz`
- Enabled, disabled, and all virtual host filtering.
- Create Virtual Host flow based on reusable templates.
- Template management UI for adding, editing, and deleting templates.
- Bundled default templates for static sites, reverse proxy, WebSocket proxy, Django, Laravel, PHP-FPM, Node/Next.js, SSL redirect, and maintenance pages.
- Safer file handling for virtual host paths, template paths, redirects, and config editing.
- English UI text and confirmation prompt for template replacement.

## GitHub

Recommended files to commit:

```sh
git add README.md LICENSE docs nginx templates dist nginx-0.11.wbm.gz
git commit -m "Modernize Webmin Nginx module"
```

## Screenshots

### Create Virtual Host From Template

![Create Virtual Host](docs/screenshots/create-virtual-host.png)

### Template Management

![Template Management](docs/screenshots/templates.png)

### Existing Virtual Hosts Filter

![Existing Virtual Hosts Filter](docs/screenshots/existing-virtual-hosts-filter.png)

Screenshot files are expected under `docs/screenshots/`.

## Upstream Source

- Original author/source: Justin D Hoffman
- Original archive URL: https://www.justindhoffman.com/sites/justindhoffman.com/files/nginx-0.11.wbm_.gz
- Original GitHub repository: https://github.com/justindhoffman/webmin-nginx
- Imported archive: `nginx-0.11.wbm.gz`
- Imported module version: `0.11`
- Current module version: `0.12`
- Import date: 2026-06-11
- SHA-256: `954b5e1d7922915db1bd7f2188af697b6d7fb87032cbb08f98121295a1c7387a`

Credit for the original Webmin Nginx module belongs to Justin D Hoffman. Changes made in this repository are intended to modernize and maintain that original module.

## Notes

The downloaded archive did not include a separate license file, but the matching upstream GitHub repository includes a GPL-3.0 license. A copy is included in this repository as `LICENSE`.
